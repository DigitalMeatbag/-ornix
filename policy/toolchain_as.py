"""Rebuild GNU as in an isolated native libc guest from recorded C projections."""
import argparse
import json
import os
import re
import shlex
import subprocess
import tempfile
from collections import Counter

from bootstrap_evidence import extract_files
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
from toolchain_guest import load
from toolchain_inputs import gas_cleanup, readelf_utf8
from toolchain_musl import save
from toolchain_proof import prove, unique_object
from toolchain_repro import image, project
from toolchain_seed_scan import inspect
from toolchain_sources import digest
from toolchain_target import elf_programs, write
from toolchain_tool_audit import ADAPTER, optab_claims, strip


def read_bytes(file):
    stream = open(file, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


def inventory(base):
    record = base + '/binutils/build-4.json'
    manifest = load(record)
    folder = base + '/seed-23/audit/binutils'
    link = load(folder + '/relink.json')
    item, = [v for v in link['results'] if v['tool'] == 'as']
    raw = read_bytes(folder + '/as.map')
    if (link['original'] != manifest['attempt_directory'] or item['status'] or
            item['original_sha256'] != item['relinked_sha256'] or sha(raw) != item['map_sha256']):
        raise ValueError('Unverified assembler link map')
    text = raw.decode()
    units = [('gas', obj) for obj in re.findall(r'^LOAD ([\w/-]+\.o)$', text, re.M) if obj[0] != '/']
    groups = {'libbfd': 'bfd', 'libiberty': 'libiberty', 'libsframe': 'libsframe', 'libz': 'zlib'}
    for lib, obj in re.findall(r'^\S+/(lib\w+)\.a\(([\w.-]+\.o)\)', text.split('Discarded input sections')[0], re.M):
        if lib in groups:
            units.append((groups[lib], obj))
    if (len(set(units)) != len(units) or Counter(k for k, _ in units) !=
            dict(gas=39, bfd=44, libiberty=32, libsframe=1, zlib=9)):
        raise ValueError('Unexpected generation 4 assembler closure')
    return dict(units=units, build=manifest['build_directory'], map_sha256=sha(raw),
                manifest_sha256=digest(record), relink_sha256=digest(folder + '/relink.json'))


def flags_for(recipe, target, cwd='.'):
    def fallback(match):
        src, prefix = match.groups()
        return src if os.access(cwd + '/' + src, os.F_OK) else prefix + src

    for line in recipe.replace('\\\n', ' ').splitlines():
        if ADAPTER[3:] not in line:
            continue
        command = line.split(ADAPTER[3:], 1)[1].split('&&')[0].split(';')[0]
        # Automake may emit a source directory fallback for per-target objects.
        command = re.sub(r"`test -f '?([\w.-]+\.c)'? \|\| echo '?(/[\w./-]+/)'?`\1", fallback, command)
        if '`' in command:
            raise ValueError('Unsupported shell expansion in ' + target)
        args = shlex.split(command)
        if '-c' not in args or '-o' not in args or args[args.index('-o') + 1] != target:
            continue
        src, = [v for v in args if v[-2:] == '.c']
        flags = []
        it = iter(args)
        for v in it:
            if v in ('-o', '-MT', '-MF', '-MQ'):
                next(it)
            elif v not in (src, '-c', '-MD', '-MMD', '-MP'):
                flags.append(v)
        return src, flags
    raise ValueError('Missing configured recipe for ' + target)


def final_edits(edits):
    expected = {}
    for edit in edits:
        name = edit['name']
        if name in expected and expected[name] != edit['original_sha256']:
            raise ValueError('Broken edit chain for ' + name)
        expected[name] = edit['sha256']
    return expected


def prepare(base, out, extra=None):
    os.mkdir(out)
    plan = inventory(base)
    if extra:
        from toolchain_closure import report
        closure = report(base, extra)
        if closure['missing_maps']:
            raise ValueError('Incomplete binutils closure')
        plan.update(units=closure['additional'], closure=closure)
    build = plan['build']
    root = build.rsplit('/', 1)[0] + '/input/binutils-2.44/'
    manifest = load(base + '/binutils/build-4.json')
    if digest(manifest['input_gate_header']) != manifest['input_gate_sha256']:
        raise ValueError('Changed input gate')
    for file, expected in final_edits(manifest['input_edits'] + manifest['source_edits']).items():
        if digest(root + file) != expected:
            raise ValueError('Changed configured source ' + file)
    scratch = tempfile.TemporaryDirectory()
    try:
        _, plan['pinned'] = optab_claims(build, scratch.name)
    finally:
        scratch.cleanup()
    projections = []
    for i, (group, obj) in enumerate(plan['units']):
        cwd = build + '/' + group
        target = obj[:-2] + '.lo' if group in ('bfd', 'libsframe', 'opcodes', 'libctf') else obj
        unit = re.sub(r'^(libz_a|libsframe_la|libctf_la|libctf_nobfd_la)-', '', obj[:-2]) + '.c'
        folder = root + group + '/'
        name = ('v' if extra else 'u') + '%03d' % i
        dependency = unit if os.access(cwd + '/' + unit, os.F_OK) else folder + unit
        cmd = ['make', '-n', 'V=1', ADAPTER, '-W', dependency, target]
        dry = subprocess.check_output(cmd, cwd=cwd)
        write(out + '/' + name + '.log', dry)
        src, flags = flags_for(dry.decode(), target, cwd)
        src = cwd + '/' + src if src[0] != '/' else src
        entry = project(out, name, cwd, src, flags, 'gcc')
        patch = {('binutils', 'readelf.o'): readelf_utf8, ('gas', 'as.o'): gas_cleanup}.get((group, obj))
        if patch:
            file = out + '/' + entry['file']
            updated = patch(read_bytes(file).decode()).encode()
            if normalize(updated) != updated:
                raise ValueError('Noncanonical edited projection')
            write(file, updated)
            entry.update(original_projection_sha256=entry['sha256'], sha256=sha(updated),
                         edit=patch.__name__)
        projections.append(dict(entry, group=group, obj=obj, command=cmd, recipe_sha256=sha(dry)))
    save(out + '/projections.json', dict(plan, projections=projections))


def check_runtime(base):
    replacement = base + '/native-libc-replace-1'
    accepted = replacement + '/guest/acceptance.json'
    result = load(accepted)
    pkg = load(replacement + '/package.json')
    runtime = {pkg['driver_files'][k]: v for k, v in pkg['runtime'].items()}
    serial = read_bytes(replacement + '/guest/serial.log')
    if (not result['accepted'] or result['guest_exit'] != 0 or
            result['package_sha256'] != digest(replacement + '/package.json') or
            pkg['kernel_sha256'] != digest(replacement + '/seed-kernel') or
            pkg['initramfs_sha256'] != digest(replacement + '/seed-initramfs.gz') or
            sha(serial) != result['transcript_sha256'] or runtime != result['runtime_sha256']):
        raise ValueError('Unexpected libc selection')
    expected = {v['name']: v['sha256'] for v in result['artifacts']}
    expected.update(runtime)
    files = extract_files(serial, set(expected))
    if {k: sha(v) for k, v in files.items()} != expected:
        raise ValueError('Replacement serial artifacts changed')
    return dict(resolved=runtime, acceptance_sha256=digest(accepted), package_sha256=result['package_sha256'],
                transcript_sha256=sha(serial), initramfs_sha256=pkg['initramfs_sha256'],
                kernel_sha256=pkg['kernel_sha256'])


def package(base, inputs, out, extra=None):
    replacement = base + '/native-libc-replace-1'
    accepted = replacement + '/guest/acceptance.json'
    runtime = check_runtime(base)['resolved']
    plan = inventory(base)
    source = load(inputs + '/projections.json')
    if extra:
        from toolchain_closure import report
        closure = report(base, extra)
        if closure['missing_maps'] or source['closure'] != json.loads(json.dumps(closure)):
            raise ValueError('Unexpected binutils maps')
        plan['units'] = closure['additional']
    if [[k, v] for k, v in plan['units']] != [[p['group'], p['obj']] for p in source['projections']]:
        raise ValueError('Incomplete assembler closure')
    image(inputs, replacement, accepted, out)
    file = out + '/package.json'
    save(file, dict(load(file), assembler=True, resolved=runtime, additional=bool(extra),
                    backend=None if extra else 'u%03d.o' % plan['units'].index(('gas', 'config/tc-i386.o'))))


OPAQUE = bytes([116, 104, 84, 72, 255, 0, 195, 128])
GATE = b'binutils: noncanonical text, malformed input, or unsupported scope\n'
BAD = {
    'source': r"printf '\164\150:\n' > bad.s",
    'utf8': r"printf '\377\n' > bad.s",
    'macro': r"printf '.macro probe a,b\n.globl \\a\\b\n\\a\\b:\n.byte 0\n.endm\nprobe t,h\n' > bad.s",
}
OUTPUTS = {'native-as', 'probe.o', 'app', 'build.log'} | {k + '.log' for k in BAD}
OBJECTS = {'u%03d.o' % i for i in range(125)}
ADDITIONAL = {'v%03d.o' % i for i in range(104)}


async def rebuild(pkg, check):
    extra = pkg.get('additional')
    objects = ADDITIONAL if extra else OBJECTS
    if set(pkg['sources']) != {k[:-1] + 'i' for k in objects}:
        raise ValueError('Unexpected GNU as inputs')
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', ': > build.log')
    await compile_units(pkg, check)
    if not extra:
        await exercise(check)
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    await check('OBJECTS', "printf '\\n' && ./evidence " + ('v' if extra else 'u') + '*.o', 1200)
    files = ({'build.log'} if extra else OUTPUTS) | set(pkg['resolved'])
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(files)), 1200)
    return files | objects


async def compile_units(pkg, check):
    for src in sorted(pkg['sources']):
        cmd = ('/usr/bin/gcc -std=gnu99 -O2 -g0 -fno-PIE -fno-jump-tables -c /src/repro/' +
               src + ' -o ' + src[:-2] + '.o')
        await check(src[:-2], cmd + ' >> build.log 2>&1 || { cat build.log; false; }', 600)


async def exercise(check):
    await check('LINK', '/usr/bin/gcc -static -o native-as u*.o >> build.log 2>&1 && '
                'test ! -s build.log || { cat build.log; false; }', 300)
    await check('FIXTURE', r"""printf '\164\150\124\110\377\000\303\200' > opaque.bin &&
printf '.globl paþ\npaþ: ret\n' > include.s &&
printf '.include "include.s"\n.text\n.globl start\nstart:\nmov $60, %%rax\nxor %%rdi, %%rdi\nsyscall\n.section .opaque,"a"\n.incbin "opaque.bin"\n' > probe.s""".replace('\n', ' '))
    await check('ASSEMBLE', '( ./native-as probe.s -o probe.o && /usr/bin/ld -static -e start probe.o -o app '
                '&& ./app ) >> build.log 2>&1 && test ! -s build.log || { cat build.log; false; }')
    for name, fixture in BAD.items():
        await check('REJECT', fixture + ' && { if ./native-as bad.s -o bad.o > ' + name +
                    '.log 2>&1; þen false; else test "$?" = 1 && test ! -e bad.o; fi; }')


def elf_record(name, data, kind, symbols, proofs):
    fingerprint = sha(data)
    covered = {p['candidate']['file_offset'] for p in proofs
               if p['status'] == 'proven' and p['artifact_sha256'] == fingerprint}
    record = inspect(name, data, {sha(data): covered})
    image_data = Image(data)
    missing = sorted(set(symbols) - {s['name'] for s in image_data.symbols if s['section']})
    actual, segments = elf_programs(data)
    valid = (actual == kind and data[18:20] == bytes([62, 0]) and not missing
             and (not segments if kind == 1 else 1 in segments and not {2, 3}.intersection(segments)))
    return dict(record, elf_type=actual, program_types=segments, missing_symbols=missing,
                proofs=proofs, passed=valid and record['passed'])


def probe_record(name, data):
    elf = Image(data)
    pos, = [i for i, v in enumerate(elf.names) if v == '.opaque']
    section = elf.sections[pos]
    start, size = section[4:6]
    if section[1] != 1 or data[start:start + size] != OPAQUE:
        raise ValueError('Opaque section changed')
    code, = [i for i, v in enumerate(elf.names) if v == '.text']
    section = elf.sections[code]
    expected = bytes.fromhex('c348c7c03c0000004831ff0f05')
    if section[5] != len(expected) or data[section[4]:section[4]+section[5]] != expected:
        raise ValueError('Unexpected assembled instructions')
    for symbol, offset in [('paþ', 0), ('start', 1)]:
        entry, = [s for s in elf.symbols if s['name'] == symbol]
        if entry['section'] != code or entry['value'] != section[3] + offset or entry['info'] >> 4 != 1:
            raise ValueError('Unexpected probe symbol ' + symbol)
    if name == 'app' and int.from_bytes(data[24:32], 'little') != section[3] + 1:
        raise ValueError('Unexpected program entry')
    proofs = [dict(status='proven', candidate=dict(section='.opaque', file_offset=start + i,
                   bytes=OPAQUE[i:i+2].hex()), classification='exact incbin fixture',
                   artifact_sha256=sha(data), payload_sha256=sha(OPAQUE))
              for i in range(size - 1) if normalize(OPAQUE[i:i+2]) != OPAQUE[i:i+2]]
    return elf_record(name, data, 1 if name == 'probe.o' else 2, ['paþ', 'start'], proofs)


def linked_proofs(data, backend, proofs):
    elf = Image(data)
    table = unique_object(elf, 'i386_optab')
    obj = Image(backend)
    if elf.payload(table) != obj.payload(unique_object(obj, 'i386_optab')):
        raise ValueError('Linked table differs from native object')
    result = []
    for candidate in data_candidates(data):
        offset = candidate['file_offset'] - elf.offset(table)
        for proof in proofs:
            if (proof['status'] == 'proven' and proof['artifact_sha256'] == sha(backend)
                    and proof['object_sha256'] == sha(elf.payload(table)) and proof['relative_offset'] == offset and
                    candidate['objects'] == ['i386_optab'] and candidate['bytes'] == proof['candidate']['bytes']
                    and candidate['virtual_address'] == table['value'] + offset):
                result.append(dict(status='proven', classification='identical native numeric table',
                                   candidate=candidate, artifact_sha256=sha(data), input_sha256=sha(backend),
                                   table_sha256=sha(elf.payload(table)), relative_offset=offset,
                                   fields=proof['fields']))
    return result


def verify_session(base, run, markers, outputs, parent=None):
    guest = run + '/guest'
    pkg = load(run + '/package/package.json')
    session = load(guest + '/acceptance.json')
    serial = read_bytes(guest + '/serial.log')
    replacement = (parent or base + '/native-libc-replace-1') + '/guest/acceptance.json'
    accepted = load(replacement)
    source = load(run + '/inputs/projections.json')
    if (check_runtime(base)['resolved'] != pkg['resolved']
            or digest(run + '/inputs/projections.json') != pkg['projections_sha256']
            or digest(run + '/package/seed-initramfs.gz') != pkg['initramfs_sha256']
            or digest(run + '/package/seed-kernel') != pkg['kernel_sha256']
            or pkg['kernel_sha256'] != load(base + '/native-libc-replace-1/package.json')['kernel_sha256']
            or pkg['sources'] != {v['file']: v['sha256'] for v in source['projections']}):
        raise ValueError('Changed assembler inputs')
    isolation, = load(guest + '/isolation.json')
    host = isolation['HostConfig']
    if (host['NetworkMode'] != 'none' or isolation['Mounts'] or not host['ReadonlyRootfs']
            or isolation['Image'] != session['runtime_image']
            or isolation['Config']['Labels']['org.glyph.package-sha256'] != session['package_sha256']):
        raise ValueError('Unexpected guest isolation')
    if (session['guest_exit'] != 0 or session['transcript_sha256'] != sha(serial)
            or session['package_sha256'] != digest(run + '/package/package.json')
            or not accepted['accepted'] or pkg['replacement_acceptance_sha256'] != digest(replacement)
            or pkg['resolved'] != accepted['runtime_sha256'] or not (pkg.get('assembler') or pkg.get('driver'))):
        raise ValueError('Unexpected assembler session')
    text = serial.split('Þornix:'.encode(), 1)[1].replace(b'\r', b'')
    markers = ['READY', 'TOOLS'] + ['RUNTIME'] * len(pkg['resolved']) + ['BEGIN'] + markers
    if (normalize(text) != text or b'reboot: Power down' not in text or
            b'\nGCC_GUEST_FAIL\n' in text or
            re.findall(r'^GCC_GUEST_(\w+)_OK$', text.decode(), re.M) != markers):
        raise ValueError('Incomplete native assembler transcript')
    files = extract_files(serial, outputs | set(pkg['resolved']))
    for name, expected in pkg['resolved'].items():
        if sha(files.pop(name)) != expected or name.encode() + b'\n\nGCC_GUEST_RUNTIME_OK\n' not in text:
            raise ValueError('Runtime mismatch')
    for name, data in files.items():
        if sha(data) != session['artifacts'][name] or digest(guest + '/artifacts/' + name) != sha(data):
            raise ValueError('Altered native artifact ' + name)
    return pkg, files


def audit(base, run, extra=None):
    guest = run + '/guest'
    plan = inventory(base)
    source = load(run + '/inputs/projections.json')
    units = plan['units']
    objects = ADDITIONAL if extra else OBJECTS
    if extra:
        from toolchain_closure import report
        closure = report(base, extra)
        if closure['missing_maps'] or source['closure'] != json.loads(json.dumps(closure)):
            raise ValueError('Changed link maps')
        units = closure['additional']
    if len(units) != len(objects) or len(source['projections']) != len(units):
        raise ValueError('Unexpected object count')
    for i, unit in enumerate(source['projections']):
        file = ('v' if extra else 'u') + '%03d' % i
        if ((unit['group'], unit['obj']) != units[i] or unit['file'] != file + '.i'
                or digest(run + '/inputs/' + unit['file']) != unit['sha256']
                or digest(run + '/inputs/' + file + '.log') != unit['recipe_sha256']
                or digest(unit['source']) != unit['source_sha256']):
            raise ValueError('Changed unit ' + file)
    markers = [v[:-2] for v in sorted(objects)]
    if not extra:
        markers += ['LINK', 'FIXTURE', 'ASSEMBLE'] + ['REJECT'] * len(BAD)
    pkg, files = verify_session(base, run, markers + ['HELPER', 'OBJECTS', 'TRANSPORT'],
                                objects | ({'build.log'} if extra else OUTPUTS))
    if extra:
        records = [elf_record(k, files[k], 1, [], []) for k in sorted(objects)]
        passed = not files['build.log'] and all(v['passed'] for v in records)
        save(guest + '/additional-audit.json', dict(accepted=False, units_passed=passed,
             clean_build=not files['build.log'], session_sha256=digest(guest + '/acceptance.json'), artifacts=records))
        print('ADDITIONAL_UNITS_PASSED=' + str(passed))
        return 2
    if pkg['backend'] != 'u%03d.o' % units.index(('gas', 'config/tc-i386.o')):
        raise ValueError('Incorrect backend')
    diagnostics = {k: files[k + '.log'] == GATE for k in BAD}
    diagnostics['clean_build'] = not files['build.log']
    scratch = tempfile.TemporaryDirectory()
    try:
        claims, _ = optab_claims(plan['build'], scratch.name)
    finally:
        scratch.cleanup()
    backend = files[pkg['backend']]
    claim = dict(claims['i386_optab'], kind='member-table', artifact_sha256=sha(backend))
    proofs = [strip(prove(backend, c, claim, [])) for c in data_candidates(backend)]
    data = files['native-as']
    records = [elf_record(pkg['backend'], backend, 1, ['md_assemble'], proofs),
               elf_record('native-as', data, 2, ['main', 'md_assemble'], linked_proofs(data, backend, proofs))]
    records.extend(probe_record(k, files[k]) for k in ('probe.o', 'app'))
    records.extend(elf_record(k, files[k], 1, [], []) for k in sorted(OBJECTS - {pkg['backend']}))
    passed = all(diagnostics.values()) and all(r['passed'] for r in records)
    save(guest + '/assembler-audit.json', dict(accepted=False, assembler_passed=passed,
         scope='GNU as from externally configured projections', diagnostics=diagnostics,
         runtime=pkg['resolved'], session_sha256=digest(guest + '/acceptance.json'), artifacts=records))
    print('NATIVE_AS_PASSED=' + str(passed))
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inventory', 'prepare', 'image', 'audit'])
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('--extra', help='Prepare additional binutils units from verified relinks')
    args = parser.parse_args()
    base, run = args.base, args.run
    inputs = run + '/inputs'
    if args.action == 'inventory':
        os.mkdir(run)
        save(run + '/inventory.json', dict(inventory(base), replacement=check_runtime(base)))
    elif args.action == 'prepare':
        prepare(base, inputs, args.extra)
    elif args.action == 'image':
        package(base, inputs, run + '/package', args.extra)
    else:
        return audit(base, run, args.extra)


if __name__ == '__main__':
    raise SystemExit(main())
