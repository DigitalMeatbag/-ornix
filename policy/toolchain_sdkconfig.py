"""Reproduce target SDK config.h using inherited answers in a private guest."""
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

NAME='config.h'
from toolchain_autohost import project


def plan(base,number):
    if number<172:raise ValueError('Reserved selector')
    if number == 404:
        from toolchain_sdk_target import stage
        from toolchain_pack import enable
        from toolchain_reference import read
        root = read(base+'/frontend-inputs-1/resolution.json', tp.PINS['frontend-inputs-1/resolution.json'])['root']
        src = root+'/input/gcc-9.5.0/libstdc++-v3/'
        template = pinned(src+'config.h.in', '88d293bafccd1ab9edf3a0a23b136a489c7dc68370afe15a9cd54fbd8d3762f5')
        folder = base+'/sdkconfig-403-186/guest/artifacts/'
        oracle = pinned(folder+'answers', '21370c42ca1d894cc25fb418b20932b3a927e3d26f68ac02d6d0bfb199e9999a')
        expected = pinned(folder+'config.h', '18610ee8393d2b45078d359fb1450507ba12f376171fb5c0ad96be175463667b')
        files = {'answers.in': oracle, 'autohost.c': read_bytes('/repo/guest/sdkconfig.c'),
                 'invalid': b'A 1\nA 2\n\n#undef A\n', 'measure.c': tp.MEASURE}
        target = stage(files, oracle, read_bytes(src+'configure.ac'))
        if files['template.in'] != normalize(template) or len(files['remaining.in'].splitlines()) != 3:
            raise ValueError('Unexpected target template or choices')
        files['template.in'] = normalize(template)
        installed = base+'/native-pair-2'
        source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                      sdkconfig=dict(number=number, inherited=True, template=sha(template), target=target,
                                     counts=dict(records=222, distinct=194, used=194, missing=128)),
                      projections=[dict(file=k, sha256=sha(tp.checked(k, v))) for k, v in sorted(files.items())])
        enable(base, source, files)
        return source, files, expected
    cfg=lineage(base);key='frontend-sources-2/projections.json'
    root=manifest(base,key,tp.PINS[key])['root'];folder=root+'/build/x86_64-pc-linux-musl/libstdc++-v3/'
    prior=manifest(base,'continuation-36.json','66af21343c0a3dcb2a9b27c595bd57224af39701b22eb74b0dd8b8932a65ca8c')['sha256']
    status=pinned(folder+'config.status',prior['sdk-origin-36/config.status'])
    log=pinned(folder+'config.log',prior['sdk-origin-36/config.log'])
    template=pinned(root+'/input/gcc-9.5.0/libstdc++-v3/config.h.in','88d293bafccd1ab9edf3a0a23b136a489c7dc68370afe15a9cd54fbd8d3762f5')
    data,expected,counts=project(template,status,log)
    expected=expected.replace(b'/* auto-host.h.  Generated from config.in by configure.  */',b'/* config.h.  Generated from config.h.in by configure.  */',1)
    if expected!=pinned(folder+'config.h',prior['sdk-origin-36/config.h']):raise ValueError('Different inherited SDK configuration')
    files={'answers.in':data,'autohost.c':read_bytes('/repo/guest/sdkconfig.c'),'invalid':b'A 1\nA 2\n\n#undef A\n'}
    if number == 403:
        from toolchain_sdk_target import stage
        target = stage(files, data)
    for n,d in files.items():tp.checked(n,d)
    installed=base+'/native-pair-2'
    source=dict(accepted=False,installation=installed,frontends=tp.native_tools(installed),
                sdkconfig=dict(number=number,inherited=True,template=sha(template),status=sha(status),log=sha(log),counts=counts),
                projections=[dict(file=k,sha256=sha(v)) for k,v in sorted(files.items())])
    if number == 403:
        source['sdkconfig']['target'] = target
    return source,files,expected


def steps(number=None):
    rows = [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/autohost.c -o autohost 2> cc.log',
             'autohost cc.log'],
            ['REJECT', 'if ./autohost < /src/repro/invalid > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './autohost < /src/repro/answers.in > config.h 2> generate.log', 'config.h generate.log']]
    if number in (403, 404):
        from toolchain_sdk_target import steps as target_steps
        rows[-1][1] = rows[-1][1].replace('/src/repro/answers.in', 'answers')
        if number == 404:
            return [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']] + target_steps(True)+rows
        return target_steps()+rows
    return rows


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed SDK configuration recipe')
    tp.check_image(run, source, files)
    elf = elf_record('autohost', outputs['autohost'], 2, ['main'], [])
    checks = {NAME: compare(NAME, outputs[NAME], expected)}
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and all(r['canonical_equal'] for r in checks.values())
    report = dict(accepted=False, tools_installed=False, sdkconfig_passed=passed, artifact=elf,
                  diagnostics=logs, comparisons=checks, session_sha256=digest(run + '/guest/acceptance.json'))
    if number in (403, 404):
        from toolchain_sdk_target import verify as target_verify
        report['target'] = target_verify(source, outputs)
    return report, outputs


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
        dest = a.run + '/guest/sdkconfig-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained SDK configuration audit')
        save(dest, report)
        print('SDKCONFIG_PASSED', report['sdkconfig_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['sdkconfig']['counts'], sorted(files), steps(a.number))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
