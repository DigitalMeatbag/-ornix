"""Private guest reconstruction of GCC's version header."""
import argparse
import os
import tempfile
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_config_inventory import inventory, version_header
from toolchain_consume import manifest, pinned
from toolchain_extract import put
import toolchain_preprocess as tp

INDEX = '3983b650d71489ef4de5bf5c1bf87bbfa98146720e2f9b839be2051f3fa37f67'


def lineage(base):
    pins = manifest(base, 'continuation-30.json', INDEX)['sha256']
    config = manifest(base, 'config-30.json', pins['config-30.json'])
    tmp = tempfile.TemporaryDirectory()
    try:
        inventory(base, tmp.name + '/config.json')
        if load(tmp.name + '/config.json') != config:
            raise ValueError('Changed configuration')
    finally:
        tmp.cleanup()
    return config


def plan(base, number):
    if number < 160:
        raise ValueError('Reserved selector')
    config = lineage(base)
    header = config['headers']['bversion.h']
    key = 'frontend-sources-2/projections.json'
    root = manifest(base, key, tp.PINS[key])['root']
    template = header['template']
    raw = pinned(root + '/input/gcc-9.5.0/' + template, config['files'][template])
    expected = pinned(header['origin'], header['sha256'])
    if header['view'] != root + '/host/bversion.h' or version_header(raw) != expected:
        raise ValueError('Unexpected header')
    files = {'BASE-VER': raw, 'version.c': read_bytes('/repo/guest/version-header.c'),
             'invalid': raw + b'0'}
    for name, data in files.items():
        tp.checked(name, data)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  version_header=dict(index=INDEX, number=number, expected=header['sha256']),
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    return source, files, expected


def steps():
    return [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/version.c -o version 2> cc.log',
             'version cc.log'],
            ['REJECT', 'if ./version < /src/repro/invalid > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './version < /src/repro/BASE-VER > bversion.h 2> generate.log', 'bversion.h generate.log']]


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed version recipe')
    tp.check_image(run, source, files)
    elf = elf_record('version', outputs['version'], 2, ['main'], [])
    data = tp.checked('bversion.h', outputs['bversion.h'])
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and data == expected
    return dict(accepted=False, tools_installed=False, version_passed=passed, artifact=elf,
                diagnostics=logs, actual=sha(data), expected=sha(expected),
                session_sha256=digest(run + '/guest/acceptance.json')), data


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
        dest = a.run + '/guest/version-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained version audit')
        save(dest, report)
        print('VERSION_PASSED', report['version_passed'], sha(data))
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['version_header'], sorted(files), steps())
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
