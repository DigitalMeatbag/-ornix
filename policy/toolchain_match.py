"""Private pattern generator inputs. No installation or acceptance."""
from toolchain_as import digest, elf_record, sha
from toolchain_cc1 import session
from toolchain_consume import manifest, pinned
from toolchain_md import LOG, MODE_INDEX
from toolchain_md_headers import joined_log
import toolchain_preprocess as tp

MACRO = 'gencfn-macros'
SMALL = 'smallgen-139-31'
OPERATORS = 'cfn-operators.pd'
HEADER = 'case-cfn-macros.h'
CFN = {OPERATORS: '59fd6a281ca4c8846c80609d186cdddfb6063625bc2351a09af8797a343e8d10',
       HEADER: '1e8ee77b41b31088747132a8a6e9d7e908c690aee16d41b6ac6fa8e649053f0a'}
LOADER = b'''#include <sys/stat.h>
int main(void) { return chmod("/src/repro/gencfn-macros", 0700) != 0; }
'''


def macro_inputs(base, root):
    pins = manifest(base, 'continuation-21.json', MODE_INDEX)['sha256']
    folder = base + '/' + SMALL
    key = SMALL + '/guest/smallgen-audit.json'
    report = manifest(base, key, pins[key])
    key = SMALL + '/inputs/projections.json'
    expected = manifest(base, key, pins[key])
    source, outputs = session(base, folder)
    if (source != expected or not report['execution_passed'] or outputs['compile.log'] or outputs['run.log']
            or digest(folder + '/guest/acceptance.json') != report['session_sha256']
            or report['inputs_sha256'] != pins[key]):
        raise ValueError('Changed small generator session')
    files = {v['file']: pinned(folder + '/inputs/' + v['file'], v['sha256']) for v in source['projections']}
    tp.check_image(folder, source, files)
    for name in (MACRO, MACRO + '.o', HEADER):
        if sha(outputs[name]) != pins[SMALL + '/guest/artifacts/' + name]:
            raise ValueError('Changed native macro product')
    if (not elf_record(MACRO, outputs[MACRO], 2, ['main'], [])['passed'] or
            not elf_record(MACRO + '.o', outputs[MACRO + '.o'], 1, [], [])['passed']):
        raise ValueError('Unverified native macro ELF')
    log = joined_log(pinned(base + '/seed-23/build.log', LOG).decode())
    if log.count('toolchain_run_gen.py build/gencfn-macros -o > tmp-cfn-operators.pd') != 1:
        raise ValueError('Unverified operator command')
    for name, pin in CFN.items():
        tp.checked(name, pinned(root + '/build/gcc/' + name, pin))
    if sha(outputs[HEADER]) != CFN[HEADER]:
        raise ValueError('Changed macro header')
    return {MACRO: outputs[MACRO], 'loader.c': tp.checked('loader.c', LOADER)}, dict(index=MODE_INDEX, cfn=CFN)


def macro_steps():
    return [
        ['RTLLOG', ': > loader.log && : > run.log', 'loader.log run.log'],
        ['RTLLOAD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/loader.c -o loader 2> loader.log'
         ' && ./loader 2>> loader.log', 'loader loader.log'],
        ['MACRO', '/src/repro/gencfn-macros -o > cfn-operators.pd 2> run.log', 'cfn-operators.pd run.log']]


def macro_audit(outputs):
    helper = elf_record('loader', outputs['loader'], 2, ['main'], [])
    actual = sha(tp.checked(OPERATORS, outputs[OPERATORS]))
    logs = {k: len(outputs[k]) for k in ('loader.log', 'run.log')}
    return dict(probe_passed=helper['passed'] and actual == CFN[OPERATORS] and not any(logs.values()),
                helper=helper, actual=actual, expected=CFN[OPERATORS], diagnostics=logs)


BUILD = 'rtl-245-103'
AUDIT = '4c4c9bde4b35a357d078e606cf12420d90d6e549f745502414ffdf690a131acc'
MACROS = 'rtl-244-102'
OP_AUDIT = '354490275d66e7cb20ff9b3d04433a69aba421af1f6e6dd2aa48448271109aa1'
REFERENCE = {'gimple-match.c': '4b3c9ff666fada4f31cb8865d6393f075eb94e604a1e49c643daacc915d466c1',
             'generic-match.c': 'dec713eb2900c4d4725c743ea41fa3236fca5b686567e0cd6e09957b98ddd7b9'}
STATISTICS = 'c68970bb1ac8f68257ca811253be32e73d3b891e61581ff1c515219bddd1aee5'


def statistics(base):
    lines = pinned(base + '/seed-23/build.log', LOG).splitlines()
    rows = [lines[i-1] for i in (7947, 7948, 7949, 7953)]
    text = b'\n'.join(rows) + b'\n'
    if sha(text) != STATISTICS or any(lines.count(line) != 1 for line in rows):
        raise ValueError('Changed pattern statistics')
    return text


def execution_inputs(base, root):
    import toolchain_rtl as rtl
    import toolchain_match_build as build
    from toolchain_match_proofs import verified
    stored = manifest(base, MACROS + '/guest/rtl-audit.json', OP_AUDIT)
    fresh, macros = rtl.verify(base, base + '/' + MACROS, 244)
    if fresh != stored or not fresh['probe_passed']:
        raise ValueError('Changed native operators')
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    folder = base + '/' + BUILD
    fresh, outputs = rtl.verify(base, folder, 245)
    if (fresh != stored or fresh['diagnostics'] or
            [v['name'] for v in fresh['artifacts'] if not v['passed']] != ['genmatch']):
        raise ValueError('Changed generator build')
    record = verified(base, outputs['genmatch'], rtl.read_bytes(folder + '/inputs/libcpp.a'),
                      rtl.read_bytes(folder + '/inputs/libiberty.a'))
    log = joined_log(pinned(base + '/seed-23/build.log', LOG).decode())
    for name, pin in REFERENCE.items():
        cmd = ('toolchain_run_gen.py build/genmatch --' + name.split('-')[0] + ' ' +
               root + '/input/' + build.TOP + build.PATTERN + ' > tmp-' + name)
        if log.count(cmd) != 1:
            raise ValueError('Unexpected generator command')
        tp.checked(name, pinned(root + '/build/gcc/' + name, pin))
    files = {'genmatch': outputs['genmatch'], OPERATORS: macros[OPERATORS],
             'md/match.pd': build.inputs(base, root)[1],
             'layout.c': tp.checked('layout.c', rtl.read_bytes('/repo/guest/match-layout.c')),
             'layout.h': tp.checked('layout.h', ('static const char recorded_root[] = "' + root + '";\n').encode())}
    return files, dict(root=root, program=record, build=AUDIT, operators=OP_AUDIT,
                       reference=REFERENCE, statistics=sha(statistics(base)))


def execute_steps(root):
    rows = [['RTLLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
            ['RTLLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
             ' && ./layout 2>> layout.log', 'layout layout.log']]
    for name in REFERENCE:
        cmd = 'build/genmatch --' + name.split('-')[0] + ' ' + root + '/md/match.pd > ' + name + ' 2>> run.log'
        rows.append(['RTLGENERATE', cmd, name + ' run.log'])
    return rows
