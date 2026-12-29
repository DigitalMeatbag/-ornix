"""Private condition-dependent machine header generators."""
from toolchain_as import elf_record, read_bytes, sha
from toolchain_consume import manifest, pinned
from toolchain_conditions import INDEX, replay
from toolchain_md import LOG, dependencies
import toolchain_conditions as conditions
import toolchain_preprocess as tp
import toolchain_rtl as rtl

PROGRAMS = ('genattr', 'genattr-common', 'genconfig', 'gentarget-def')
CASE = ('genattr-common', 'gentarget-def', 'genemit', 'genattrtab', 'genrecog')


def build_inputs(base, root, flags, programs=PROGRAMS):
    pins = manifest(base, 'continuation-52.json', INDEX)['sha256']
    source, files, products = replay(base, rtl.BUILD, pins, rtl.build_audit)
    if source['rtl']['flags'] != flags:
        raise ValueError('Changed support flags')
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\r\n', '\n')
    recipes = rtl.commands(log, root, flags, programs)
    archive_files, archive, hashes = rtl.source_members(base, root, programs)
    for k, v in archive_files.items():
        if k not in [rtl.unit_source(n) for n in programs + rtl.extra_units(programs)] and files[k] != v:
            raise ValueError('Changed support source')
    selected = {k: v for k, v in files.items() if k == 'libiberty.a' or k.rsplit('.', 1)[-1] in ('h', 'def')}
    for n in programs + rtl.extra_units(programs):
        k = rtl.unit_source(n)
        selected[k] = archive_files[k]
    for n in rtl.SUPPORT:
        selected[n + '.o'] = products[n + '.o']
    return selected, dict(flags=flags, recipes=recipes, archive=archive, members=hashes, support_index=INDEX)


def build_steps(flags, programs=PROGRAMS):
    rows = [['RTLLOG', ': > compile.log', 'compile.log']]
    for n in programs + rtl.extra_units(programs):
        cmd = ('cd /src/repro/build/gcc && /usr/bin/g++ ' + ' '.join(flags) +
               ' -fno-tree-switch-conversion -MD -MF /tmp/vb/' + n + '.d -c ../../' + rtl.unit_source(n) +
               ' -o /tmp/vb/' + n + '.o 2>> /tmp/vb/compile.log')
        rows.append(['RTLUNIT', cmd, n + '.o ' + n + '.d compile.log'])
    for n in programs:
        objects = ' '.join('/src/repro/' + k + '.o' for k in rtl.SUPPORT)
        if n == 'genrecog':
            objects += ' inchash.o'
        cmd = ('/usr/bin/g++ -static -no-pie -fno-PIE ' + n + '.o ' + objects +
               ' /src/repro/libiberty.a' + (' -lm' if n == 'genautomata' else '') + ' -o ' + n + ' 2>> compile.log')
        rows.append(['RTLLINK', cmd, n + ' compile.log'])
    return rows


def build_audit(outputs, files, programs=PROGRAMS):
    units = programs + rtl.extra_units(programs)
    records = [elf_record(n + '.o', outputs[n + '.o'], 1, [], []) for n in units]
    records += [elf_record(n, outputs[n], 2, ['main'], []) for n in programs]
    deps = {n: dependencies(n, outputs[n + '.d'], files) for n in units}
    if (any('tree/gcc/toolchain-case.h' not in deps[n] for n in CASE if n in programs) or
            any('build/gcc/insn-constants.h' not in deps[n] for n in programs) or
            ('gentarget-def' in programs and 'tree/gcc/target-insns.def' not in deps['gentarget-def'])):
        raise ValueError('Missing machine header dependency')
    return dict(probe_passed=all(v['passed'] for v in records) and not outputs['compile.log'],
                dependencies=deps, artifacts=records, diagnostics=len(outputs['compile.log']))


CONDITION_INDEX = '93a4d4388dac059929097c518a9d5c21cde7a9aead407e891831285e8edf33aa'
BUILD = 'rtl-221-84'
AUDIT = '8aeba7d32bba3548d0dea676aeb68bad7a3c079f4fcbfa4b6e2c61a001642682'
REFERENCE = {
    'insn-attr.h': 'f13bf130478241d97906852b2816cbce340a6cecf810686a67fee1e6eb384638',
    'insn-attr-common.h': '3a1e8b0744526d30f3877aa988e52ec894b34f782d9a6b127191e94a30f68130',
    'insn-config.h': '1388e2846c5643767da4f5aa72bea8857b9b4643337ba0f2b41c7f10dbad8aa1',
    'insn-target-def.h': '09e85fc45db695ef937234537702bd5d7d2607095b83672f763b4ff2521dd5bc'}


def condition_table(base):
    pins = manifest(base, 'continuation-53.json', CONDITION_INDEX)['sha256']
    _, files, outputs = replay(base, 'rtl-220-83', pins, lambda out, _: conditions.execution_audit(out))
    if sha(files['gencondmd']) != pins['rtl-219-82/guest/artifacts/gencondmd']:
        raise ValueError('Unexpected condition program')
    return outputs['insn-conditions.md']


def joined_log(text):
    return ' '.join(text.replace('\r\n', '\n').replace('\\\n', ' ').split())


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 221)
    if stored != fresh or not fresh['probe_passed']:
        raise ValueError('Unverified machine generators')
    files = rtl.machine_files(base)
    files['insn-conditions.md'] = condition_table(base)
    files['layout.c'] = tp.checked('layout.c', read_bytes('/repo/guest/md-headers.c'))
    files['layout.h'] = tp.checked('layout.h', ('static const char recorded_root[] = "' + root + '";\n').encode())
    log = joined_log(pinned(base + '/seed-23/build.log', LOG).decode())
    for n in PROGRAMS:
        files[n] = outputs[n]
        suffix = n[3:] + '.h'
        command = 'toolchain_run_gen.py build/' + n + ' ' + args + ' insn-conditions.md > tmp-' + suffix
        if log.count(command) != 1 or log.count('move-if-change tmp-' + suffix + ' insn-' + suffix) != 1:
            raise ValueError('Changed machine header command')
        k = 'insn-' + suffix
        tp.checked(k, pinned(root + '/build/gcc/' + k, REFERENCE[k]))
    return files, dict(arguments=args, build_audit=AUDIT, references=REFERENCE, condition_index=CONDITION_INDEX)


def execute_steps(args):
    rows = [['RTLLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
            ['RTLLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
             ' && ./layout ' + ' '.join('build/' + n for n in PROGRAMS) + ' 2>> layout.log', 'layout layout.log']]
    for n in PROGRAMS:
        k = 'insn-' + n[3:] + '.h'
        cmd = 'build/' + n + ' ' + args + ' insn-conditions.md > ' + k + ' 2>> run.log'
        rows.append(['RTLGENERATE', cmd, k + ' run.log'])
    return rows
