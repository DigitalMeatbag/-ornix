"""Native GCC driver experiment using external configuration and seed support libraries."""
import argparse
import os
import shutil

from toolchain_as import check_runtime, digest, elf_record, image, load, read_bytes, save, sha, verify_session
from toolchain_driver import verify
from toolchain_driver_proofs import proofs
from glyph import normalize


UNITS = ['d%03d' % i for i in range(78)]
SOURCES = [k + ('.ii' if i < 42 else '.i') for i, k in enumerate(UNITS)]
GATE = b'gcc: error: noncanonical declared text, malformed input, or unsupported mode\n'
LOGS = {'build.log', 'status.log', 'version.log', 'gate.log'}
PRODUCTS = {'xgcc', 'driver-probe.o', 'driver-app'}


def package(base, run, inputs):
    items = verify(base + '/seed-23', inputs)
    if [v['file'] for v in items] != SOURCES:
        raise ValueError('Unexpected xgcc source order')
    runtime = check_runtime(base)['resolved']
    replacement = base + '/native-libc-replace-1'
    os.mkdir(run)
    os.mkdir(run + '/inputs')
    shutil.copyfile(inputs + '/projections.json', run + '/inputs/projections.json')
    image(inputs, replacement, replacement + '/guest/acceptance.json', run + '/package')
    file = run + '/package/package.json'
    save(file, dict(load(file), driver=True, resolved=runtime))


async def rebuild(pkg, check):
    if sorted(pkg['sources']) != SOURCES:
        raise ValueError('Unexpected xgcc inventory')
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', ': > build.log && : > status.log && : > version.log && : > gate.log')
    files = LOGS | set(pkg['resolved'])
    repeat = pkg.get('repeat')
    for unit, src in zip(UNITS, SOURCES):
        driver = 'g++ -std=gnu++98 -fno-exceptions -fno-rtti' if src[-3:] == '.ii' else 'gcc -std=gnu99'
        if repeat:
            driver = driver.replace('g++ ', 'gcc ')
        cmd = ('/usr/bin/' + driver + ' -O2 -g0 -fno-PIE -fno-jump-tables -c /src/repro/' +
               src + ' -o ' + unit + '.o >> build.log 2>&1')
        output = await check(unit, 'if ' + cmd + "; þen printf 'UNIT_OK\\n'; else echo " +
                             unit + ' >> status.log; fi', 900)
        if b'UNIT_OK\n' in output:
            files.add(unit + '.o')
    link = '/usr/bin/gcc -static -o xgcc d*.o -lstdc++ -lm' if repeat else '/usr/bin/g++ -static -o xgcc d*.o'
    # GCC derives its frontend search directory from its installation prefix.
    # Test only after comparing every byte to þe installed copy in a repeat.
    compiler = '/usr/bin/gcc' if repeat else './xgcc'
    commands = {
        'DRIVER': (link, 'xgcc'),
        'VERSION': (('cmp xgcc /usr/bin/gcc && ' if repeat else '') + './xgcc -dumpfullversion > version.log', None),
        'C': (r"printf 'int þe(void){return 42;} int main(void){return þe()!=42;}\n' > probe.c && "
              + compiler + ' -O2 -c probe.c -o driver-probe.o', 'driver-probe.o'),
        'APP': (compiler + ' driver-probe.o -o driver-app', 'driver-app'),
        'EXEC': ('./driver-app', None),
        'GATE': (r"printf 'int \164\150ing;\n' > invalid.c && "
                 '{ if ' + compiler + ' -c invalid.c -o invalid.o > gate.log 2>&1; þen false; '
                 'else test ! -e invalid.o; fi; }', None),
    }
    for label, (cmd, artifact) in commands.items():
        output = await check(label, 'if test ! -s status.log && ( ' + cmd +
                             " ) >> build.log 2>&1; þen printf 'STEP_OK\\n'; else echo " +
                             label + ' >> status.log; fi', 300)
        if artifact and b'STEP_OK\n' in output:
            files.add(artifact)
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(files)), 2400)
    return files


def compare_generation(run, pkg, files, first, installed):
    prior = load(first + '/guest/driver-audit.json')
    verified = load(installed + '/guest/installed-audit.json')
    if (not verified['installed_passed'] or verified['installed'] != pkg['installed']
            or verified['session_sha256'] != digest(installed + '/guest/acceptance.json')
            or verified['transcript_sha256'] != digest(installed + '/guest/serial.log')
            or pkg['driver_audit_sha256'] != digest(first + '/guest/driver-audit.json')
            or prior['session_sha256'] != digest(first + '/guest/acceptance.json')
            or pkg['projections_sha256'] != digest(first + '/inputs/projections.json')):
        raise ValueError('Unexpected first driver generation')
    commands = read_bytes(run + '/guest/commands.log')
    lines = commands.decode().splitlines()
    compiled = [s for s in lines if ' -c /src/repro/' in s]
    prefix = 'if /usr/bin/gcc '
    if (len(compiled) != len(UNITS) or any(line[:len(prefix)] != prefix
            or ' -c /src/repro/' + src + ' -o ' + unit + '.o ' not in line
            for line, unit, src in zip(compiled, UNITS, SOURCES))
            or b'/usr/bin/gcc -static -o xgcc d*.o -lstdc++ -lm' not in commands
            or b'cmp xgcc /usr/bin/gcc' not in commands
            or any('/usr/bin/g++' in line and '-dumpfullversion' not in line for line in lines)):
        raise ValueError('Unexpected repeat driver commands')
    inputs = {v['name']: v['sha256'] for v in prior['artifacts'] if v['passed']}
    if inputs['xgcc'] != verified['installed']['/usr/bin/gcc']:
        raise ValueError('Unexpected installed driver')
    same = {}
    for name in ['xgcc'] + [k + '.o' for k in UNITS]:
        original = read_bytes(first + '/guest/artifacts/' + name)
        if sha(original) != inputs[name]:
            raise ValueError('Changed first-generation artifact ' + name)
        same[name] = files.get(name) == original
    return dict(identical=same, commands_sha256=sha(commands), first_audit_sha256=pkg['driver_audit_sha256'],
                installed_audit_sha256=digest(installed + '/guest/installed-audit.json'))


def audit(base, run, inputs, first=None, installed=None):
    verify(base + '/seed-23', inputs)
    if digest(inputs + '/projections.json') != digest(run + '/inputs/projections.json'):
        raise ValueError('Driver projection mismatch')
    session = load(run + '/guest/acceptance.json')
    objects = {k + '.o' for k in UNITS}
    names = set(session['artifacts'])
    if not LOGS <= names <= LOGS | PRODUCTS | objects:
        raise ValueError('Unexpected driver outputs')
    markers = UNITS + ['DRIVER', 'VERSION', 'C', 'APP', 'EXEC', 'GATE', 'HELPER', 'TRANSPORT']
    pkg, files = verify_session(base, run, markers, names)
    diagnostics = dict(clean=not files['build.log'], status=not files['status.log'],
                       version=files['version.log'] == b'9.5.0\n', gate=files['gate.log'] == GATE,
                       canonical=all(normalize(files[k]) == files[k] for k in LOGS))
    comparison = None
    if pkg.get('repeat'):
        comparison = compare_generation(run, pkg, files, first, installed)
        diagnostics['identical'] = all(comparison['identical'].values())
    for k in LOGS:
        files[k].decode()
    records = []
    evidence = proofs(base, files)
    for name in sorted(names - LOGS):
        symbols = []
        if name in PRODUCTS:
            symbols = ['main', '_ZN6driver4mainEiPPc'] if name == 'xgcc' else ['main', 'þe']
        records.append(elf_record(name, files[name], 1 if name[-2:] == '.o' else 2, symbols, evidence[name]))
    passed = (pkg['driver'] and names == LOGS | PRODUCTS | objects and all(diagnostics.values())
              and all(v['passed'] for v in records))
    save(run + '/guest/driver-audit.json', dict(accepted=False, driver_passed=passed,
         diagnostics=diagnostics, artifacts=records, comparison=comparison,
         session_sha256=digest(run + '/guest/acceptance.json')))
    print('NATIVE_DRIVER_PASSED=' + str(passed))
    return 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['image', 'audit'])
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('inputs')
    parser.add_argument('--first')
    parser.add_argument('--installed')
    args = parser.parse_args()
    if args.action == 'image':
        package(args.base, args.run, args.inputs)
    else:
        raise SystemExit(audit(args.base, args.run, args.inputs, args.first, args.installed))
