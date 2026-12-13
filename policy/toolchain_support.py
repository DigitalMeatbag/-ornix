"""V-B.8 bounded target runtime rebuild from canonical C and C++ trees."""
import argparse
import json
import os
import re
import subprocess
import tempfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session, write
from toolchain_compiler_audit import declared_tables
from toolchain_evidence import Image
from toolchain_frontend_guest import native_tools
from toolchain_proof import archive_members
from toolchain_target import lexical, loaded_view

SEED = '1e060c2a31eb3a3b90413aa285592bece34aa8da358180dc438102a61a6e4293'
AUDITS = dict(cc1='b4ea721a894fdf761dcda7d42026fa69ce1b095ccfb774c291e3f10ffaf19897',
              cc1plus='20fa24aa7f03603342bd8a1481e9d446a99754b824cfcd43250bbc20faea15e7')
START = {'crtbeginT.o': 377, 'crtend.o': 378}
GCC = {'unwind-dw2.o': 103, 'unwind-dw2-fde-dip.o': 96, '_popcountsi2.o': 155}


def reference(base):
    file = base + '/seed-23/attempt.json'
    if digest(file) != SEED:
        raise ValueError('Changed seed recipe')
    seed = load(file)
    record = seed['target_invocations']
    lines = read_bytes(record['file']).splitlines(True)[:record['count']]
    if sha(b''.join(lines)) != record['sha256']:
        raise ValueError('Changed target transcript')
    root = seed['attempt_directory']
    selected = {}
    for tool, fingerprint in AUDITS.items():
        file = base + '/cycle-' + tool + '-link-2/guest/link-audit.json'
        if digest(file) != fingerprint:
            raise ValueError('Changed runtime selection')
        link = load(file)
        for lib in ['libstdc++.a', 'libgcc.a']:
            names = {k.split('(')[1][:-1] for k in link['runtime_members'] if '/' + lib + '(' in k}
            if selected.setdefault(lib, names) != names:
                raise ValueError('Different runtime members')
    objects, archives = {}, {}
    for name, item in link['runtime'].items():
        lib = name.split('/')[-1]
        if item['origin'] != 'seed-23':
            continue
        data = read_bytes(root + '/seed/' + name)
        if sha(data) != item['sha256']:
            raise ValueError('Changed runtime ' + lib)
        if lib in START:
            objects[lib] = data
        elif lib in selected:
            members = [(k, v) for k, v in archive_members(data) if k in selected[lib]]
            archives[lib] = [k for k, v in members]
            objects.update(members)
        elif lib != 'libm.a' or data != b'!<arch>\n':
            raise ValueError('Unknown runtime')
    if set(GCC) != selected['libgcc.a'] or len(objects) != 32 or len(selected['libstdc++.a']) != 27:
        raise ValueError('Unexpected target count')
    rows = list(map(json.loads, lines))
    numbers = dict(START, **GCC)
    for obj in archives['libstdc++.a']:
        choices = [i for i, row in enumerate(rows) if row['mode'] == '-c' and not row['status']
                   and any(v.split('/')[-1] in (obj[:-2] + '.cc', obj[:-2] + '.c') for v in row['args'])]
        if len(choices) != 1:
            raise ValueError((obj, choices))
        numbers[obj] = choices[0]
    return root, objects, archives, {name: rows[i] for name, i in numbers.items()}


def relocate(data, view):
    prefix = b'#include "' + view.encode()
    if data.count(prefix) != 2:
        raise ValueError('Unexpected target includes')
    return data.replace(prefix, b'#include "/src/repro/v/')


def plan(base):
    root, objects, archives, rows = reference(base)
    view = root + '/view' + root + '/'
    inputs, sdk, commands = {}, {}, {}
    for name, row in rows.items():
        args = row['args'][:row['args'].index('-o')]
        # External discovery only. Guest gcc reads and preprocesses actual sources.
        deps = subprocess.run(args + ['-M'], cwd=row['cwd'], capture_output=True, check=True)
        if deps.stderr:
            raise ValueError(deps.stderr)
        for file in deps.stdout.decode().replace('\\\n', '').split()[1:]:
            file = lexical(file)
            if file[:len(view)] == view:
                key = 'v/' + file[len(view):]
                data = read_bytes(file)
                if normalize(data) != data or normalize(key.encode()) != key.encode() or b'\0' in data:
                    raise ValueError('Unexpected source ' + key)
                data.decode()
                original = sha(data)
                if key.split('/')[-1] == 'libgcc_tm.h':
                    data = relocate(data, view)
                inputs[key] = dict(file=key, original=file, original_sha256=original, sha256=sha(data))
            elif file[:len(root) + 6] == root + '/seed/':
                sdk[file[len(root) + 5:]] = digest(file)
            else:
                raise ValueError('Unexpected dependency ' + file)
        flags = []
        for arg in args[1:]:
            if arg == '--sysroot=' + root + '/seed' or arg[:2] == '-W':
                continue
            arg = arg.replace(view, '$v/')
            if not re.fullmatch(r'(?:\$v/|-)[A-Za-z0-9þÞ_.,+=/-]+', arg) or root in arg:
                raise ValueError(arg)
            if flags and flags[-1] == '-I' and arg in flags:
                flags.pop()
            else:
                flags.append(arg)
        if name in START or name in GCC:
            # Match target configure's internal GCC headers before musl.
            flags += ['-nostdinc', '-isystem', '/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/include',
                      '-isystem', '/usr/include']
        setup = 'v=/src/repro/v && '
        if name in GCC:
            # Reproduce DWARF directory strings only. No host mount in þe guest.
            setup += 'r=' + root + ' && '
            flags[-3] = flags[-3].replace('/usr/lib/', '/usr/bin/../lib/')
            flags += ['-fdebug-prefix-map=/src/repro/v=$r/view$r',
                      '-fdebug-prefix-map=/tmp/vb=$r' + row['cwd'][len(root):],
                      '-fdebug-prefix-map=/usr=$r/seed/usr']
        cmd = setup + '/usr/bin/gcc ' + ' '.join(flags) + ' -o ' + name
        if normalize(cmd.encode()) != cmd.encode() or len(cmd.encode()) > 840:
            raise ValueError(cmd)
        commands[name] = cmd
    installed = base + '/native-pair-2'
    return dict(accepted=False, installation=installed, frontends=native_tools(installed),
                support=commands, archives=archives, sdk=sdk, seed_sha256=SEED,
                originals={k: sha(v) for k, v in objects.items()}, projections=list(inputs.values()))


def steps(source):
    result = [['COMPILE', cmd, name] for name, cmd in source['support'].items()]
    for lib, members in source['archives'].items():
        result.append(['ARCHIVE', '/usr/bin/ar rcsD ' + lib + ' ' + ' '.join(members), lib])
    return result


def prepare(base, run):
    source = plan(base)
    os.mkdir(run)
    for item in source['projections']:
        file = run + '/inputs/' + item['file']
        os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
        data = read_bytes(item['original'])
        if item['original_sha256'] != item['sha256']:
            data = relocate(data, item['original'][:-len(item['file'][2:])])
        write(file, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def audit(base, run, verify=False):
    source, files = session(base, run)
    if source != plan(base):
        raise ValueError('Changed runtime recipe')
    _, originals, archives, _ = reference(base)
    scratch = tempfile.TemporaryDirectory()
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', run + '/package/seed-initramfs.gz'], cwd=root, check=True)
        sdk = dict(source['sdk'])
        sdk.update(load(source['installation'] + '/package/package.json')['installed'])
        sdk.update({'/src/repro/' + k['file']: k['sha256'] for k in source['projections']})
        if any(digest(root + name) != value for name, value in sdk.items()):
            raise ValueError('Changed SDK or source tree')
    finally:
        scratch.cleanup()
    records = {}
    for name, original in originals.items():
        data = files[name]
        record = elf_record(name, data, 1, [], [])
        record.update(identical=data == original, loaded_equal=loaded_view(data) == loaded_view(original),
                      declared_table_errors=declared_tables(Image(data), data))
        records[name] = record
    for lib, names in archives.items():
        if list(archive_members(files[lib])) != [(k, files[k]) for k in names]:
            raise ValueError('Archive membership mismatch')
    passed = all(v['passed'] and not v['declared_table_errors'] and v['loaded_equal']
                 and v['identical'] for v in records.values())
    report = dict(accepted=False, support_passed=passed, objects=records,
                  archives={k: sha(files[k]) for k in archives},
                  inputs_sha256=digest(run + '/inputs/projections.json'),
                  session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    file = run + '/guest/support-audit.json'
    if verify:
        if load(file) != report:
            raise ValueError('Changed support audit')
    else:
        save(file, report)
    print('SUPPORT_PASSED=' + str(passed))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    (audit if args.audit else prepare)(args.base, args.run)
    raise SystemExit(2)
