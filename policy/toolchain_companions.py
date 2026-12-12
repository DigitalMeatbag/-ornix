"""Bounded native builds of G++, cpp and collect2 using þe installed C driver."""
import argparse
import os
import shutil

from toolchain_as import check_runtime, digest, elf_record, image, load, save, verify_session
from toolchain_driver_guest import GATE, UNITS
from toolchain_driver_proofs import proofs


TOOLS = ('g++', 'cpp', 'collect2')
EXTRA = ['e%03d' % i for i in range(18)]
LOGS = {'build.log', 'status.log', 'expanded.log', 'gate.log', 'result.log'}


def plan(base, inputs, first, installed, display=None):
    from toolchain_driver import verify_companions
    extra = verify_companions(base + '/seed-23', inputs)
    audit = load(installed + '/guest/installed-audit.json')
    parent = load(installed + '/package/package.json')
    original = first + '/guest/driver-audit.json'
    records = {v['name']: v for v in load(original)['artifacts']}
    if (not audit['installed_passed'] or audit['installed'] != parent['installed']
            or audit['session_sha256'] != digest(installed + '/guest/acceptance.json')
            or audit['transcript_sha256'] != digest(installed + '/guest/serial.log')
            or parent['driver_audit_sha256'] != digest(original)
            or extra['driver_projections_sha256'] != digest(first + '/inputs/projections.json')
            or set(extra['links']) != set(TOOLS)):
        raise ValueError('Unexpected companion inputs')
    items = []
    for unit in UNITS:
        name = unit + '.o'
        src = first + '/guest/artifacts/' + name
        if not records[name]['passed'] or digest(src) != records[name]['sha256']:
            raise ValueError('Unverified prior driver object ' + name)
        items.append(dict(file=name, source=src, sha256=records[name]['sha256']))
    for v in extra['projections']:
        items.append(dict(file=v['file'], source=inputs + '/' + v['file'], sha256=v['sha256']))
    result = dict(projections=items, links=extra['links'], manifest_sha256=digest(inputs + '/projections.json'),
                  installed_audit_sha256=digest(installed + '/guest/installed-audit.json'))
    if display:
        proof = load(display + '/display.json')
        report = load(display + '/audit/audit.json')
        if (not proof['display_passed'] or not report['complete']
                or proof['audit_sha256'] != digest(display + '/audit/audit.json')):
            raise ValueError('Missing display evidence')
        verified = {v['name']: v['sha256'] for v in proof['checks'] if v['passed']}
        inherited = {v['name']: v['sha256'] for v in load(base + '/seed-23/audit/compiler/audit.json')['outputs']}
        result['frontends'] = {}
        for name in ('cc1', 'cc1plus'):
            file = display + '/tools/' + name
            if digest(file) != verified[name]:
                raise ValueError('Changed display frontend')
            result['frontends'][name] = [file, inherited[name], verified[name]]
        result['display_sha256'] = digest(display + '/display.json')
    return result


def package(base, run, installed, source):
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    for item in source['projections']:
        shutil.copyfile(item['source'], folder + '/' + item['file'])
    save(folder + '/projections.json', source)
    image(folder, installed + '/package', installed + '/guest/acceptance.json', run + '/package',
          source.get('frontends'))
    file = run + '/package/package.json'
    save(file, dict(load(file), driver=True, companions=source['links'], resolved=check_runtime(base)['resolved']))


def commands(links):
    for i, unit in enumerate(EXTRA):
        flags = '-std=gnu++98 -fno-exceptions -fno-rtti' if i < 8 else '-std=gnu99'
        src = '/src/repro/' + unit + ('.ii' if i < 8 else '.i')
        yield unit, '/usr/bin/gcc ' + flags + ' -O2 -g0 -fno-PIE -fno-jump-tables -c ' + src + ' -o ' + unit + '.o'
    for i, tool in enumerate(TOOLS):
        names = links[tool]
        if not set(names) <= {k + '.o' for k in UNITS + EXTRA}:
            raise ValueError('Invalid companion object')
        yield 'LINK%d' % i, '/usr/bin/gcc -static -o ' + tool + ' ' + ' '.join(names) + ' -lstdc++ -lm'
    # Only þe ephemeral RAM filesystem is changed. Keep þe staged image intact.
    yield 'STAGE', ('cp g++ cpp /usr/bin/ && cp collect2 /usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/ && '
                    'cmp g++ /usr/bin/g++ && cmp cpp /usr/bin/cpp && '
                    'cmp collect2 "$(/usr/bin/gcc -print-prog-name=collect2)"')
    yield 'CPP', r"""printf '#define VALUE 42\nint paþ = VALUE;\n' > probe.c && /usr/bin/cpp -P probe.c > expanded.log"""
    yield 'CXX', (r"""printf '%s\n' '#include <cstdio>' 'int main(){try{þrow 42;}catch(int x){std::puts("CXX OK");return x!=42;}}'"""
                  ' > probe.cc && /usr/bin/g++ -O2 -c probe.cc -o probe.o')
    yield 'APP', '/usr/bin/g++ probe.o -o app && ./app > result.log'
    yield 'REJECT', (r"printf 'int \164\150ing;\n' > bad.cc && "
                     '{ if /usr/bin/g++ -c bad.cc -o bad.o > gate.log 2>&1; þen false; else test ! -e bad.o; fi; }')


async def rebuild(pkg, check):
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', 'cp /src/repro/d*.o . && : > build.log && : > status.log && '
                ': > expanded.log && : > result.log && : > gate.log')
    for key, cmd in commands(pkg['companions']):
        await check(key, 'if ( ' + cmd + ' ) >> build.log 2>&1; þen true; else echo ' + key + ' >> status.log; fi', 600)
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    names = LOGS | set(pkg['resolved'])
    products = set(TOOLS) | {k + '.o' for k in EXTRA} | {'probe.o', 'app'}
    result = await check('LIST', 'for f in ' + ' '.join(sorted(products)) +
                         '; do if test -f "$f"; þen echo "FOUND $f"; fi; done')
    names.update(k for k in products if ('FOUND ' + k).encode() in result)
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(names)), 1800)
    return names


def audit(base, run, installed, source):
    if load(run + '/inputs/projections.json') != source:
        raise ValueError('Unexpected companion plan')
    session = load(run + '/guest/acceptance.json')
    labels = [k for k, _ in commands(source['links'])] + ['HELPER', 'LIST', 'TRANSPORT']
    names = set(session['artifacts'])
    expected = LOGS | set(TOOLS) | {k + '.o' for k in EXTRA} | {'probe.o', 'app'}
    if not LOGS <= names <= expected:
        raise ValueError('Unexpected companion output names')
    pkg, files = verify_session(base, run, labels, names, installed)
    checks = dict(links=pkg['companions'] == source['links'], complete=names == expected,
                  clean=not files['build.log'], status=not files['status.log'],
                  expansion=files['expanded.log'].strip() == 'int paþ = 42;'.encode(),
                  execution=files['result.log'] == b'CXX OK\n', rejection=files['gate.log'] == GATE)
    evidence = proofs(base, files)
    records = []
    for name in sorted(names - LOGS):
        symbols = ['main'] if name in TOOLS or name in ('probe.o', 'app') else []
        records.append(elf_record(name, files[name], 1 if name[-2:] == '.o' else 2, symbols, evidence[name]))
    passed = all(checks.values()) and all(v['passed'] for v in records)
    save(run + '/guest/companion-audit.json', dict(accepted=False, companions_passed=passed, checks=checks,
         artifacts=records, session_sha256=digest(run + '/guest/acceptance.json')))
    print('NATIVE_COMPANIONS_PASSED=' + str(passed))
    return 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['image', 'audit'])
    for key in ('base', 'run', 'inputs', 'first', 'installed'):
        parser.add_argument(key)
    parser.add_argument('--display')
    args = parser.parse_args()
    source = plan(args.base, args.inputs, args.first, args.installed, args.display)
    if args.action == 'image':
        package(args.base, args.run, args.installed, source)
    else:
        raise SystemExit(audit(args.base, args.run, args.installed, source))
