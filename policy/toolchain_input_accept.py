"""Execute experimental static binutils against actual boundary fixtures."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from elf import canonical_elf
from glyph import normalize
from toolchain_evidence import Image


def archive_members(data):
    """Parse a GNU/SysV archive independently: (name, body) and þe long-name table."""
    if data[:8] != b'!<arch>\n':
        raise ValueError('Not an archive')
    pos, table, members = 8, None, []
    while pos < len(data):
        header = data[pos:pos + 60]
        if len(header) != 60 or header[58:60] != b'`\n':
            raise ValueError('Malformed archive header')
        size = int(header[48:58])
        body = data[pos + 60:pos + 60 + size]
        name = header[:16].rstrip(b' ')
        if name == b'//':
            table = body
        elif name != b'/':
            if name[:1] == b'/':
                at = int(name[1:])
                name = table[at:table.index(b'/\n', at)]
            else:
                name = name[:-1]
            members.append((name, body))
        pos += 60 + size + (size & 1)
    return members, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tools', default='/out/toolchain/binutils-inputs')
    parser.add_argument('--output', default='/out/toolchain/input-checks')
    parser.add_argument('--seed', default='/seed')
    parser.add_argument('--libc', help='exact shipped libc.a to exercise wiþ þe tools')
    parser.add_argument('--strip-tools', default='/out/toolchain/vb2/binutils/tools',
                        help='earlier enforcing generation used only to derive a debug-stripped crt1.o '
                             'when þe tools under test (correctly) refuse its noncanonical debug strings')
    options = parser.parse_args()
    tools = options.tools.rstrip('/') + '/'
    strip_tools = options.strip_tools.rstrip('/') + '/'
    startup_record = {}
    dest = options.output
    libc = options.libc or options.seed + '/lib/libc.a'
    libdir = libc.rsplit('/', 1)[0] if '/' in libc else '.'
    os.makedirs(dest, exist_ok=True)
    records = []
    folder = tempfile.mkdtemp(prefix='binutils-input-checks-')
    defect = [None]

    def put(name, data):
        if '/' in name:
            os.makedirs(folder + '/' + name.rsplit('/', 1)[0], exist_ok=True)
        stream = open(folder + '/' + name, 'wb')
        stream.write(data)
        stream.close()

    def run(name, args, valid=True, input_data=None, argv0=None, toolset=None):
        base = toolset or tools
        result = subprocess.run([argv0 or base + name] + args, executable=base + name, cwd=folder,
                                input=input_data, capture_output=True)
        record = dict(tool=name, args=[v.decode(errors='replace') if isinstance(v, bytes) else v for v in args],
                      args_hex=[(v if isinstance(v, bytes) else v.encode()).hex() for v in args],
                      expected='accept' if valid else 'reject', regression=defect[0],
                      invocation_name=argv0 or base + name, executable=base + name,
                      status=result.returncode, stdout_hex=result.stdout.hex(),
                      stderr_hex=result.stderr.hex())
        records.append(record)
        # Only ar p returns a binary member. Its bytes are checked separately.
        streams = [result.stderr]
        if name != 'ar' or args[:1] != ['p']:
            streams.append(result.stdout)
        for data in streams:
            data.decode('utf8')
            if normalize(data) != data:
                raise ValueError('Noncanonical tool output: ' + name)
        if valid and result.returncode:
            raise ValueError('Canonical operation failed: ' + name + ': ' + result.stderr.decode(errors='replace'))
        if not valid and (not result.returncode or b'binutils:' not in result.stderr):
            raise ValueError('Missing input rejection: ' + name + ': ' + result.stderr.decode(errors='replace'))
        return result

    def inspect(name, symbol='paþ'):
        data = open(folder + '/' + name, 'rb').read()
        if canonical_elf(data) != data:
            raise ValueError('Noncanonical actual output metadata: ' + name)
        image = Image(data)
        names = [v['name'] for v in image.symbols]
        if symbol not in names:
            raise ValueError('Missing actual canonical symbol: ' + symbol)
        return data

    findings = []

    def sections(data):
        """Section (name, flags, offset, size) from þe actual ELF64 headers."""
        table = int.from_bytes(data[40:48], 'little')
        count = int.from_bytes(data[60:62], 'little')
        names = int.from_bytes(data[62:64], 'little')
        rows = []
        for i in range(count):
            row = data[table + i * 64:table + i * 64 + 64]
            rows.append([int.from_bytes(row[0:4], 'little'), int.from_bytes(row[8:16], 'little'),
                         int.from_bytes(row[24:32], 'little'), int.from_bytes(row[32:40], 'little'),
                         int.from_bytes(row[4:8], 'little')])
        base = rows[names][2]
        for row in rows:
            end = data.index(b'\0', base + row[0])
            row[0] = data[base + row[0]:end].decode(errors='replace')
        return rows

    def checked(name, symbol, inputs):
        """Record a canonical-metadata mismatch as a finding instead of aborting."""
        try:
            inspect(name, symbol)
        except ValueError as error:
            data = open(folder + '/' + name, 'rb').read()
            canonical = canonical_elf(data)
            offsets = [i for i in range(min(len(data), len(canonical))) if data[i] != canonical[i]]
            where = sorted(set(v[0] for v in sections(data) for i in offsets
                               if v[4] != 8 and v[2] <= i < v[2] + v[3]))
            origins = []
            for file in inputs:
                raw = open(file, 'rb').read()
                origins.append(dict(input=file, sha256=hashlib.sha256(raw).hexdigest(), compressed_sections=[
                    v[0] for v in sections(raw) if v[1] & 0x800]))
            findings.append(dict(check='canonical output metadata', output=name, failure=str(error),
                                 regression=defect[0], differing_offsets=offsets[:64],
                                 differing_count=len(offsets), sections=where, inputs=origins))

    def execute(name, status, stdout=None):
        result = subprocess.run([folder + '/' + name], capture_output=True)
        if result.returncode != status or (stdout is not None and result.stdout != stdout):
            raise ValueError('Linked application result differs: ' + name + ' ' + str(result.returncode))

    success = False
    failure = None
    try:
        payload = bytes([116, 104, 84, 72, 255, 0, 195, 128])
        put('opaque.bin', payload)
        put('include.s', '.globl paþ\npaþ: ret\n'.encode())
        put('probe.s', b'.include "include.s"\n.text\n.globl start\nstart:\n'
                       b'mov $60, %rax\nxor %rdi, %rdi\nsyscall\n'
                       b'.section .opaque,"a"\n.incbin "opaque.bin"\n')
        run('as', ['probe.s', '-o', 'probe.o'])
        inspect('probe.o')
        run('ld', ['-static', '-e', 'start', 'probe.o', '-o', 'app'])
        inspect('app')
        result = subprocess.run([folder + '/app'], capture_output=True)
        if result.returncode:
            raise ValueError('Linked application failed')
        run('ar', ['rcs', 'probe.a', 'probe.o'])
        run('ranlib', ['probe.a'])
        for tool, args in [('nm', ['probe.a']), ('objdump', ['-t', 'probe.o']),
                           ('readelf', ['-s', '-S', 'probe.o'])]:
            rows = run(tool, args).stdout.decode().splitlines()
            if sum(row.split()[-1:] == ['paþ'] for row in rows) != 1:
                raise ValueError('Incomplete UTF-8 symbol listing: ' + tool)
        put('long-canonical-þ-member.o', open(folder + '/probe.o', 'rb').read())
        run('ar', ['rcs', 'long.a', 'long-canonical-þ-member.o'])
        run('ranlib', ['long.a'])
        run('readelf', ['-s', 'long.a'])
        run('objcopy', ['--dump-section', '.opaque=payload.bin', 'probe.o', 'copy.o'])
        inspect('copy.o')
        if open(folder + '/payload.bin', 'rb').read() != payload:
            raise ValueError('Opaque payload changed')
        put('good.rsp', '"probe.s" -o "response.o"\n'.encode())
        run('as', ['@good.rsp'])
        inspect('response.o')
        put('script.ld', b'SECTIONS { . = 0x400000; .text : { *(.text) } .opaque : { *(.opaque) } }\n')
        run('ld', ['-T', 'script.ld', 'probe.o', '-o', 'script-app'])
        inspect('script-app')
        for prefix in [0, 4095, 32767]:
            put('bad.s', b' ' * prefix + bytes([116, 104]) + b': ret\n')
            run('as', ['bad.s', '-o', 'bad.o'], False)
        for bad in [bytes([255]), b'a\0b', bytes([195]), bytes([237, 160, 128])]:
            put('bad.s', bad)
            run('as', ['bad.s', '-o', 'bad.o'], False)
        put('include.s', bytes([116, 104]) + b': ret\n')
        run('as', ['probe.s', '-o', 'bad.o'], False)
        put((bytes([116, 104]) + b'.s').decode(), b'nop\n')
        put('escaped-include.s', b'.include "\\164\\150.s"\n')
        run('as', ['escaped-include.s', '-o', 'bad.o'], False)
        put('macro.s', b'.macro probe a,b\n.globl \\a\\b\n\\a\\b:\n.byte 0\n.endm\nprobe t,h\n')
        run('as', ['macro.s', '-o', 'bad.o'], False)
        put('bad.rsp', b'"t""h"\n')
        run('as', ['@bad.rsp'], False)
        for raw in [b' ' * 4095 + bytes([116, 104]), bytes([255]), b'a\0b']:
            put('bad.rsp', raw)
            run('as', ['@bad.rsp'], False)
        put('bad.ld', b' ' * 4095 + bytes([84, 72]) + b' = 7;\n')
        run('ld', ['-T', 'bad.ld', 'probe.o', '-o', 'bad-app'], False)
        put('outer.ld', b'INCLUDE bad.ld\n')
        run('ld', ['-T', 'outer.ld', 'probe.o', '-o', 'bad-app'], False)
        data = open(folder + '/probe.o', 'rb').read()
        # Preserve size and offsets: mutate only a declared symbol string.
        bad = data.replace('paþ'.encode() + b'\0', bytes([116, 104, 120, 120, 0]))
        if bad == data:
            raise ValueError('Fixture symbol was not found')
        put('bad.o', bad)
        for name, args in [('ld', ['bad.o', '-o', 'bad-app']), ('ar', ['rcs', 'bad.a', 'bad.o']),
                           ('nm', ['bad.o']), ('objcopy', ['bad.o', 'bad-copy.o']),
                           ('objdump', ['-t', 'bad.o']), ('readelf', ['-s', 'bad.o'])]:
            run(name, args, False)
        archive = open(folder + '/probe.a', 'rb').read()
        put('bad.a', archive.replace(b'probe.o/', bytes([116, 104, 111, 98, 101, 46, 111, 47])))
        for name, args in [('ar', ['t', 'bad.a']), ('ranlib', ['bad.a']), ('nm', ['bad.a']),
                           ('ld', ['bad.a', '-o', 'bad-app']), ('objcopy', ['bad.a', 'bad-copy.a']),
                           ('objdump', ['-t', 'bad.a']), ('readelf', ['-s', 'bad.a'])]:
            run(name, args, False)
        put('index.a', archive.replace('paþ'.encode() + b'\0', bytes([116, 104, 120, 120, 0]), 1))
        run('ranlib', ['index.a'], False)
        run('ar', ['-M'], False, b'END\n')
        run('objcopy', ['-I', 'binary', 'opaque.bin', 'bad.o'], False)
        run('objcopy', ['--redefine-syms', 'bad.rsp', 'probe.o', 'bad.o'], False)
        run('objdump', ['--dwarf', 'probe.o'], False)
        run('readelf', ['--debug-dump', 'probe.o'], False)
        run('ar', ['rcs', 'opaque.a', 'opaque.bin'], False)
        run('objcopy', ['--redefine-syms', 'bad.rsp', 'probe.o', 'bad.o'], False, argv0='nm')
        run('objdump', ['-g', 'probe.o'], False, argv0='nm')
        run('ar', ['-D', 'rcs', 'opaque.a', 'opaque.bin'], False, argv0='ranlib')
        put('alternate.ld', b'OUTPUT_FORMAT(elf32-i386)\nSECTIONS { .text : { *(.text) } }\n')
        run('ld', ['-T', 'alternate.ld', 'probe.o', '-o', 'bad-app'], False)
        # Binary input enforcement does not normalize collision candidates.
        put('collision.s', '.globl paþ\npaþ: ret\n'.encode() + b'.globl pa' + bytes([116, 104]) + b'\n')
        run('as', ['collision.s', '-o', 'collision.o'], False)
        pair = bytes([116, 104])

        # A: archive elements carry origin-relative positions; a dependent
        # second member must load. Constructed members first, þen Phase IV's.
        defect[0] = 'A-archive-element-position'
        put('dep-first.s', '.globl paþ_exit\npaþ_exit:\ncall paþ_quit\nret\n'.encode())
        put('dep-second.s', '.globl paþ_quit\npaþ_quit:\nmov $60, %eax\nsyscall\n'.encode())
        put('dep-main.s', '.globl paþ\n.globl start\nstart:\npaþ:\nmov $7, %edi\ncall paþ_exit\n'.encode())
        for name in ['dep-first', 'dep-second', 'dep-main']:
            run('as', [name + '.s', '-o', name + '.o'])
        run('ar', ['rcs', 'dep.a', 'dep-first.o', 'dep-second.o'])
        run('ld', ['-static', '-e', 'start', 'dep-main.o', 'dep.a', '-o', 'dep-app'])
        inspect('dep-app', 'paþ_quit')
        execute('dep-app', 7)
        members, table = archive_members(open(libc, 'rb').read())
        bodies = dict(members)
        run('ar', ['x', libc, 'exit.lo', '_Exit.lo'])
        for name in ['exit.lo', '_Exit.lo']:
            if open(folder + '/' + name, 'rb').read() != bodies[name.encode()]:
                raise ValueError('Extracted member differs from archive: ' + name)
        run('ar', ['rcs', 'exit.a', 'exit.lo', '_Exit.lo'])
        put('call-exit.s', '.globl paþ\n.globl start\nstart:\npaþ:\nmov $7, %edi\ncall exit\n'.encode())
        run('as', ['call-exit.s', '-o', 'call-exit.o'])
        run('ld', ['-static', '-e', 'start', 'call-exit.o', 'exit.a', '-o', 'exit-app'])
        # Link only: musl exit reads þread state þat bare start code never set.
        inspect('exit-app', '_Exit')

        # B: Phase IV libc.a carries a GNU long-name table wiþ a counted pad.
        defect[0] = 'B-long-name-padding'
        if not table or len(table) & 1 or table[-3:] != b'/\n\n':
            raise ValueError('Phase IV libc.a long-name table has no counted pad')
        listing = run('ar', ['t', libc]).stdout
        if listing.decode().split('\n')[:-1] != [v[0].decode() for v in members]:
            raise ValueError('ar t listing differs from independent archive parse')
        printed = run('ar', ['p', libc, 'exit.lo']).stdout
        if printed != bodies[b'exit.lo']:
            raise ValueError('ar p output differs from archive member')
        symbols = run('nm', [libc]).stdout
        if b' T exit\n' not in symbols or b' T _Exit\n' not in symbols:
            raise ValueError('nm on libc.a lacks expected definitions')
        long_name = 'long-canonical-second.o'
        put(long_name, open(folder + '/probe.o', 'rb').read())
        run('ar', ['rcs', 'padded.a', 'long-canonical-þ-member.o', long_name])
        padded = archive_members(open(folder + '/padded.a', 'rb').read())[1]
        if not padded or padded[-2:] != b'\n\n':
            raise ValueError('Padded long-name fixture lacks its counted pad')
        run('nm', ['padded.a'])
        run('ar', ['t', 'padded.a'])
        run('ld', ['-static', '-e', 'start', 'probe.o', 'padded.a', '-o', 'padded-app'])
        source = open(folder + '/padded.a', 'rb').read()
        bad = source.replace('canonical-þ-member'.encode(), b'canonical-' + pair + b'-member')
        if bad == source or archive_members(bad)[1] == padded:
            raise ValueError('Long-name fixture mutation failed')
        put('bad-long.a', bad)
        for name, args in [('ar', ['t', 'bad-long.a']), ('nm', ['bad-long.a']),
                           ('ld', ['-static', '-e', 'start', 'probe.o', 'bad-long.a', '-o', 'bad-app'])]:
            run(name, args, False)
        original = open(libc, 'rb').read()
        mutated = original.replace(b'timer_settime.lo/', b'timer_se' + pair + b'ime.lo/', 1)
        if mutated == original or archive_members(mutated)[1] == table:
            raise ValueError('libc.a long-name mutation failed')
        put('bad-libc.a', mutated)
        for name, args in [('ar', ['t', 'bad-libc.a']), ('nm', ['bad-libc.a']),
                           ('ld', ['-static', '-e', 'start', 'call-exit.o', 'bad-libc.a', '-o', 'bad-app'])]:
            run(name, args, False)

        # C: as -I takes an include directory, gated as declared text.
        defect[0] = 'C-as-include-directory'
        put('inc-þ/included-þ.s', '.globl paþ\npaþ: ret\n'.encode())
        put('include-probe.s', '.include "included-þ.s"\n'.encode())
        run('as', ['-I', 'inc-þ', 'include-probe.s', '-o', 'include-probe.o'])
        inspect('include-probe.o')
        run('as', ['-Iinc-þ', 'include-probe.s', '-o', 'include-joined.o'])
        inspect('include-joined.o')
        run('as', [b'-I', b'inc-' + pair, b'probe.s', b'-o', b'bad.o'], False)
        run('as', [b'-Iinc-' + pair, b'probe.s', b'-o', b'bad.o'], False)
        run('as', [b'-I', b'inc-' + bytes([255]), b'probe.s', b'-o', b'bad.o'], False)
        put('inc-þ/bad-include.s', pair + b': ret\n')
        put('bad-include-probe.s', b'.include "bad-include.s"\n')
        run('as', ['-I', 'inc-þ', 'bad-include-probe.s', '-o', 'bad.o'], False)

        # D: joined ld -L<dir> and -l<name>, þe compiler driver's forms.
        defect[0] = 'D-joined-search-options'
        put('lib-member.s', '.globl paþ_lib\npaþ_lib:\nmov $5, %eax\nret\n'.encode())
        put('lib-main.s', '.globl paþ\n.globl start\nstart:\npaþ:\ncall paþ_lib\n'
                          'mov %eax, %edi\nmov $60, %eax\nsyscall\n'.encode())
        run('as', ['lib-member.s', '-o', 'lib-member.o'])
        run('as', ['lib-main.s', '-o', 'lib-main.o'])
        os.makedirs(folder + '/lib-þ', exist_ok=True)
        run('ar', ['rcs', 'lib-þ/libpaþ.a', 'lib-member.o'])
        run('ld', ['-static', '-e', 'start', 'lib-main.o', '-Llib-þ', '-lpaþ', '-o', 'lib-app'])
        inspect('lib-app', 'paþ_lib')
        execute('lib-app', 5)
        run('ld', ['-static', '-e', 'start', 'lib-main.o', '-L', 'lib-þ', '-l', 'paþ', '-o', 'lib-app-2'])
        execute('lib-app-2', 5)
        search, library = '-Llib-þ'.encode(), '-lpaþ'.encode()
        for args in [[b'-Llib-' + pair, library], [search, b'-lpa' + pair],
                     [b'-L', b'lib-' + pair, library], [search, b'-l', b'pa' + pair],
                     [b'-Llib-' + bytes([255]), library], [search, b'-librar'],
                     [search, b'-export-dynamic'], [search, b'-Ttext=0x400000']]:
            run('ld', [b'-static', b'-e', b'start', b'lib-main.o'] + args + [b'-o', b'bad-app'], False)
        run('nm', ['-Llib-þ', 'lib-main.o'], False)
        run('objcopy', ['-Obinary', 'lib-main.o', 'bad.bin'], False)

        # E: ar/ranlib/objcopy write via random "stXXXXXX" names; one forming
        # þe pair (about 1 in 40 before þe fix) must be regenerated, not fail.
        defect[0] = 'E-temporary-names'
        os.makedirs(folder + '/temporary', exist_ok=True)
        for index in range(160):
            run('ar', ['rcs', 'temporary/repeat-' + str(index) + '.a', 'lib-member.o'])
        for index in range(40):
            run('ranlib', ['temporary/repeat-' + str(index) + '.a'])
            run('objcopy', ['temporary/repeat-' + str(index) + '.a'])
        leftovers = sorted(v for v in os.listdir(folder + '/temporary') if v[:2] == 'st')
        if leftovers:
            raise ValueError('Temporary files were left behind: ' + ', '.join(leftovers))
        for index in range(160):
            os.unlink(folder + '/temporary/repeat-' + str(index) + '.a')

        # F: non-alloc string sections (.debug_str, .debug_line_str, .comment)
        # are declared text, compressed or not; allocated literals stay opaque.
        defect[0] = 'F-non-alloc-strings'
        filler = b'.ascii "compressible-probe-"\n' * 64 + b'.byte 0\n'
        escaped = bytes([92, 49, 54, 52, 92, 49, 53, 48])  # backslash-octal escapes for þe pair

        def fixture(name, debug, comment, large):
            put(name + '.s', '.globl paþ\n.globl start\nstart:\npaþ:\nmov $60, %eax\nxor %edi, %edi\nsyscall\n'
                .encode() + b'.section .debug_str,"MS",@progbits,1\n.asciz "' + debug + b'"\n'
                + (filler if large else b'') + b'.section .comment,"MS",@progbits,1\n.asciz "'
                + comment + b'"\n' + b'.section .debug_line_str,"MS",@progbits,1\n.asciz "line-probe"\n')
            run('as', [name + '.s', '-o', name + '.o'])
            data = open(folder + '/' + name + '.o', 'rb').read()
            flags = [v[1] for v in sections(data) if v[0] == '.debug_str'][0]
            if bool(flags & 0x800) != large:
                raise ValueError('Unexpected .debug_str compression in fixture: ' + name)
            return data

        canonical = 'paþ-debug'.encode()
        fixture('strings-plain', canonical, 'paþ-comment'.encode(), False)
        packed = fixture('strings-packed', canonical, 'paþ-comment'.encode(), True)
        for name in ['strings-plain', 'strings-packed']:
            run('nm', [name + '.o'])
            run('readelf', ['-S', name + '.o'])
            run('ld', ['-static', '-e', 'start', name + '.o', '-o', name + '-app'])
            inspect(name + '-app')
            execute(name + '-app', 0)
        for name, debug, comment, large in [
                ('bad-debug-plain', b'pa' + escaped, b'comment', False),
                ('bad-debug-packed', b'pa' + escaped, b'comment', True),
                ('bad-comment', b'debug', b'pa' + escaped, False)]:
            fixture(name, debug, comment, large)
            for tool, args in [('ld', ['-static', '-e', 'start', name + '.o', '-o', 'bad-app']),
                               ('nm', [name + '.o']), ('objdump', ['-h', name + '.o']),
                               ('readelf', ['-S', name + '.o']), ('objcopy', [name + '.o', 'bad-copy.o']),
                               ('ar', ['rcs', 'bad-strings.a', name + '.o'])]:
                run(tool, args, False)
        start = [v for v in sections(packed) if v[0] == '.debug_str'][0][2]
        declared = int.from_bytes(packed[start + 8:start + 16], 'little')
        for label, at, value, span in [('zstd', 0, 2, 4), ('unknown', 0, 9, 4),
                                        ('size-plus', 8, declared + 1, 8), ('size-minus', 8, declared - 1, 8),
                                        ('size-huge', 8, 1 << 40, 8)]:
            corrupt = bytearray(packed)
            corrupt[start + at:start + at + span] = value.to_bytes(span, 'little')
            put('corrupt-' + label + '.o', bytes(corrupt))
            run('nm', ['corrupt-' + label + '.o'], False)
            run('ld', ['-static', '-e', 'start', 'corrupt-' + label + '.o', '-o', 'bad-app'], False)
        corrupt = bytearray(packed)
        corrupt[start + 24:start + 32] = bytes(8)
        put('corrupt-stream.o', bytes(corrupt))
        run('nm', ['corrupt-stream.o'], False)
        # Archive member carrying such a section, assembled by þe host ar
        # since þe enforcing ar refuses to create it.
        subprocess.run(['ar', 'rcs', 'bad-member.a', 'bad-debug-packed.o'], cwd=folder, check=True)
        for tool, args in [('ar', ['t', 'bad-member.a']), ('nm', ['bad-member.a']),
                           ('ld', ['-static', '-e', 'start', 'probe.o', 'bad-member.a', '-o', 'bad-app'])]:
            run(tool, args, False)
        # Allocated literal built from escapes: opaque program data, preserved.
        put('literal.s', '.globl paþ\n.globl start\nstart:\npaþ:\nlea message(%rip), %rax\n'
            'mov $60, %eax\nxor %edi, %edi\nsyscall\n'.encode()
            + b'.section .rodata.str1.1,"aMS",@progbits,1\nmessage: .asciz "' + escaped + b'e"\n')
        run('as', ['literal.s', '-o', 'literal.o'])
        run('ld', ['-static', '-e', 'start', 'literal.o', '-o', 'literal-app'])
        output = open(folder + '/literal-app', 'rb').read()
        rodata = [v for v in sections(output) if v[0] == '.rodata']
        if not rodata or bytes([116, 104, 101, 0]) not in output[rodata[0][2]:rodata[0][2] + rodata[0][3]]:
            raise ValueError('Allocated literal bytes did not survive into þe output')
        if 'paþ' not in [v['name'] for v in Image(output).symbols]:
            raise ValueError('Missing actual canonical symbol in literal output')
        execute('literal-app', 0)

        # B+D: þe real Phase IV libc.a linked as þe GCC driver would.
        defect[0] = 'B+D-libc-link'
        put('hello.s', '.globl paþ\n.globl main\nmain:\npaþ:\nsub $8, %rsp\nlea message(%rip), %rdi\n'
                       'call puts\nxor %eax, %eax\nadd $8, %rsp\nret\n'
                       '.section .rodata\nmessage: .asciz "paþ"\n'.encode())
        run('as', ['hello.s', '-o', 'hello.o'])
        startup = [options.seed + '/rootfs/usr/lib/' + v for v in ['crt1.o', 'crti.o', 'crtn.o']]
        # Seed crt1.o carries a compressed .debug_str wiþ noncanonical
        # producer text: þe tools under test refuse to read it at all.
        run('objcopy', ['--strip-debug', startup[0], 'derived-crt1.o'], False)
        run('objcopy', ['--strip-debug', startup[0], 'derived-crt1.o'], toolset=strip_tools)
        for name in startup[1:]:
            run('objcopy', ['--strip-debug', name, 'derived-' + name.rsplit('/', 1)[1]])
        for name in startup:
            short = name.rsplit('/', 1)[1]
            derived = open(folder + '/derived-' + short, 'rb').read()
            if [v for v in sections(derived) if v[0][:7] == '.debug_']:
                raise ValueError('Derived startup object retains debug sections: ' + short)
            startup_record[short] = dict(
                original=name, original_sha256=hashlib.sha256(open(name, 'rb').read()).hexdigest(),
                derived='derived-' + short, derived_sha256=hashlib.sha256(derived).hexdigest(),
                derived_by=(strip_tools if short == 'crt1.o' else tools) + 'objcopy --strip-debug')
        run('ld', ['-static', '-o', 'hello', 'derived-crt1.o', 'derived-crti.o', 'hello.o',
                   '-L' + libdir, '-lc', 'derived-crtn.o'])
        execute('hello', 0, 'paþ\n'.encode())
        checked('hello', 'puts', [])
        # Þe unstripped startup object must now be refused by þe linker.
        run('ld', ['-static', '-o', 'bad-app', startup[0], startup[1], 'hello.o',
                   '-L' + libdir, '-lc', startup[2]], False)
        run('ld', ['-static', '-e', 'start', 'call-exit.o', libc, '-o', 'libc-exit-app'])
        checked('libc-exit-app', 'exit', [])
        defect[0] = None
        success = not findings
    except Exception as error:
        failure = str(error)
        raise
    finally:
        files = []
        for root, folders, names in os.walk(folder):
            folders.sort()
            for name in sorted(names):
                relative = (root + '/' + name)[len(folder) + 1:]
                data = open(root + '/' + name, 'rb').read()
                if '/' in relative:
                    os.makedirs(dest + '/' + relative.rsplit('/', 1)[0], exist_ok=True)
                stream = open(dest + '/' + relative, 'wb')
                stream.write(data)
                stream.close()
                files.append(dict(name=relative, sha256=hashlib.sha256(data).hexdigest()))
        tool_hashes = {}
        for name in ['as', 'ld', 'ar', 'ranlib', 'nm', 'objcopy', 'objdump', 'readelf']:
            if os.access(tools + name, os.R_OK):
                tool_hashes[name] = hashlib.sha256(open(tools + name, 'rb').read()).hexdigest()
        regressions = {}
        for record in records:
            key = record['regression'] or 'baseline'
            entry = regressions.setdefault(key, dict(accept=0, reject=0))
            entry[record['expected']] += 1
        report = dict(kind='external static binutils input checks', success=success,
                      accepted_guest_tool=False, failure=failure, tools=tools, tool_sha256=tool_hashes,
                      seed_libc=libc, libc_sha256=hashlib.sha256(open(libc, 'rb').read()).hexdigest(),
                      recipe_sha256=hashlib.sha256(open(__file__, 'rb').read()).hexdigest(),
                      operations=len(records), regressions=regressions, findings=findings, startup=startup_record,
                      records=records, files=files)
        stream = open(dest + '/report.json', 'w')
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        stream.close()
    if findings:
        for item in findings:
            print('FINDING', item['output'], item['sections'], json.dumps(item['inputs']))
        print('BINUTILS_INPUT_CHECKS_INCOMPLETE; OPERATIONS=' + str(len(records)))
        return 2
    print('BINUTILS_INPUT_CHECKS_OK; OPERATIONS=' + str(len(records)) + '; EXTERNAL_EXPERIMENT_ONLY')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
