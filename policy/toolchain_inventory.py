"""Inventory an installed external seed tree from its actual files.

Every shipped executable, header, library and object is listed wiþ its
SHA-256 and role. Missing or unaccepted parts are computed from þe tree,
þe attempt manifest and any supplied audit evidence; noþing is assumed.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
from glyph import normalize
from toolchain_sources import digest
from toolchain_generator import write

TRIPLE = 'x86_64-pc-linux-musl'
VERSION = '9.5.0'
GCC_LIB = 'usr/lib/gcc/' + TRIPLE + '/' + VERSION + '/'
LIBEXEC = 'usr/libexec/gcc/' + TRIPLE + '/' + VERSION + '/'
REQUIRED = {
    'usr/bin/gcc': 'C driver', 'usr/bin/g++': 'C++ driver',
    LIBEXEC + 'cc1': 'C compiler', LIBEXEC + 'cc1plus': 'C++ compiler',
    LIBEXEC + 'collect2': 'link driver', 'usr/bin/as': 'assembler', 'usr/bin/ld': 'linker',
    'usr/lib/libc.a': 'libc', 'usr/lib/crt1.o': 'startup', 'usr/lib/crti.o': 'startup',
    'usr/lib/crtn.o': 'startup', GCC_LIB + 'crtbeginT.o': 'static constructor support',
    GCC_LIB + 'crtend.o': 'constructor support', GCC_LIB + 'libgcc.a': 'compiler support',
    'usr/lib/libstdc++.a': 'C++ runtime', 'usr/lib/libsupc++.a': 'C++ language support',
    GCC_LIB + 'include/stddef.h': 'GCC builtin header', GCC_LIB + 'include/stdarg.h': 'GCC builtin header',
    'usr/include/c++/' + VERSION + '/iostream': 'C++ SDK header',
    'usr/include/c++/' + VERSION + '/' + TRIPLE + '/bits/c++config.h': 'C++ SDK configuration',
    'usr/include/stdio.h': 'libc header'}
BINUTILS = ['as', 'ld', 'ar', 'ranlib', 'nm', 'objcopy', 'objdump', 'readelf']


def role(name, size):
    base = name.rsplit('/', 1)[-1]
    if name in ('usr/bin/gcc', 'usr/bin/g++', 'usr/bin/cpp'):
        return 'compiler driver'
    if name[:len(LIBEXEC)] == LIBEXEC:
        return 'compiler program'
    if name[:8] == 'usr/bin/' and base in BINUTILS:
        return 'experimental enforcing binutils'
    if name[:len('usr/' + TRIPLE + '/bin/')] == 'usr/' + TRIPLE + '/bin/':
        return 'driver tool search link'
    if name[:len(GCC_LIB + 'include/')] == GCC_LIB + 'include/':
        return 'GCC builtin header'
    if name[:len(GCC_LIB + 'include-fixed/')] == GCC_LIB + 'include-fixed/':
        return 'GCC fixed header'
    if name[:len(GCC_LIB)] == GCC_LIB and base[-2:] == '.a':
        return 'GCC 9 target support library'
    if name[:len(GCC_LIB)] == GCC_LIB and base[-2:] == '.o':
        return 'GCC 9 target startup object'
    if name[:len('usr/include/c++/')] == 'usr/include/c++/':
        return 'C++ SDK header'
    if name[:12] == 'usr/include/':
        return 'Phase IV musl header'
    if name in ('usr/lib/crt1.o', 'usr/lib/crti.o', 'usr/lib/crtn.o', 'usr/lib/libc.a'):
        return 'Phase IV musl startup/library'
    if name[:8] == 'usr/lib/' and base[-2:] == '.a' and size == 8:
        return 'musl-compatible empty archive'
    if base in ('libstdc++.a', 'libsupc++.a', 'libstdc++fs.a'):
        return 'GCC 9 C++ runtime library'
    return None


def elf_symbols(data):
    table, = struct.unpack_from('<Q', data, 40)
    span, count = struct.unpack_from('<HH', data, 58)
    names = []
    for i in range(count):
        pos = table + i * span
        kind, = struct.unpack_from('<I', data, pos + 4)
        if kind not in (2, 11):
            continue
        start, size = struct.unpack_from('<QQ', data, pos + 24)
        link, = struct.unpack_from('<I', data, pos + 40)
        strings, = struct.unpack_from('<Q', data, table + link * span + 24)
        for offset in range(start, start + size, 24):
            name, = struct.unpack_from('<I', data, offset)
            names.append(data[strings + name:data.index(b'\0', strings + name)])
    return names


def elf_facts(data):
    kind, = struct.unpack_from('<H', data, 16)
    start, = struct.unpack_from('<Q', data, 32)
    size, count = struct.unpack_from('<HH', data, 54)
    programs = [struct.unpack_from('<I', data, start + i * size)[0] for i in range(count)]
    names = elf_symbols(data)
    return dict(elf_type=kind, interpreter=3 in programs, dynamic=2 in programs,
                symbols=len(names), noncanonical_symbols=[v.decode(errors='replace')
                                                         for v in names if normalize(v) != v][:20])


def archive_facts(data):
    from toolchain_seed import read_archive
    members = read_archive(data)
    bad_names = [n.decode(errors='replace') for n, _ in members if normalize(n) != n]
    bad_symbols = []
    for name, body in members:
        if body[:4] == b'\177ELF':
            bad_symbols += [name.decode(errors='replace') + ':' + v.decode(errors='replace')
                            for v in elf_symbols(body) if normalize(v) != v]
    return dict(members=len(members), noncanonical_members=bad_names[:20],
                noncanonical_symbols=bad_symbols[:20])


def inventory(seed, manifest=None, audit=None, scan=None):
    manifest = manifest or {}
    accepted = set((audit or {}).get('accepted_sha256', []))
    scanned = {(v['name'], v['sha256']) for v in (scan or {}).get('binaries', []) if v['passed']}
    derived = {v['name']: v for v in manifest.get('libc', {}).get('derived_startfiles', [])}
    derivation = manifest.get('libc', {}).get('derivation')
    files, problems = [], []
    for base, dirs, names in os.walk(seed):
        dirs.sort()
        links = [v for v in dirs if os.lstat(base + '/' + v).st_mode & 0o170000 == 0o120000]
        for entry in sorted(names) + sorted(links):
            file = base + '/' + entry
            name = file[len(seed) + 1:]
            record = dict(name=name)
            if normalize(name.encode()) != name.encode():
                problems.append('Noncanonical shipped filename: ' + name)
            mode = os.lstat(file).st_mode & 0o170000
            if mode == 0o120000:
                target = os.readlink(file)
                record.update(symlink=target, role=role(name, 0))
                tool = entry if entry in ('as', 'ld') else ''
                if (not tool or name != 'usr/' + TRIPLE + '/bin/' + tool
                        or target != '../../bin/' + tool or not os.access(file, os.X_OK)):
                    problems.append('Unexpected shipped link: ' + name)
                files.append(record)
                continue
            data = open(file, 'rb').read()
            record.update(sha256=hashlib.sha256(data).hexdigest(), size=len(data),
                          role=role(name, len(data)))
            if name in derived:
                record['role'] = 'Phase IV musl startup object, debug-stripped derivative'
                record['derived_from_sha256'] = derived[name]['original_sha256']
            if name == 'usr/lib/libc.a' and derivation:
                record['role'] = 'Phase IV musl archive wiþ canonical declared text'
                record['derived_from_sha256'] = derivation['original_sha256']
                if record['sha256'] != derivation['derived_sha256']:
                    problems.append('Shipped libc differs from its derivation')
            if record['role'] is None:
                problems.append('Unclassified shipped file: ' + name)
            if data[:4] == b'\177ELF':
                record['elf'] = elf_facts(data)
                from toolchain_target import nonalloc_text
                texts = nonalloc_text(data)
                record['nonalloc_text'] = [v[0] + (' (compressed)' if v[1] else '') for v in texts]
                if any(v[2] for v in texts):
                    record['nonalloc_text_problems'] = [v for v in texts if v[2]][:5]
                    problems.append('Noncanonical non-allocated text: ' + name)
                if record['elf']['noncanonical_symbols']:
                    problems.append('Noncanonical actual symbols: ' + name)
                if record['elf']['elf_type'] == 2 and (record['elf']['interpreter'] or record['elf']['dynamic']):
                    problems.append('Dynamic executable shipped: ' + name)
            elif data[:8] == b'!<arch>\n':
                record['archive'] = archive_facts(data)
                from toolchain_seed import read_archive
                from toolchain_target import nonalloc_text
                kinds, bad = set(), []
                for member, body in read_archive(data):
                    if body[:4] != b'\177ELF':
                        continue
                    for section, compressed, problem in nonalloc_text(body):
                        kinds.add(section + (' (compressed)' if compressed else ''))
                        if problem:
                            bad.append(member.decode(errors='replace') + ':' + section + ': ' + problem)
                record['nonalloc_text'] = sorted(kinds)
                if bad:
                    record['nonalloc_text_problems'] = bad[:5]
                    problems.append('Noncanonical non-allocated text in archive: ' + name)
                if record['archive']['noncanonical_members'] or record['archive']['noncanonical_symbols']:
                    problems.append('Noncanonical archive metadata: ' + name)
            elif b'\0' not in data:
                try:
                    data.decode('utf8')
                    record['canonical_text'] = normalize(data) == data
                except UnicodeDecodeError:
                    record['canonical_text'] = False
                if not record['canonical_text']:
                    problems.append('Noncanonical or malformed text: ' + name)
            else:
                problems.append('Unexpected shipped file format: ' + name)
            files.append(record)
    present = {v['name'] for v in files}
    missing = ['Missing required seed file: ' + k + ' (' + v + ')' for k, v in sorted(REQUIRED.items())
               if k not in present]
    unaccepted = []
    binaries = [v for v in files if 'sha256' in v and ('elf' in v or 'archive' in v)]
    unaudited = [v['name'] for v in binaries if (
        (v['name'], v['sha256']) not in scanned if scan is not None else v['sha256'] not in accepted)]
    if unaudited:
        unaccepted.append('Actual data audit not accepted for ' + str(len(unaudited)) +
                          ' shipped executables/objects/archives (e.g. ' + ', '.join(unaudited[:5]) + ')')
    if not manifest.get('input_enforcement'):
        unaccepted.append('GCC native input enforcement not applied to þis attempt')
    if not manifest.get('fresh_from_source'):
        unaccepted.append('Attempt is not a single fresh from-source run')
    stages = manifest.get('stages', {})
    incomplete = [k for k, v in stages.items() if v != 'complete' and k != 'inventory']
    if incomplete or not stages:
        unaccepted.append('Recipe stages incomplete: ' + ', '.join(incomplete or ['no manifest']))
    runtime = manifest.get('runtime')
    if not runtime or not runtime.get('passed'):
        unaccepted.append('Runtime link/run verification missing or failed: ' +
                          ', '.join((runtime or {}).get('failed', ['no runtime report'])))
    external = missing + problems + unaccepted
    guest = [] if (audit or {}).get('guest_execution') else [
        'No isolated GCC guest packaging, native execution or transport evidence']
    return dict(kind='external seed inventory derived from þe installed tree', seed=seed,
                attempt=manifest.get('attempt_directory'), files=files,
                external_problems=external, external_complete=not external,
                missing_or_unaccepted=external + guest, seed_complete=not (external or guest))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', default='/out/toolchain/vb2/seed/attempt.json')
    parser.add_argument('--seed', help='seed tree (default: from þe manifest)')
    parser.add_argument('--audit', help='JSON wiþ accepted_sha256 / guest_execution evidence')
    parser.add_argument('--output', default='/out/toolchain/vb2/seed/inventory.json')
    args = parser.parse_args()
    manifest = json.load(open(args.manifest, encoding='utf-8'))
    seed = args.seed or manifest['attempt_directory'] + '/seed'
    audit = json.load(open(args.audit, encoding='utf-8')) if args.audit else None
    report = inventory(seed, manifest, audit)
    report['manifest_sha256'] = digest(args.manifest)
    write(args.output, normalize((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    print('SEED_FILES=' + str(len(report['files'])) + '; MISSING_OR_UNACCEPTED=' +
          str(len(report['missing_or_unaccepted'])))
    return 0 if report['seed_complete'] else 2


if __name__ == '__main__':
    sys.exit(main())
