"""Isolated native gengtype compilation. No supported installation."""
import argparse
import re
import os
import tempfile
from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned
from toolchain_extract import put
from toolchain_generator import generator_main, state_reader
from toolchain_gtype_trace import trace, SEED
import toolchain_preprocess as tp

INDEX = '6796c54e140673cc18e706cbbeaee404d6526fb1d5de7f7be1233a6a0932281b'
HEADERS = '0e7a6b5c207fd3fb87f0135397e2eed593c98b7c0a12d50176111acf248e5ef5'
LEXER = '063975560d80dc37124e81cf58b899e7ea8acd448bc9be124745f333d145f4bf'
GRAMMAR = '724c3ec05df8f7a5ab618173b2a74aae0abdec92bc10f270342ee8a3adadd4fa'
SOURCES = {'gengtype-parse': '6607415eb657fbdaa418a3d72924a6f2fe65be1d26d7f0739401d7b11aef7894',
           'version': 'a922618a6be107f5080b07677c073de7584f66ad58e579372155176d6dbea16d'}
UNITS = ('gengtype-parse', 'version', 'errors', 'gengtype-state', 'gengtype', 'lexer')


def reference(base):
    pins = manifest(base, 'continuation-27.json', INDEX)['sha256']
    report = manifest(base, 'gtype-trace-27.json', pins['gtype-trace-27.json'])
    tmp = tempfile.TemporaryDirectory()
    try:
        trace(base, tmp.name + '/trace.json')
        if report != load(tmp.name + '/trace.json'):
            raise ValueError('Changed generator lineage')
    finally:
        tmp.cleanup()
    seed = manifest(base, 'seed-23/attempt.json', SEED)
    return seed['attempt_directory'], report


def build_inputs(base, root, report, scanner=None):
    prior = base + '/smallgen-139-31/inputs/'
    meta = manifest(base, 'smallgen-139-31/inputs/projections.json', HEADERS)
    files = {}
    for row in meta['projections']:
        name = row['file']
        if (name in ('libiberty.a', 'tree/gcc/errors.c', 'build/gcc/bconfig.h', 'build/gcc/auto-host.h')
                or (name[:5] == 'tree/' and name.rsplit('.', 1)[-1] in ('h', 'def'))):
            files[name] = pinned(prior + name, row['sha256'])
    lib = base + '/native-cc1-link-1/guest/'
    if files['libiberty.a'] != read_bytes(lib + 'artifacts/libiberty.a') or not load(lib + 'link-audit.json')['link_passed']:
        raise ValueError('Changed native library')
    src = root + '/input/gcc-9.5.0/gcc/'
    gen = root + '/generator/'
    for name, pin in SOURCES.items():
        files['tree/gcc/' + name + '.c'] = normalize(pinned(src + name + '.c', pin))
    seed = load(base + '/seed-23/generator/report.json')
    for edit in seed['source_edits']:
        name = edit['name']
        raw = pinned(src + name, edit['original_sha256'])
        operation = {'gengtype-state.c': state_reader, 'gengtype.c': generator_main}[name]
        if operation(raw) != pinned(gen + name, edit['sha256']):
            raise ValueError('Changed state or generator edits')
        files['tree/gcc/' + name] = normalize(operation(raw))
    pinned(gen + 'lexer.l', GRAMMAR)
    oracle = normalize(pinned(gen + 'lexer.c', LEXER))
    files['tree/gcc/lexer.c'] = oracle if scanner is None else scanner
    if files['tree/gcc/lexer.c'] != oracle:
        raise ValueError('Changed projected scanner')
    files['version.rsp'] = tp.response_bytes([k + '=' + v for k, v in tp.VERSION_STRINGS.items()])
    for name, data in files.items():
        if name != 'libiberty.a':
            tp.checked(name, data)
    return files, dict(mode='build', root=root, flags=meta['smallgen']['recipes']['errors']['native'],
                       inherited_headers=HEADERS, lexer=LEXER, grammar=GRAMMAR,
                       edits=seed['source_edits'], external_commands=report['commands'])


BUILD = 'ddbf96779fd8748026ef52baffe7f3511c0eef3a32fb87718d3aacfe16da904a'
TOOL = '9d7904fc6590d8ac4d59729d248fb02473264adfb859b337a34b5c53fa2ba219'


def layout(root, names):
    if not re.fullmatch(r'/work/toolchain/seed-[a-z0-9_]+', root) or normalize(root.encode()) != root.encode():
        raise ValueError('Unexpected recorded source directory')
    if not names or len(set(names)) != len(names):
        raise ValueError('Unexpected output inventory')
    lines = ['static const char recorded_root[] = "' + root + '";', 'static const char *const names[] = {']
    for n in names:
        if not re.fullmatch(r'[\w-]+\.[ch]', n) or normalize(n.encode()) != n.encode():
            raise ValueError('Invalid output name')
        lines.append('    "' + n + '",')
    return ('\n'.join(lines) + '\n};\n').encode()


GENERATORS = {
    409: (407, 'aa5a3f15ad2760f62230b3f3aa9204af3cfe2311571b5d19ad4620f19f2ec41d'),
    410: (408, 'c6796af5c0bbefe0d38282c8e9f6ad2ba4d1799d8cd0b93df4c18fe29c560760')}


def execution_inputs(base, root, report, number=None):
    build, pin = GENERATORS.get(number, (152, BUILD))
    run = base + ('/gtype-152-43' if build == 152 else f'/gtype-{build}-187')
    evidence = manifest(run, 'guest/gtype-audit.json', pin)
    actual, outputs = session(base, run)
    expected, build_files = plan(base, build)
    if (not evidence['probe_passed'] or actual != expected or outputs['compile.log'] or
            evidence['session_sha256'] != digest(run + '/guest/acceptance.json')):
        raise ValueError('Build session changed')
    tp.check_image(run, actual, build_files)
    binary = pinned(run + '/guest/artifacts/gengtype', TOOL)
    if outputs['gengtype'] != binary or not elf_record('gengtype', binary, 2, ['main'], [])['passed']:
        raise ValueError('Unverified generator')
    names = sorted(report['outputs'])
    files = {'layout.h': layout(root, names), 'layout.c': read_bytes('/repo/guest/gtype-layout.c')}
    header = pinned(base + '/' + report['native_header'], digest(root + '/generator/view/generated/options.h'))
    native_name = 'generator/view/generated/options.h'
    for row in report['inputs']:
        name = 'generator/view/' + row['canonical_name']
        data = header if name == native_name else pinned(root + '/' + name, row['view_sha256'])
        if files.setdefault(name, data) != data or sha(data) != row['view_sha256']:
            raise ValueError('Conflicting generator data')
    if native_name not in files or len(files) != report['unique_inputs'] + 2:
        raise ValueError('Incomplete view')
    files['inputs.list'] = ('\n'.join(report['order']) + '\n').encode()
    for name, data in files.items():
        tp.checked(name, data)
    files['gengtype'] = binary
    return files, dict(mode='execute', root=root, build_audit=pin, tool=TOOL, outputs=names,
                       native_header=report['native_header'], inherited='generated/auto-host.h',
                       state=report['state_sha256'])


def execute_steps(info):
    tool = '/src/repro/gengtype'
    prefix = 'cd out && ' + tool
    return [
        ['LAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log && ./layout setup',
         'layout layout.log'],
        ['WRITE', prefix + ' -S ' + info['root'] + '/generator/view/gcc -I /src/repro/inputs.list -w /tmp/vb/state'
         ' > ../writer.log 2>&1', 'state writer.log'],
        ['EMPTY', './layout empty > empty.log', 'empty.log'],
        ['READ', prefix + ' -r /tmp/vb/state > ../reader.log 2>&1', 'reader.log'],
        ['INVENTORY', './layout complete > inventory.log', 'inventory.log ' +
         ' '.join('out/' + n for n in info['outputs'])]]


def comparison(actual, expected):
    first = None
    if actual != expected:
        first = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                     min(len(actual), len(expected)))
    return dict(identical=actual == expected, actual=sha(actual), expected=sha(expected),
                size=len(actual), first_difference=first)


def execution_audit(base, run, source, outputs):
    info = source['gtype']
    folder = base + '/seed-23/generator/'
    state = comparison(tp.checked('state', outputs['state']), pinned(folder + 'state', info['state']))
    report = load(base + '/gtype-trace-27.json')
    rows = {}
    for n in info['outputs']:
        expected = pinned(folder + 'canonical/' + n, report['outputs'][n]['sha256'])
        rows[n] = comparison(tp.checked(n, outputs['out/' + n]), expected)
    logs = {n: len(outputs[n]) for n in ('writer.log', 'reader.log', 'layout.log')}
    inventory = outputs['empty.log'] == b'0\n' and outputs['inventory.log'] == ('%d\n' % len(rows)).encode()
    helper = elf_record('layout', outputs['layout'], 2, ['main'], [])
    matched = sum(r['identical'] for r in rows.values())
    passed = inventory and helper['passed'] and not any(logs.values()) and state['identical'] and matched == len(rows)
    return dict(accepted=False, tools_installed=False, mode='execute', probe_passed=passed,
                state=state, matched=matched, comparisons=rows, inventory=inventory, helper=helper,
                diagnostics=logs, build_audit=info['build_audit'], tool=TOOL, session_sha256=digest(run + '/guest/acceptance.json'))


SCANNERS = {
    407: ('lexer-405-185', '0e7e48cac33db80a4f98a84b6fb0e9a726bfb7f3474d86c7a87a64ba2ce14849'),
    408: ('lexer-406-185', '608f4be342bbcbad6b8344d72eb99bab9629d14e931f37de2d03cb4b3ef26949')}


def scanner_build(base, root, report, number):
    run, pin = SCANNERS[number]
    folder = base+'/'+run
    audit = manifest(folder, 'guest/scanner-audit.json', pin)
    guest = manifest(folder, 'guest/acceptance.json', audit['session'])
    local = pinned(folder+'/guest/artifacts/lexer.c', audit['lexer'])
    if (guest['guest_exit'] or guest['artifacts']['lexer.c'] != sha(local) or
            digest(folder+'/guest/serial.log') != guest['transcript_sha256']):
        raise ValueError('Changed native lexer session')
    lines = (b'#include "bconfig.h"\n'+local).splitlines(True)
    for i in audit['lines']:
        line = lines[i-1]
        if line[:6] != b'#line ' or line.count(b'"lexer.') != 1:
            raise ValueError('Unexpected location')
        lines[i-1] = line.replace(b'"lexer.', b'"'+root.encode()+b'/generator/lexer.')
    files, info = build_inputs(base, root, report, b''.join(lines))
    prior = base+'/gtype-152-43'
    stored = manifest(prior, 'guest/gtype-audit.json', BUILD)
    old, outputs = session(base, prior)
    expected, inputs = plan(base, 152)
    if (old != expected or inputs != files or not stored['probe_passed'] or
            digest(prior+'/guest/acceptance.json') != stored['session_sha256']):
        raise ValueError('Changed generator baseline')
    for n in UNITS[:-1]:
        key = n+'.o'
        row, = [v for v in stored['artifacts'] if v['name'] == key]
        if not row['passed'] or sha(outputs[key]) != row['sha256']:
            raise ValueError(key)
        files[key] = outputs[key]
    info.update(scanner=pin, reused=BUILD)
    return files, info


def plan(base, number, execute=False):
    if number < 150:
        raise ValueError('Reserved run')
    root, report = reference(base)
    if execute and number < 153:
        raise ValueError('Execution requires a fresh guest')
    if number in GENERATORS and execute:
        files, info = execution_inputs(base, root, report, number)
    elif number in SCANNERS and not execute:
        files, info = scanner_build(base, root, report, number)
    elif number in GENERATORS or number in SCANNERS:
        raise ValueError('Wrong generator mode')
    else:
        files, info = (execution_inputs if execute else build_inputs)(base, root, report)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  gtype=dict(info, number=number, index=INDEX),
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    if 'scanner' in info or number in GENERATORS:
        from toolchain_pack import enable
        files['measure.c'] = tp.MEASURE
        source['projections'].append(dict(file='measure.c', sha256=sha(tp.MEASURE)))
        enable(base, source, files)
    return source, files


def steps(source):
    info = source['gtype']
    if info['mode'] == 'execute':
        if info.get('number') in GENERATORS:
            return [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']] + execute_steps(info)
        return execute_steps(info)
    result = []
    if 'scanner' in info:
        result.append(['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', ''])
    for unit in UNITS:
        if 'scanner' in info and unit != 'lexer':
            result.append(['REUSE', 'cp /src/repro/'+unit+'.o '+unit+'.o', unit+'.o'])
            continue
        flags = ' '.join(info['flags'])
        if unit == 'gengtype':
            # Keep __FILE__ in serialized locations equal to þe recorded build.
            flags += ' -fmacro-prefix-map=../../tree/gcc=' + info['root'] + '/generator'
        if unit == 'version':
            flags += ' @/src/repro/version.rsp'
        cmd = ('cd /src/repro/build/gcc && /usr/bin/g++ ' + flags + ' -fno-tree-switch-conversion'
               ' -MD -MF /tmp/vb/' + unit + '.d -c ../../tree/gcc/' + unit + '.c -o /tmp/vb/' + unit +
               '.o 2>> /tmp/vb/compile.log')
        result.append(['GTYPEUNIT', cmd, unit + '.o ' + unit + '.d compile.log'])
    cmd = ('/usr/bin/g++ -static -no-pie -fno-PIE ' + ' '.join(n + '.o' for n in UNITS) +
           ' /src/repro/libiberty.a -o gengtype 2>> compile.log')
    result.append(['GTYPELINK', cmd, 'gengtype compile.log'])
    return result


def audit(base, run, number, execute=False):
    actual, outputs = session(base, run)
    expected, files = plan(base, number, execute)
    if actual != expected:
        raise ValueError('Changed recipe')
    tp.check_image(run, actual, files)
    if execute:
        result = execution_audit(base, run, actual, outputs)
        dest = run + '/guest/gtype-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained report')
        save(dest, result)
        print('STATE', result['state']['identical'], 'MATCHED', result['matched'], 'PASSED', result['probe_passed'])
        return
    artifacts = [elf_record(n + '.o', outputs[n + '.o'], 1, [], []) for n in UNITS]
    artifacts.append(elf_record('gengtype', outputs['gengtype'], 2, ['main'], []))
    deps = {}
    if 'scanner' in actual['gtype']:
        prior = manifest(base+'/gtype-152-43', 'guest/gtype-audit.json', BUILD)
        if artifacts != prior['artifacts'] or sha(outputs['gengtype']) != TOOL:
            raise ValueError('Different native generator')
    for n in UNITS:
        if 'scanner' in actual['gtype'] and n != 'lexer':
            if outputs[n+'.o'] != files[n+'.o']:
                raise ValueError(n)
            continue
        data = tp.checked(n + '.d', outputs[n + '.d'])
        if 'scanner' in actual['gtype'] and sha(data) != prior['dependencies'][n]:
            raise ValueError('Changed lexer dependencies')
        if ('../../tree/gcc/' + n + '.c').encode() not in data:
            raise ValueError('Missing source dependency')
        deps[n] = sha(data)
    passed = all(r['passed'] for r in artifacts) and not outputs['compile.log']
    dest = run + '/guest/gtype-audit.json'
    if os.access(dest, os.F_OK):
        raise ValueError('Retained report')
    save(dest, dict(accepted=False, tools_installed=False, mode='build', probe_passed=passed,
                    artifacts=artifacts, dependencies=deps, diagnostics=len(outputs['compile.log']),
                    session_sha256=digest(run + '/guest/acceptance.json')))
    print('BUILD_PASSED', passed, [(a['name'], a['candidates']) for a in artifacts])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base')
    p.add_argument('run')
    p.add_argument('number', type=int)
    p.add_argument('--execute', action='store_true')
    p.add_argument('--audit', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    if a.audit:
        audit(a.base, a.run, a.number, a.execute)
    else:
        source, files = plan(a.base, a.number, a.execute)
        if a.dry_run:
            print(len(files), steps(source))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
