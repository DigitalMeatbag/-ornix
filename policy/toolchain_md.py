"""Private native GCC machine-description generators. No installed tools."""
import argparse
import os
import re
import tarfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned
from toolchain_extract import put
from toolchain_gtype import HEADERS
from toolchain_gtype_trace import SEED
from toolchain_repro import source_command
from toolchain_smallgen import ARCHIVE, TOP, remap_options
from toolchain_sources import SOURCES, fetch
from toolchain_target import lexical
import toolchain_preprocess as tp

LOG = 'be2dd881831ba59c2557bce2d5d46e96aa433fe33d9e7feac87399cc453d7b43'
MODES = ('insn-modes.h', 'insn-modes-inline.h')
MODE_INDEX = '33d1b7f4d794f7b7b9fa7eb175ca7e238af5a0e35eeceeca242199b1ede34438'
PROGRAMS = ('genmddeps', 'genconstants', 'genenums')
UNITS = PROGRAMS + ('read-md', 'errors')
OUTPUTS = ('mddeps.mk', 'insn-constants.h', 'insn-enums.c')
ROOTS = ('common.md', 'config/i386/i386.md')


def references(base):
    seed = manifest(base, 'seed-23/attempt.json', SEED)
    root = seed['attempt_directory']
    if not re.fullmatch(r'/work/toolchain/seed-[a-z0-9_]+', root) or normalize(root.encode()) != root.encode():
        raise ValueError('Unexpected seed directory')
    args = ' '.join(root + '/md/' + n for n in ROOTS)
    if seed['machine_view'] != 'md_file=' + args:
        raise ValueError('Unexpected machine inputs')
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\r\n', '\n')
    prior = manifest(base, 'smallgen-139-31/inputs/projections.json', HEADERS)
    flags = prior['smallgen']['recipes']['errors']['native']
    pinned(root + '/build/gcc/Makefile', prior['smallgen']['makefile_sha256'])
    for n in UNITS:
        recipe = source_command(log, root + '/input/' + TOP + 'gcc/' + n + '.c',
                                'build/' + n + '.o', 'toolchain_view_cxx.py')
        if remap_options(recipe, root) != flags:
            raise ValueError('Changed compiler flags for ' + n)
    for n in PROGRAMS:
        link = 'build/' + n + '.o build/read-md.o build/errors.o ../build-x86_64-pc-linux-musl/libiberty/libiberty.a'
        if log.count(link) != 1 or log.count('toolchain_run_gen.py build/' + n + ' ' + args) != 1:
            raise ValueError('Missing or ambiguous recorded recipe for ' + n)
    return root, prior, flags, args, seed['machine_inputs_sha256']


def archive_inputs(root, machine_pin):
    rows = manifest(root, 'md-manifest.json', machine_pin)
    md = {v['name']: v for v in rows if v['name'] == ROOTS[0] or v['name'][:12] == 'config/i386/'}
    if len(md) != 22 or not set(ROOTS) <= set(md):
        raise ValueError('Changed machine member inventory')
    item, = [v for v in SOURCES if v[0] == ARCHIVE]
    archive = fetch('/work/toolchain', item, offline=True)
    files = {}
    needed = {n + '.c' for n in UNITS}
    prefix = TOP + 'gcc/'
    bundle = tarfile.open('/work/toolchain/' + ARCHIVE, 'r|xz')
    try:
        for info in bundle:
            if not info.isfile() or info.name[:len(prefix)] != prefix:
                continue
            name = normalize(info.name[len(prefix):].encode()).decode()
            if name not in md and name not in needed:
                continue
            if name in files:
                raise ValueError('Colliding source members')
            raw = bundle.extractfile(info).read()
            if name in md:
                if (sha(raw) != md[name]['original_sha256'] or
                        normalize(raw) != pinned(root + '/md/' + name, md[name]['sha256'])):
                    raise ValueError('Changed machine projection')
            elif pinned(root + '/input/' + info.name, sha(raw)) != raw:
                raise ValueError('Changed generator source')
            files[name] = tp.checked(name, normalize(raw))
    finally:
        bundle.close()
    if set(files) != set(md) | needed:
        raise ValueError('Missing verified source member')
    return archive, files


def build_headers(base, prior):
    files = {}
    for row in prior['projections']:
        name = row['file']
        if (name in ('libiberty.a', 'build/gcc/bconfig.h', 'build/gcc/auto-host.h') or
                (name[:5] == 'tree/' and name.rsplit('.', 1)[-1] in ('h', 'def'))):
            files[name] = pinned(base + '/smallgen-139-31/inputs/' + name, row['sha256'])
    # Native mode comments retain native filenames. Equality remains unclaimed.
    pins = manifest(base, 'continuation-21.json', MODE_INDEX)['sha256']
    folder = 'smallgen-139-31/guest/'
    report = manifest(base, folder + 'smallgen-audit.json', pins[folder + 'smallgen-audit.json'])
    if not report['execution_passed']:
        raise ValueError('Missing native mode execution')
    for name in MODES:
        item, = [v for v in report['staged'].values() if v['product'] == name]
        key = folder + 'artifacts/' + name
        files['build/gcc/' + name] = tp.checked(name, pinned(base + '/' + key, pins[key]), item['native_sha256'])
    lib = base + '/native-cc1-link-1/guest/'
    if not load(lib + 'link-audit.json')['link_passed']:
        raise ValueError('Missing native archive audit')
    pinned(lib + 'artifacts/libiberty.a', sha(files['libiberty.a']))
    return files


def build_inputs(base, prior, members):
    files = build_headers(base, prior)
    for n in UNITS:
        files['tree/gcc/' + n + '.c'] = members[n + '.c']
    return files


BUILD_AUDIT = 'e792f78595f884470a8098c1bd2bf3363d233b21517b9a4df40907afd704e002'
OUTPUT_HASHES = {
    'mddeps.mk': '237d602420cf1a6039dcba2ed4ee291ff885c969f9013f410fa246759cb31824',
    'insn-constants.h': 'e2571b82cf8d0e6784c49ff8c0c158ae8329b6524d8763bf749b0fe7569fd0e0',
    'insn-enums.c': 'f895878b9e1a6bc1e0bd920aa60edad130f2210b0806cc92599675fcfb40fa2b'}


def expected_outputs(root, members):
    result = {n: tp.checked(n, pinned(root + '/build/gcc/' + n, OUTPUT_HASHES[n])) for n in OUTPUTS}
    header = pinned(root + '/host/insn-constants.h', '7ef30cea5c9e221a86a56b25302057953f4ca5a450babe246127dde7ffc6da07')
    if normalize(header) != result['insn-constants.h']:
        raise ValueError('Changed compiler header projection')
    prefix = root + '/md/'
    includes = [v[1:] for v in result['mddeps.mk'].decode().splitlines() if v[:1] == '\t']
    names = {prefix + k for k in members if k[-3:] == '.md' and k not in ROOTS}
    if len(includes) != len(names) or set(v.split()[0] for v in includes) != names:
        raise ValueError('Incomplete machine include list')
    return result


def execution_inputs(base, root, build, files, members):
    run = base + '/machine-213-75'
    record = manifest(run, 'guest/machine-audit.json', BUILD_AUDIT)
    actual, outputs = session(base, run)
    if actual != build or record['session_sha256'] != digest(run + '/guest/acceptance.json'):
        raise ValueError('Changed machine generator build')
    tp.check_image(run, actual, files)
    fresh = audit_build(actual, outputs, files)
    if not fresh['probe_passed'] or any(record[k] != v for k, v in fresh.items()):
        raise ValueError('Unverified private generator')
    expected_outputs(root, members)
    selected = {'md/' + k: v for k, v in members.items() if k[-3:] == '.md'}
    selected.update({n: outputs[n] for n in PROGRAMS})
    selected['layout.h'] = ('static const char recorded_root[] = "' + root + '";\n').encode()
    selected['layout.c'] = tp.checked('layout.c', read_bytes('/repo/guest/md-layout.c'))
    return selected


def execute_steps(args):
    rows = [['MDLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
            ['MDLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
             ' && ./layout 2>> layout.log', 'layout layout.log']]
    for n, output in zip(PROGRAMS, OUTPUTS):
        cmd = '/src/repro/' + n + ' ' + args + ' > ' + output + ' 2>> run.log'
        rows.append(['MDGENERATE', cmd, output + ' run.log'])
    return rows


def audit_execution(outputs):
    helper = elf_record('layout', outputs['layout'], 2, ['main'], [])
    logs = {n: len(outputs[n]) for n in ('run.log', 'layout.log')}
    matches = {k: sha(tp.checked(k, outputs[k])) == v for k, v in OUTPUT_HASHES.items()}
    return dict(probe_passed=helper['passed'] and not any(logs.values()) and all(matches.values()),
                helper=helper, diagnostics=logs, matches=matches, build_audit=BUILD_AUDIT)


def plan(base, number):
    if number not in (213, 214):
        raise ValueError('Reserved machine generator run')
    root, prior, flags, args, machine_pin = references(base)
    archive, members = archive_inputs(root, machine_pin)
    files = build_inputs(base, prior, members)
    installed = base + '/native-pair-2'
    info = dict(number=number, flags=flags, archive=archive, machine_manifest=machine_pin,
                arguments=args, log=LOG, inherited_headers=HEADERS,
                verified_members={k: sha(v) for k, v in sorted(members.items())})
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  machine=info, projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    if number == 214:
        files = execution_inputs(base, root, dict(source, machine=dict(info, number=213)), files, members)
        source['machine']['build_audit'] = BUILD_AUDIT
        source['projections'] = [dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())]
    return source, files


def steps(source):
    if source['machine'].get('number') == 214:
        return execute_steps(source['machine']['arguments'])
    result = [['MDLOG', ': > compile.log', 'compile.log']]
    flags = ' '.join(source['machine']['flags'])
    for n in UNITS:
        cmd = ('cd /src/repro/build/gcc && /usr/bin/g++ ' + flags +
               ' -fno-tree-switch-conversion -MD -MF /tmp/vb/' + n + '.d -c ../../tree/gcc/' + n +
               '.c -o /tmp/vb/' + n + '.o 2>> /tmp/vb/compile.log')
        result.append(['MDUNIT', cmd, n + '.o ' + n + '.d compile.log'])
    for n in PROGRAMS:
        cmd = ('/usr/bin/g++ -static -no-pie -fno-PIE ' + n +
               '.o read-md.o errors.o /src/repro/libiberty.a -o ' + n + ' 2>> compile.log')
        result.append(['MDLINK', cmd, n + ' compile.log'])
    return result


def dependencies(n, data, files, source=None):
    text = tp.checked(n + '.d', data).decode().replace('\\\n', ' ')
    target, sep, body = text.partition(':')
    if not sep or target != '/tmp/vb/' + n + '.o':
        raise ValueError('Changed make target')
    names = set()
    for name in body.split():
        if name[:5] == '/usr/':
            if lexical(name)[:5] != '/usr/':
                raise ValueError('Unexpected system dependency')
            continue
        full = lexical(name if name[:1] == '/' else '/src/repro/build/gcc/' + name)
        if full[:11] != '/src/repro/' or full[11:] not in files:
            raise ValueError('Unexpected generator dependency ' + name)
        names.add(full[11:])
    if (source or 'tree/gcc/' + n + '.c') not in names:
        raise ValueError('Missing generator source')
    return sorted(names)


def audit_build(source, outputs, files):
    artifacts = [elf_record(n + '.o', outputs[n + '.o'], 1, [], []) for n in UNITS]
    artifacts += [elf_record(n, outputs[n], 2, ['main'], []) for n in PROGRAMS]
    deps = {n: dependencies(n, outputs[n + '.d'], files) for n in UNITS}
    for n in PROGRAMS + ('read-md',):
        if not all('build/gcc/' + header in deps[n] for header in MODES):
            raise ValueError('Missing native mode dependency')
    passed = all(v['passed'] for v in artifacts) and not outputs['compile.log']
    return dict(probe_passed=passed, artifacts=artifacts, dependencies=deps,
                diagnostics=len(outputs['compile.log']))


def audit(base, run, number):
    actual, outputs = session(base, run)
    expected, files = plan(base, number)
    if actual != expected:
        raise ValueError('Changed machine generator recipe')
    tp.check_image(run, actual, files)
    result = audit_execution(outputs) if number == 214 else audit_build(actual, outputs, files)
    dest = run + '/guest/machine-audit.json'
    if os.access(dest, os.F_OK):
        raise ValueError('Retained machine report')
    save(dest, dict(result, accepted=False, tools_installed=False,
                    session_sha256=digest(run + '/guest/acceptance.json')))
    print('MACHINE_PASSED', result['probe_passed'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--audit', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.audit:
        audit(args.base, args.run, args.number)
    else:
        source, files = plan(args.base, args.number)
        if args.dry_run:
            print(source['machine'], steps(source))
        else:
            os.mkdir(args.run)
            for name, data in files.items():
                put(args.run + '/inputs/' + name, data)
            save(args.run + '/inputs/projections.json', source)
            package(args.base, args.run, source)
    raise SystemExit(2)
