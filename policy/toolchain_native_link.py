"""Link guest-built binutils objects using externally selected link inputs."""
import argparse
import os
import shutil

import toolchain_binutils_probes as probes
from toolchain_as import (ADDITIONAL, OBJECTS, check_runtime, elf_record, image, linked_proofs,
                          load, read_bytes, save, verify_session)
from toolchain_closure import FOLDERS, report
from toolchain_sources import digest


def link_plan(closure):
    if closure['missing_maps'] or set(closure['tools']) != set(FOLDERS):
        raise ValueError('Missing tool maps')
    units = closure['tools']['as']['units'] + closure['additional']
    files = sorted(OBJECTS | ADDITIONAL)
    names = dict(zip(map(tuple, units), files, strict=True))
    if len(names) != len(files):
        raise ValueError('Duplicate unit')
    return {tool: [names[tuple(u)] for u in item['units']] for tool, item in closure['tools'].items()}


def inputs(base, gas, more, maps):
    closure = report(base, maps)
    links = link_plan(closure)
    projections, audits = [], {}
    for folder, names, label, gate in [(gas, OBJECTS, 'assembler', 'assembler_passed'),
                                       (more, ADDITIONAL, 'additional', 'units_passed')]:
        guest = folder + '/guest'
        file = guest + '/' + label + '-audit.json'
        audit = load(file)
        session = load(guest + '/acceptance.json')
        package = load(folder + '/package/package.json')
        manifest = folder + '/inputs/projections.json'
        expected = closure['tools']['as']['units'] if label == 'assembler' else closure['additional']
        if (not audit[gate] or audit['session_sha256'] != digest(guest + '/acceptance.json')
                or session['transcript_sha256'] != digest(guest + '/serial.log')
                or session['package_sha256'] != digest(folder + '/package/package.json')
                or package['projections_sha256'] != digest(manifest)
                or [(p['group'], p['obj']) for p in load(manifest)['projections']] != list(map(tuple, expected))):
            raise ValueError('Unverified input session ' + label)
        audits[label] = digest(file)
        records = {v['name']: v for v in audit['artifacts']}
        for name in sorted(names):
            src = guest + '/artifacts/' + name
            value = digest(src)
            if not records[name]['passed'] or records[name]['sha256'] != value or session['artifacts'][name] != value:
                raise ValueError('Changed native input ' + name)
            projections.append(dict(file=name, source=src, sha256=value))
    return dict(projections=projections, audits=audits, links=links,
                maps={k: v['map_sha256'] for k, v in closure['tools'].items()})


def package(base, run, plan):
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    for item in plan['projections']:
        shutil.copyfile(item['source'], folder + '/' + item['file'])
    save(folder + '/projections.json', plan)
    replacement = base + '/native-libc-replace-1'
    runtime = check_runtime(base)['resolved']
    image(folder, replacement, replacement + '/guest/acceptance.json', run + '/package')
    file = run + '/package/package.json'
    save(file, dict(load(file), assembler=True, resolved=runtime, links=plan['links']))


def commands(links):
    yield 'COPY', 'cp /src/repro/*.o .'
    for name, objects in links.items():
        if name not in FOLDERS or not objects or not set(objects) <= OBJECTS | ADDITIONAL:
            raise ValueError('Invalid link inputs')
        for i in range(0, len(objects), 80):
            yield 'ARGS_' + name, 'set -- ' + ('"$@" ' if i else '') + ' '.join(objects[i:i+80])
        yield 'LINK_' + name, ('/usr/bin/gcc -static -o ' + name + ' "$@" >> build.log 2>&1 && '
                               'test ! -s build.log || { cat build.log; false; }')


async def rebuild(pkg, check):
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', ': > build.log')
    for key, cmd in commands(pkg['links']):
        await check(key, cmd, 300)
    outputs = await probes.probes(check)
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    files = outputs | set(FOLDERS) | {'build.log'} | set(pkg['resolved'])
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(files)), 2400)
    return files


def audit(base, run, gas, plan):
    if plan != load(run + '/inputs/projections.json'):
        raise ValueError('Changed link plan')
    markers = [k for k, _ in commands(plan['links'])] + probes.MARKERS + ['HELPER', 'TRANSPORT']
    pkg, files = verify_session(base, run, markers, probes.FILES | set(FOLDERS) | {'build.log'})
    if pkg['links'] != plan['links']:
        raise ValueError('Changed native link arguments')
    prior = load(gas + '/guest/assembler-audit.json')
    backend = load(gas + '/package/package.json')['backend']
    record, = [v for v in prior['artifacts'] if v['name'] == backend]
    obj = read_bytes(gas + '/guest/artifacts/' + backend)
    artifacts = []
    for name in sorted(FOLDERS):
        proofs = linked_proofs(files[name], obj, record['proofs']) if name == 'as' else []
        artifacts.append(elf_record(name, files[name], 2, ['main'], proofs))
    checks = probes.audit(files)
    passed = not files['build.log'] and checks['passed'] and all(v['passed'] for v in artifacts)
    save(run + '/guest/binutils-audit.json', dict(accepted=False, binutils_passed=passed,
         clean_build=not files['build.log'], probes=checks, artifacts=artifacts, inputs=plan['audits'],
         session_sha256=digest(run + '/guest/acceptance.json')))
    print('NATIVE_BINUTILS_PASSED=' + str(passed))
    return 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['image', 'audit'])
    for arg in ['base', 'run', 'gas', 'more', 'maps']:
        parser.add_argument(arg)
    args = parser.parse_args()
    plan = inputs(args.base, args.gas, args.more, args.maps)
    if args.action == 'image':
        package(args.base, args.run, plan)
    else:
        raise SystemExit(audit(args.base, args.run, args.gas, plan))
