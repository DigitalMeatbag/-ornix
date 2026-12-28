"""Private GCC condition table build from native predicate products."""
from toolchain_as import digest, elf_record, sha
from toolchain_cc1 import session
from toolchain_consume import manifest, pinned
from toolchain_md import LOG, dependencies, references
from toolchain_repro import source_command
from toolchain_smallgen import remap_options
import toolchain_preprocess as tp

INDEX = '2c8ee214d8f9284e594d2a2f887baa2cc32cc0271dad7b946bac4132bf293a1f'
CONDITIONS = '25c512438e554b71781137ebe6a038948a7d999cf2e4b93d9efc9d55939e769d'
GENERATED = ('build/gencondmd.c', 'tm-preds.h', 'tm-constrs.h')


def replay(base, name, pins, check):
    run = base + '/' + name
    key = name + '/inputs/projections.json'
    expected = manifest(base, key, pins[key])
    key = name + '/guest/rtl-audit.json'
    stored = manifest(base, key, pins[key])
    actual, outputs = session(base, run)
    if actual != expected:
        raise ValueError('Changed RTL projections')
    files = {v['file']: pinned(run + '/inputs/' + v['file'], v['sha256']) for v in actual['projections']}
    tp.check_image(run, actual, files)
    fresh = check(outputs, files)
    if (not fresh['probe_passed'] or stored != dict(fresh, accepted=False, tools_installed=False,
            session_sha256=digest(run + '/guest/acceptance.json'))):
        raise ValueError('Changed RTL input audit')
    return actual, files, outputs


def recorded_flags(base):
    root, _, flags, _, _ = references(base)
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\r\n', '\n')
    args = source_command(log, 'build/gencondmd.c', 'build/gencondmd.o', 'toolchain_view_cxx.py')
    if (remap_options(args, root) != flags or
            log.count('build/gencondmd.o ../build-x86_64-pc-linux-musl/libiberty/libiberty.a') != 1 or
            log.count('toolchain_run_gen.py build/gencondmd > tmp-cond.md') != 1):
        raise ValueError('Changed condition program recipe')
    tp.checked('insn-conditions.md', pinned(root + '/build/gcc/insn-conditions.md', CONDITIONS))
    return flags


def build_inputs(base):
    import toolchain_rtl as rtl
    pins = manifest(base, 'continuation-52.json', INDEX)['sha256']
    source, files, tools = replay(base, rtl.BUILD, pins, rtl.build_audit)
    _, inputs, products = replay(base, 'rtl-218-81', pins, lambda out, _: rtl.execution_audit(out))
    flags = recorded_flags(base)
    if source['rtl']['flags'] != flags or any(inputs[k] != tools[k] for k in rtl.PROGRAMS):
        raise ValueError('Mismatched predicate toolchain')
    selected = {k: v for k, v in files.items() if k == 'libiberty.a' or k.rsplit('.', 1)[-1] in ('h', 'def')}
    for name in GENERATED:
        target = 'build/gcc/' + name
        if target in selected:
            raise ValueError('Conflicting condition program inputs')
        selected[target] = products[name.rsplit('/', 1)[-1]]
    return selected, dict(flags=flags, index=INDEX, generated=list(GENERATED))


def build_steps(flags):
    return [
        ['RTLLOG', ': > compile.log', 'compile.log'],
        ['CONDUNIT', 'cd /src/repro/build/gcc && /usr/bin/g++ ' + ' '.join(flags) +
         ' -MD -MF /tmp/vb/gencondmd.d -c build/gencondmd.c -o /tmp/vb/gencondmd.o 2>> /tmp/vb/compile.log',
         'gencondmd.o gencondmd.d compile.log'],
        ['CONDLINK', '/usr/bin/g++ -static -no-pie -fno-PIE gencondmd.o /src/repro/libiberty.a'
         ' -o gencondmd 2>> compile.log', 'gencondmd compile.log']]


def build_audit(outputs, files):
    artifacts = [elf_record('gencondmd.o', outputs['gencondmd.o'], 1, [], []),
                 elf_record('gencondmd', outputs['gencondmd'], 2, ['main'], [])]
    deps = dependencies('gencondmd', outputs['gencondmd.d'], files, 'build/gcc/build/gencondmd.c')
    required = GENERATED + ('insn-constants.h', 'insn-modes.h', 'insn-modes-inline.h',
                            'options.h', 'auto-host.h', 'tm.h', 'tm_p.h', 'gtype-desc.h', 'bversion.h', 'bconfig.h')
    if any('build/gcc/' + k not in deps for k in required):
        raise ValueError('Missing condition program dependency')
    return dict(probe_passed=all(v['passed'] for v in artifacts) and not outputs['compile.log'],
                dependencies=deps, artifacts=artifacts, diagnostics=len(outputs['compile.log']))


BUILD = 'rtl-219-82'
AUDIT = '8dc97e1a166e7cf843c75db77f2f5f768b39b010d18fad52a7e8069648ec4253'
LOADER = b'''#include <sys/stat.h>
int main(void) { return chmod("/src/repro/gencondmd", 0700) != 0; }
'''


def execution_inputs(base):
    import toolchain_rtl as rtl
    expected = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 219)
    if expected != fresh or not fresh['probe_passed']:
        raise ValueError('Changed condition program audit')
    return {'loader.c': LOADER, 'gencondmd': outputs['gencondmd']}, dict(build_audit=AUDIT, expected=CONDITIONS)


def execute_steps():
    return [
        ['RTLLOG', ': > loader.log && : > run.log', 'loader.log run.log'],
        ['RTLLOAD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/loader.c -o loader 2> loader.log'
         ' && ./loader 2>> loader.log', 'loader loader.log'],
        ['CONDRUN', '/src/repro/gencondmd > insn-conditions.md 2> run.log', 'insn-conditions.md run.log']]


def execution_audit(outputs):
    helper = elf_record('loader', outputs['loader'], 2, ['main'], [])
    logs = {k: len(outputs[k]) for k in ('loader.log', 'run.log')}
    actual = sha(tp.checked('insn-conditions.md', outputs['insn-conditions.md']))
    return dict(probe_passed=helper['passed'] and not any(logs.values()) and actual == CONDITIONS,
                helper=helper, diagnostics=logs, actual=actual, expected=CONDITIONS)
