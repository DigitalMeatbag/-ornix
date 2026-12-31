"""Reproduce gmp.h using inherited answers in a private guest."""
import argparse
import json
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned, COMPARE
from toolchain_extract import put
from toolchain_version import lineage, INDEX
from toolchain_wrapper import compare
import toolchain_preprocess as tp

NAME = 'gmp.h'
DRIVER = '/usr/bin/gcc'
FLAGS = '-O2 -g0 -std=gnu99 -fno-jump-tables -DNO_ASM'
from toolchain_gmp_header import project


def plan(base, number):
    if number not in (166, 249, 275, 283):raise ValueError('Reserved selector')
    cfg=lineage(base)
    key='frontend-sources-2/projections.json'
    root=manifest(base,key,tp.PINS[key])['root']
    template=pinned(root+'/input/gcc-9.5.0/gmp/gmp-h.in',cfg['files']['gmp/gmp-h.in'])
    status=pinned(root+'/build/gmp/config.status',cfg['files']['gmp/config.status'])
    expected,answers=project(template,status)
    item=cfg['headers']['gmp.h']
    if expected!=pinned(item['origin'],item['sha256']) or expected!=pinned(item['view'],item['sha256']):
        raise ValueError('Different raw GMP header')
    if number == 283:
        answers.update({b'CC': DRIVER.encode(), b'CFLAGS': FLAGS.encode()})
        expected = re.sub(rb'@([A-Za-z_]\w*)@', lambda m: answers[m[1]], template)
    def array(name,values):
        return 'static const char *const '+name+'[] = {'+','.join(json.dumps(normalize(v).decode(),ensure_ascii=False) for v in values)+'};\n'
    settings=(array('keys',sorted(answers))+array('values',[answers[k] for k in sorted(answers)])).encode()
    files={'template.in':normalize(template),'settings.h':settings,
           'gmp.c':read_bytes('/repo/guest/gmp-header.c'),'make-utf8.h':read_bytes('/repo/guest/make-utf8.h'),
           'invalid':b'@UNKNOWN@\n'}
    header = dict(number=number,inherited=True,template=sha(template),status=sha(status),expected=sha(expected))
    if number in (249, 275, 283):
        import toolchain_gmp_abi as abi
        if number == 275:
            key = 'frontend-inputs-1/resolution.json'
            policy = abi.compiler_policy(manifest(base, key, tp.PINS[key]))
            if any(normalize(answers[k]) != v for k, v in policy.items()):
                raise ValueError('GMP configuration and compile traces disagree')
            answers.update(policy)
            header.update(compiler_recipes=166, resolution=tp.PINS[key])
        header['probe'] = abi.prepare(root, template, answers, files)
    if number == 283:
        header['probe'].update(inherited=[], driver=DRIVER, flags=FLAGS)
        files['check.c'] = read_bytes('/repo/guest/gmp-check.c')
    for name,data in files.items():tp.checked(name,data)
    installed=base+'/native-pair-2'
    source=dict(accepted=False,installation=installed,frontends=tp.native_tools(installed),
                gmp_header=header,
                projections=[dict(file=k,sha256=sha(v)) for k,v in sorted(files.items())])
    return source,files,expected


def steps(header=None):
    rows = [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/gmp.c -I/src/repro -o gmpgen 2> cc.log',
             'gmpgen cc.log'],
            ['REJECT', 'if ./gmpgen /src/repro/invalid > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './gmpgen /src/repro/template.in > gmp.h 2> generate.log', 'gmp.h generate.log']]
    if header and 'probe' in header:
        import toolchain_gmp_abi as abi
        rows[0][1] = rows[0][1].replace('-I/src/repro', '-I.')
        if header.get('number') == 283:
            rows += [['LIMB', DRIVER+' '+FLAGS+' -I. -c /src/repro/check.c -o limb.o', 'limb.o'],
                     ['LINKLIMB', DRIVER+' -static -no-pie limb.o -o limb', 'limb'],
                     ['RUNLIMB', './limb > identity.log', 'identity.log']]
        return abi.steps(header['probe']) + rows
    return rows


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed gmp_header recipe')
    tp.check_image(run, source, files)
    elf = elf_record('gmpgen', outputs['gmpgen'], 2, ['main'], [])
    checks = {NAME: compare(NAME, outputs[NAME], expected)}
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and all(r['canonical_equal'] for r in checks.values())
    extra = {}
    if number in (249, 275):
        import toolchain_gmp_abi as abi
        from toolchain_gmp_inputs import add_gmp
        native = {}
        add_gmp(base, native)
        if outputs[NAME] != native['build/./gmp/gmp.h']['data']:
            raise ValueError('Different native GMP header')
        extra['probe'] = abi.audit(source['gmp_header']['probe'], outputs)
    if number == 283:
        import toolchain_gmp_abi as abi
        from toolchain_reference import PIN
        pins = manifest(base, 'continuation-77.json', PIN)['sha256']
        key = 'gmp-header-275-133/guest/artifacts/gmp.h'
        old = pinned(base+'/'+key, pins[key]).splitlines(keepends=True)
        new = outputs[NAME].splitlines(keepends=True)
        changed = [(a, b) for a, b in zip(old, new, strict=True) if a != b]
        if (len(changed) != 1 or not changed[0][0].split()[:2] == [b'#define', b'__GMP_CC']
                or changed[0][1] != b'#define __GMP_CC "/usr/bin/gcc"\n'
                or outputs['identity.log'] != (DRIVER+'\n'+FLAGS+'\n').encode()):
            raise ValueError('Unexpected GMP identity')
        extra['probe'] = abi.audit(source['gmp_header']['probe'], outputs)
        extra['dependent'] = [elf_record(name, outputs[name], kind, ['main'], [])
                              for name, kind in [('limb.o', 1), ('limb', 2)]]
        passed = passed and all(v['passed'] for v in extra['dependent'])
    return dict(**extra, accepted=False, tools_installed=False, gmp_header_passed=passed, artifact=elf,
                diagnostics=logs, comparisons=checks, session_sha256=digest(run + '/guest/acceptance.json')), outputs


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--audit', action='store_true')
    a = parser.parse_args()
    if a.audit:
        report, data = verify(a.base, a.run, a.number)
        dest = a.run + '/guest/gmp_header-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained gmp_header audit')
        save(dest, report)
        print('GMP_HEADER_PASSED', report['gmp_header_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['gmp_header'], sorted(files), steps(source['gmp_header']))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
