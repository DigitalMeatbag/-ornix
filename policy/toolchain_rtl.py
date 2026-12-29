"""Private machine generator prerequisites. No installation or promotion."""
import argparse
import os
import tarfile
import tempfile

from glyph import normalize
from toolchain_case import port
from toolchain_generator import predicate_names
from toolchain_gtype_trace import SEED
from toolchain_md import LOG, MODE_INDEX, build_headers, dependencies, references
from toolchain_repro import source_command
from toolchain_smallgen import ARCHIVE, TOP, remap_options
from toolchain_sources import SOURCES, fetch

from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned
from toolchain_extract import put
import toolchain_preprocess as tp

MINIMUM = 'c11a0c088af6bf0037648b5f736a59cc399e5cdcae9b399bc3b4c03618c34fac'
MODES = 'smallgen-139-31'
MIN_FILE = 'min-insn-modes.c'
LOADER = b'''#include <sys/stat.h>
int main(void) { return chmod("/src/repro/genmodes", 0700) != 0; }
'''


def mode_inputs(base, root):
    pins = manifest(base, 'continuation-21.json', MODE_INDEX)['sha256']
    key = MODES + '/guest/smallgen-audit.json'
    stored = manifest(base, key, pins[key])
    run = base + '/' + MODES
    source, outputs = session(base, run)
    if (not stored['execution_passed'] or outputs['compile.log'] or outputs['run.log'] or
            stored['session_sha256'] != digest(run + '/guest/acceptance.json') or
            stored['inputs_sha256'] != digest(run + '/inputs/projections.json')):
        raise ValueError('Changed native genmodes session')
    files = {v['file']: pinned(run + '/inputs/' + v['file'], v['sha256']) for v in source['projections']}
    tp.check_image(run, source, files)
    for n in ('genmodes.o', 'errors.o', 'genmodes'):
        if sha(outputs[n]) != pins[MODES + '/guest/artifacts/' + n]:
            raise ValueError('Changed native generator input')
        kind = 2 if n == 'genmodes' else 1
        if not elf_record(n, outputs[n], kind, ['main'] if kind == 2 else [], [])['passed']:
            raise ValueError('Unverified native generator ELF ' + n)
    log = pinned(base + '/seed-23/build.log', LOG).decode()
    if log.count('toolchain_run_gen.py build/genmodes -m > tmp-min-modes.c') != 1:
        raise ValueError('Unverified minimum mode recipe')
    tp.checked(MIN_FILE, pinned(root + '/build/gcc/' + MIN_FILE, MINIMUM))
    return {'genmodes': outputs['genmodes'], 'loader.c': tp.checked('loader.c', LOADER)}


MIN_AUDIT = 'c8353b0bd91701f431a599a87c7272f245e05c040ecebf281953da3aaf45eb36'
PROGRAMS = ('genpreds', 'genconditions')
SUPPORT = ('rtl', 'read-rtl', 'ggc-none', 'vec', 'min-insn-modes', 'gensupport',
           'print-rtl', 'hash-table', 'sort', 'read-md', 'errors')
HEADERS = {'autohost-164-51': ('auto-host.h',), 'version-160-47': ('bversion.h',),
           'wrapper-162-49': ('config.h', 'tm.h', 'tm_p.h'), 'awkprobe-147-39': ('options.h',),
           'machine-214-76': ('insn-constants.h',), 'recipe-145-37': ('all-tree.def',),
           'gtype-153-44': ('out/gtype-desc.h',)}


def filename(n):
    return n + ('.cc' if n == 'sort' else '.c')


def extra_units(programs):
    return ('inchash',) if 'genrecog' in programs else ()


def commands(log, root, flags, programs=PROGRAMS):
    lines = log.splitlines()
    # Some recorded make continuations contain interleaved diagnostics.
    gaps = {'print-rtl': 2, 'genconditions': 1, 'genattr-common': 1, 'genconfig': 1, 'genrecog': 1}
    result = {}
    for n in programs + SUPPORT + extra_units(programs):
        src = filename(n)
        if src != MIN_FILE:
            src = root + '/input/' + TOP + 'gcc/' + src
        obj = 'build/' + n + '.o'
        end, = [i for i, line in enumerate(lines) if line.strip() == '-o ' + obj + ' ' + src]
        begin = end - gaps.get(n, 0) - 1
        recipe = source_command(lines[begin] + '\n' + lines[end], src, obj, 'toolchain_view_cxx.py')
        if remap_options(recipe, root) != flags:
            raise ValueError('Changed RTL compiler flags')
        result[n] = [begin + 1, end + 1]
    for n in programs:
        objects = ' '.join('build/' + k + '.o' for k in (n,) + SUPPORT + extra_units((n,)))
        if log.count(objects + ' ../build-x86_64-pc-linux-musl/libiberty/libiberty.a') != 1:
            raise ValueError('Unexpected RTL link')
    return result


def source_members(base, root, programs=PROGRAMS):
    seed = manifest(base, 'seed-23/attempt.json', SEED)
    cases = {v['name']: v for v in seed['source_edits'] if v['purpose'] == 'generator case conversion'}
    helper, = [v for v in seed['recipes'] if v['name'] == 'guest/toolchain-case.h']
    header = root + '/recipe/' + helper['name']
    body = pinned(header, helper['sha256'])
    needed = {filename(n) for n in programs + SUPPORT + extra_units(programs)} - {MIN_FILE}
    prefix = TOP + 'gcc/'
    item, = [v for v in SOURCES if v[0] == ARCHIVE]
    archive = fetch('/work/toolchain', item, offline=True)
    raw = {}
    bundle = tarfile.open('/work/toolchain/' + ARCHIVE, 'r|xz')
    try:
        for info in bundle:
            if not info.isfile() or info.name[:len(prefix)] != prefix:
                continue
            name = info.name[len(prefix):]
            if name in needed or name in cases:
                if name in raw:
                    raise ValueError('Duplicate machine source')
                raw[name] = bundle.extractfile(info).read()
    finally:
        bundle.close()
    if set(raw) != needed | set(cases):
        raise ValueError('Incomplete RTL sources')
    hashes = {n: sha(v) for n, v in raw.items()}
    scratch = tempfile.TemporaryDirectory()
    try:
        for n in cases:
            put(scratch.name + '/' + n, raw[n])
        edits = port(scratch.name, header)
        if {r['name'] for r in edits} != set(cases):
            raise ValueError('Missing generator edits')
        for row in edits:
            n = row['name']
            if any(cases[n][k] != v for k, v in row.items()):
                raise ValueError('Changed case edit')
            raw[n] = pinned(scratch.name + '/' + n, row['sha256'])
    finally:
        scratch.cleanup()
    pred, = [v for v in seed['source_edits'] if v['name'] == 'gcc/gensupport.c']
    raw['gensupport.c'] = predicate_names(raw['gensupport.c'])
    if hashes['gensupport.c'] != pred['original_sha256'] or sha(raw['gensupport.c']) != pred['sha256']:
        raise ValueError('Changed predicate edit')
    files = {'tree/gcc/toolchain-case.h': tp.checked('toolchain-case.h', body)}
    for name in sorted(needed):
        data = pinned(root + '/input/' + prefix + name, sha(raw[name]))
        if name in cases:
            if data.count(header.encode()) != 1:
                raise ValueError('Unexpected case header')
            data = data.replace(header.encode(), b'toolchain-case.h')
        files['tree/gcc/' + name] = tp.checked(name, normalize(data))
    return files, archive, hashes


def build_inputs(base, root, prior, flags):
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\r\n', '\n')
    recipes = commands(log, root, flags)
    files, archive, hashes = source_members(base, root)
    files.update(build_headers(base, prior))
    staged = {v['file']: v['sha256'] for v in prior['projections']}
    origins = {}
    for run, names in HEADERS.items():
        for name in names:
            target = 'build/gcc/' + name.rsplit('/', 1)[-1]
            key = run + '/guest/artifacts/' + name
            files[target] = tp.checked(target, pinned(base + '/' + key, staged[target]))
            origins[target] = key
    run = base + '/rtl-216-78'
    stored = manifest(run, 'guest/rtl-audit.json', MIN_AUDIT)
    actual, outputs = verify(base, run, 216)
    if actual != stored or not actual['probe_passed']:
        raise ValueError('Missing native minimum mode generation')
    files['build/gcc/' + MIN_FILE] = outputs[MIN_FILE]
    return files, dict(recipes=recipes, flags=flags, archive=archive, members=hashes,
                       native_headers=origins, minimum_audit=MIN_AUDIT)


def unit_source(n):
    return 'build/gcc/' + MIN_FILE if n == 'min-insn-modes' else 'tree/gcc/' + filename(n)


def build_steps(flags):
    rows = [['RTLLOG', ': > compile.log', 'compile.log']]
    for n in PROGRAMS + SUPPORT:
        src = MIN_FILE if n == 'min-insn-modes' else '../../' + unit_source(n)
        cmd = ('cd /src/repro/build/gcc && /usr/bin/g++ ' + ' '.join(flags) +
               ' -fno-tree-switch-conversion -MD -MF /tmp/vb/' + n + '.d -c ' + src +
               ' -o /tmp/vb/' + n + '.o 2>> /tmp/vb/compile.log')
        rows.append(['RTLUNIT', cmd, n + '.o ' + n + '.d compile.log'])
    for n in PROGRAMS:
        objects = ' '.join(k + '.o' for k in (n,) + SUPPORT)
        cmd = ('/usr/bin/g++ -static -no-pie -fno-PIE ' + objects +
               ' /src/repro/libiberty.a -o ' + n + ' 2>> compile.log')
        rows.append(['RTLLINK', cmd, n + ' compile.log'])
    return rows


def build_audit(outputs, files):
    artifacts = [elf_record(n + '.o', outputs[n + '.o'], 1, [], []) for n in PROGRAMS + SUPPORT]
    artifacts += [elf_record(n, outputs[n], 2, ['main'], []) for n in PROGRAMS]
    deps = {n: dependencies(n, outputs[n + '.d'], files, unit_source(n)) for n in PROGRAMS + SUPPORT}
    if ('tree/gcc/toolchain-case.h' not in deps['genpreds'] or
            any('build/gcc/insn-constants.h' not in deps[k] for k in PROGRAMS)):
        raise ValueError('Incomplete RTL header selection')
    return dict(probe_passed=all(v['passed'] for v in artifacts) and not outputs['compile.log'],
                artifacts=artifacts, dependencies=deps, diagnostics=len(outputs['compile.log']))


BUILD_AUDIT = '36c1c422b7ae2c696e989e69a03e4dcd69bd7dcef5beef326dcae33f1851a9cc'
BUILD = 'rtl-217-79'
MACHINE_INDEX = 'bead797d4206610ca84e6f6af768ec4ed9c2e6c5e8c569cc4d5e06fdbbf4a612'
REFERENCE = {
    'tm-preds.h': 'fa3968d00e3e26bf71c8449158bb23c36ad5dc3b1fdbbe739086a9c2d21b486f',
    'tm-constrs.h': '37ca9fa7a0b02660f5ce4aafb765818848fcd76fab60ce6935027728cda84264',
    'insn-preds.c': '294996067f58c24bf1ced6c90efbd4b6606632fbdb90b4d1451321ca66b9d905',
    'gencondmd.c': '2a9c366997fd0a8a029da28507e859776b54c5748c5c0f24fb9618f06a410a09'}
GENERATE = (('genpreds', '-h ', 'tm-preds.h', 'tmp-preds.h'),
            ('genpreds', '-c ', 'tm-constrs.h', 'tmp-constrs.h'),
            ('genpreds', '', 'insn-preds.c', 'tmp-preds.c'),
            ('genconditions', '', 'gencondmd.c', 'tmp-condmd.c'))


def machine_files(base):
    pins = manifest(base, 'continuation-50.json', MACHINE_INDEX)['sha256']
    run = 'machine-214-76'
    prior = manifest(base, run + '/inputs/projections.json', pins[run + '/inputs/projections.json'])
    files = {}
    for item in prior['projections']:
        name = item['file']
        if name[:3] != 'md/':
            continue
        key = run + '/inputs/' + name
        files[name] = tp.checked(name, pinned(base + '/' + key, pins[key]), item['sha256'])
    if len(files) != 22:
        raise ValueError('Incomplete machine input inventory')
    return files


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', BUILD_AUDIT)
    fresh, outputs = verify(base, base + '/' + BUILD, 217)
    if stored != fresh or not fresh['probe_passed']:
        raise ValueError('Unverified private RTL generators')
    files = machine_files(base)
    for n in PROGRAMS:
        files[n] = outputs[n]
    files['layout.c'] = tp.checked('layout.c', read_bytes('/repo/guest/rtl-layout.c'))
    files['layout.h'] = tp.checked('layout.h', ('static const char recorded_root[] = "' + root + '";\n').encode())
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\\\n', ' ')
    for tool, flags, name, temporary in GENERATE:
        command = 'toolchain_run_gen.py build/' + tool + ' ' + flags + args + ' > ' + temporary
        if log.count(command) != 1:
            raise ValueError('Changed recorded generator command ' + name)
        file = ('build/' if name == 'gencondmd.c' else '') + name
        tp.checked(name, pinned(root + '/build/gcc/' + file, REFERENCE[name]))
    return files, dict(arguments=args, build_audit=BUILD_AUDIT, references=REFERENCE)


def execute_steps(args):
    rows = [['RTLLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
            ['RTLLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
             ' && ./layout 2>> layout.log', 'layout layout.log']]
    for tool, flags, name, temporary in GENERATE:
        cmd = 'build/' + tool + ' ' + flags + args + ' > ' + name + ' 2>> run.log'
        rows.append(['RTLGENERATE', cmd, name + ' run.log'])
    return rows


def execution_audit(outputs, expected=None, expected_run=b''):
    if expected is None:
        expected = REFERENCE
    helper = elf_record('layout', outputs['layout'], 2, ['main'], [])
    logs = {k: len(outputs[k]) for k in ('layout.log', 'run.log')}
    hashes = {k: sha(tp.checked(k, outputs[k])) for k in expected}
    return dict(probe_passed=helper['passed'] and not logs['layout.log'] and
                outputs['run.log'] == expected_run and hashes == expected,
                helper=helper, diagnostics=logs, actual=hashes, expected=expected)


def generation(number):
    # Each pair builds private tools on an odd run and executes on þe next.
    import toolchain_md_headers
    import toolchain_joins
    import toolchain_emit
    import toolchain_attrtab
    import toolchain_md_output
    import toolchain_automata
    import toolchain_recog
    groups = {221: toolchain_md_headers, 223: toolchain_joins,
              225: toolchain_emit, 227: toolchain_attrtab, 229: toolchain_md_output,
              231: toolchain_automata,
              233: toolchain_recog}
    first = number if number % 2 else number - 1
    if first not in groups:
        raise ValueError('Reserved machine generator pair')
    return groups[first]


def plan(base, number):
    if number not in range(216, 235) and number not in (244, 245, 246):
        raise ValueError('Reserved RTL run')
    root, prior, flags, args, _ = references(base)
    if number == 216:
        files = mode_inputs(base, root)
        info = dict(mode_index=MODE_INDEX, expected=MINIMUM)
    elif number == 217:
        files, info = build_inputs(base, root, prior, flags)
    elif number == 218:
        files, info = execution_inputs(base, root, args)
    elif number == 244:
        import toolchain_match
        files, info = toolchain_match.macro_inputs(base, root)
    elif number == 245:
        import toolchain_match_build
        files, info = toolchain_match_build.build_inputs(base, root, flags)
    elif number == 246:
        import toolchain_match
        files, info = toolchain_match.execution_inputs(base, root)
    elif number >= 221:
        batch = generation(number)
        files, info = (batch.build_inputs(base, root, flags) if number % 2 else
                       batch.execution_inputs(base, root, args))
    else:
        import toolchain_conditions
        files, info = (toolchain_conditions.build_inputs(base) if number == 219 else
                       toolchain_conditions.execution_inputs(base))
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  rtl=dict(info, number=number, log=LOG),
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    return source, files


def steps(source):
    number = source['rtl']['number']
    if number == 244:
        import toolchain_match
        return toolchain_match.macro_steps()
    if number == 245:
        import toolchain_match_build
        return toolchain_match_build.build_steps(source['rtl']['flags'])
    if number == 246:
        import toolchain_match
        return toolchain_match.execute_steps(source['rtl']['root'])
    if number >= 221:
        import toolchain_md_headers as headers
        batch = generation(number)
        if number % 2:
            return headers.build_steps(source['rtl']['flags'], batch.PROGRAMS)
        return batch.execute_steps(source['rtl']['arguments'])
    if source['rtl']['number'] == 220:
        import toolchain_conditions
        return toolchain_conditions.execute_steps()
    if source['rtl']['number'] == 219:
        import toolchain_conditions
        return toolchain_conditions.build_steps(source['rtl']['flags'])
    if source['rtl']['number'] == 218:
        return execute_steps(source['rtl']['arguments'])
    if source['rtl']['number'] == 217:
        return build_steps(source['rtl']['flags'])
    return [
        ['RTLLOG', ': > loader.log && : > run.log', 'loader.log run.log'],
        ['RTLLOAD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/loader.c -o loader 2> loader.log'
         ' && ./loader 2>> loader.log', 'loader loader.log'],
        ['RTLMODES', '/src/repro/genmodes -m > min-insn-modes.c 2> run.log', 'min-insn-modes.c run.log']]


def mode_audit(outputs):
    record = elf_record('loader', outputs['loader'], 2, ['main'], [])
    logs = {k: len(outputs[k]) for k in ('loader.log', 'run.log')}
    actual = sha(tp.checked(MIN_FILE, outputs[MIN_FILE]))
    return dict(probe_passed=record['passed'] and not any(logs.values()) and actual == MINIMUM,
                helper=record, diagnostics=logs, actual=actual, expected=MINIMUM)


def verify(base, run, number):
    source, outputs = session(base, run)
    expected, files = plan(base, number)
    if source != expected:
        raise ValueError('Changed RTL recipe')
    tp.check_image(run, source, files)
    if number == 216:
        result = mode_audit(outputs)
    elif number == 217:
        result = build_audit(outputs, files)
    elif number == 218:
        result = execution_audit(outputs)
    elif number == 244:
        import toolchain_match
        result = toolchain_match.macro_audit(outputs)
    elif number == 245:
        import toolchain_match_build
        result = toolchain_match_build.build_audit(outputs, files)
    elif number == 246:
        import toolchain_match
        result = execution_audit(outputs, toolchain_match.REFERENCE, toolchain_match.statistics(base))
    elif number >= 221:
        import toolchain_md_headers as headers
        batch = generation(number)
        if number % 2:
            result = headers.build_audit(outputs, files, batch.PROGRAMS)
        elif number == 222:
            result = execution_audit(outputs, headers.REFERENCE)
        elif number == 224:
            result = batch.execution_audit(outputs)
        else:
            result = batch.execution_audit(base, outputs)
    else:
        import toolchain_conditions
        result = (toolchain_conditions.build_audit(outputs, files) if number == 219 else
                  toolchain_conditions.execution_audit(outputs))
    return dict(result, accepted=False, tools_installed=False,
                session_sha256=digest(run + '/guest/acceptance.json')), outputs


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
        result, outputs = verify(args.base, args.run, args.number)
        dest = args.run + '/guest/rtl-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained RTL report')
        save(dest, result)
        print('RTL_PASSED', result['probe_passed'])
    else:
        source, files = plan(args.base, args.number)
        if args.dry_run:
            print(source['rtl'], steps(source))
        else:
            os.mkdir(args.run)
            for name, data in files.items():
                put(args.run + '/inputs/' + name, data)
            save(args.run + '/inputs/projections.json', source)
            package(args.base, args.run, source)
    raise SystemExit(2)
