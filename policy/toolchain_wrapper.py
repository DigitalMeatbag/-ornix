"""Private GCC host and target wrappers from pinned configuration lists."""
import argparse
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned
from toolchain_extract import put
from toolchain_version import lineage, INDEX
import toolchain_preprocess as tp

NAMES = ('config.h', 'tm.h', 'tm_p.h')


def settings(make):
    def words(key):
        values = [line.split('=', 1)[1] for line in make.decode().splitlines() if line[:len(key)+1] == key + '=']
        if len(values) != 1:
            raise ValueError('Ambiguous configuration variable')
        return values[0].split()

    if words('target_cpu_default') or words('host_xm_defines'):
        raise ValueError('Unexpected defaults')
    lists = dict(host_headers=words('host_xm_include_list'), target_headers=words('tm_include_list'),
                 prototypes=words('tm_p_include_list'))
    if lists['host_headers'] != ['auto-host.h', 'ansidecl.h'] or lists['target_headers'].count('defaults.h') != 1:
        raise ValueError('Unexpected configuration view')
    for names in lists.values():
        if not names or len(set(names)) != len(names) or any(
                not re.fullmatch(r'(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.h', n) for n in names):
            raise ValueError('Invalid include list')
    defines = {}
    for item in words('tm_defines'):
        if not re.fullmatch('[A-Z_][A-Z_0-9]*=[A-Z_0-9]+', item):
            raise ValueError('Unexpected macro')
        k, v = item.split('=')
        if k in defines:
            raise ValueError('Duplicate definition')
        defines[k] = v
    lists['definitions'] = [word for pair in defines.items() for word in pair]
    data = ''.join('static const char *const ' + k + '[] = {' +
                   ''.join('"' + n + '", ' for n in items) + '0};\n' for k, items in lists.items())
    return tp.checked('settings.h', data.encode())


def plan(base, number):
    if number < 162:
        raise ValueError('Reserved selector')
    config = lineage(base)
    key = 'frontend-sources-2/projections.json'
    root = manifest(base, key, tp.PINS[key])['root']
    make = pinned(root + '/build/gcc/Makefile', config['files']['gcc/Makefile'])
    expected = {}
    for n in NAMES:
        item = config['headers'][n]
        if (item['view'] != root + '/host/' + n or item['origin'] != root + '/build/gcc/' + n
                or item['template'] != 'gcc/mkconfig.sh'):
            raise ValueError('Wrong configuration origin')
        expected[n] = pinned(item['origin'], item['sha256'])
    files = {'settings.h': settings(make), 'wrapper.c': read_bytes('/repo/guest/config-wrapper.c')}
    for name, data in files.items():
        tp.checked(name, data)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  wrapper=dict(index=INDEX, number=number, make=sha(make), script=config['files']['gcc/mkconfig.sh']),
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    return source, files, expected


def steps():
    return [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/wrapper.c -o wrapper 2> cc.log',
             'wrapper cc.log'],
            ['REJECT', 'if ./wrapper bconfig.h > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './wrapper > generate.log 2>&1', 'generate.log ' + ' '.join(NAMES)]]


def compare(n, data, raw):
    canonical = normalize(raw)
    return dict(raw=sha(raw), canonical=sha(canonical), actual=sha(tp.checked(n, data)),
                raw_equal=data == raw, canonical_equal=data == canonical)


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed wrapper recipe')
    tp.check_image(run, source, files)
    elf = elf_record('wrapper', outputs['wrapper'], 2, ['main'], [])
    checks = {n: compare(n, outputs[n], expected[n]) for n in NAMES}
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and all(r['canonical_equal'] for r in checks.values())
    return dict(accepted=False, tools_installed=False, wrapper_passed=passed, artifact=elf,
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
        dest = a.run + '/guest/wrapper-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained wrapper audit')
        save(dest, report)
        print('WRAPPER_PASSED', report['wrapper_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['wrapper'], sorted(files), steps())
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
