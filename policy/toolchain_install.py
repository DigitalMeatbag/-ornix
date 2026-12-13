"""Stage audited native tools in a disposable copy of þe accepted libc guest."""
import argparse
import os
import shutil
import subprocess
import tempfile

from bootstrap_evidence import extract_files
from toolchain_as import check_runtime, digest, load, read_bytes, save, sha
from toolchain_closure import FOLDERS
from glyph import normalize


def artifacts(base, folder, label):
    guest = folder + '/guest'
    session = load(guest + '/acceptance.json')
    audit_file = guest + '/' + label + '-audit.json'
    audit = load(audit_file)
    serial = read_bytes(guest + '/serial.log')
    package = load(folder + '/package/package.json')
    runtime = check_runtime(base)['resolved']
    if (session['guest_exit'] or session['package_sha256'] != digest(folder + '/package/package.json')
            or package['resolved'] != runtime or sha(serial) != session['transcript_sha256']
            or digest(guest + '/acceptance.json') != audit['session_sha256']):
        raise ValueError('Changed ' + label + ' session')
    files = extract_files(serial, set(runtime) | set(session['artifacts']))
    expected = dict(session['artifacts'], **runtime)
    if {k: sha(v) for k, v in files.items()} != expected:
        raise ValueError('Unexpected serial bytes')
    records = {item['name']: item for item in audit['artifacts']}
    for name, item in records.items():
        if (not item['passed'] or item['sha256'] != expected[name]
                or digest(guest + '/artifacts/' + name) != expected[name]):
            raise ValueError('Unverified native tool or object ' + name)
    if label == 'driver':
        # A relocatable invocation can fail before cc1 starts. Keep its failed
        # status. Only a fresh installed guest can demonstrate execution.
        if (not {'d%03d.o' % i for i in range(78)} <= set(records) or 'xgcc' not in records
                or files['version.log'] != b'9.5.0\n' or not audit['diagnostics']['canonical']):
            raise ValueError('Missing native driver evidence')
        if not audit['driver_passed'] and (files['status.log'] != b'C\nAPP\nEXEC\nGATE\n'
                or files['gate.log'] or files['build.log'] !=
                b"xgcc: fatal error: cannot execute 'cc1': execvp: No such file or directory\ncompilation terminated.\n"):
            raise ValueError('Unknown driver build or execution failure')
        return {'gcc': files['xgcc']}
    suite = load(folder + '/checks-2/report.json')
    if (not audit['binutils_passed'] or set(records) != set(FOLDERS) or not suite['success']
            or suite['findings'] or suite['operations'] != 390 or suite['recipe_sha256'] !=
            digest(__file__.rsplit('/', 1)[0] + '/toolchain_input_accept.py')
            or suite['tool_sha256'] != {k: expected[k] for k in FOLDERS}):
        raise ValueError('Missing binutils checks')
    return {k: files[k] for k in FOLDERS}


PREFIX = '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/'
INDEX = '1f74696bd343a4d6a19e253b382acdc9ce8f2da17f2e9565704f391910569a25'


COMPANIONS = {'cpp': '/usr/bin/cpp', 'g++': '/usr/bin/g++', 'collect2': PREFIX + 'collect2'}


def companions(base):
    run = base + '/native-companions-2'
    file = run + '/guest/companion-audit.json'
    audit = load(file)
    if (digest(file) != '32a8b557cdc30d552fbfd8600ef27e90055f97b98cc5efce0145d4340e7f587b'
            or not audit['companions_passed'] or not all(audit['checks'].values())
            or digest(run + '/guest/acceptance.json') != audit['session_sha256']):
        raise ValueError('Unverified native companions')
    items = {v['name']: v['sha256'] for v in audit['artifacts'] if v['passed']}
    result = {}
    for name, dest in COMPANIONS.items():
        binary = run + '/guest/artifacts/' + name
        if digest(binary) != items[name]:
            raise ValueError('Changed companion ' + name)
        result[dest] = dict(file=binary, sha256=items[name], audit=digest(file))
    return result


def native_pair(base):
    from toolchain_cc1 import PRIOR, audited_binary, inventory, session
    expected = INDEX
    for number in (12, 11):
        index = base + '/continuation-%d.json' % number
        if digest(index) != expected:
            raise ValueError('Changed continuation')
        files = load(index)['sha256']
        for name, value in files.items():
            if digest(base + '/' + name) != value:
                raise ValueError('Changed evidence ' + name)
        expected = files['continuation-%d.json' % (number - 1)]
    if expected != PRIOR:
        raise ValueError('Broken continuation chain')
    inventory(base)
    pair = {}
    for tool, a, b in [('cc1', '3', '2'), ('cc1plus', '1', '1')]:
        link = base + '/' + tool + '-link-' + a
        probe = base + '/' + tool + '-probe-' + b
        binary, audit = audited_binary(link)
        _, outputs = session(base, link)
        candidate, _ = session(base, probe)
        file = probe + '/guest/probe-audit.json'
        proof = load(file)
        if (sha(outputs[tool]) != digest(binary) or candidate['binary'] != digest(binary)
                or not proof['execution_passed'] or proof['binary'] != digest(binary)
                or proof['link_audit_sha256'] != audit or candidate['link_audit_sha256'] != audit
                or proof['session_sha256'] != digest(probe + '/guest/acceptance.json')
                or proof['commands_sha256'] != digest(probe + '/guest/commands.log')):
            raise ValueError('Unverified frontend ' + tool)
        pair[tool] = dict(file=binary, sha256=digest(binary), link=audit, probe=digest(file))
    return pair


def verify_installed(base, tools, driver, run, pair=None):
    guest = run + '/guest'
    install_files = artifacts(base, tools, 'binutils')
    install_files.update(artifacts(base, driver, 'driver'))
    installed = {'/usr/bin/' + k: sha(v) for k, v in install_files.items()}
    runtime = check_runtime(base)
    pkg = load(run + '/package/package.json')
    if pair:
        targets = {k: PREFIX + k for k in pair}
        if (pkg['native_frontends'] != targets or pkg['pair'] != pair
                or pkg['installation_sha256'] != digest(base + '/native-installed-1/package/package.json')):
            raise ValueError('Changed native pair')
        verified = companions(base)
        if pkg.get('native_companions') != verified:
            raise ValueError('Changed companions')
        installed.update({k: v['sha256'] for k, v in verified.items()})
        installed.update({targets[k]: v['sha256'] for k, v in pair.items()})
    session = load(guest + '/acceptance.json')
    serial = read_bytes(guest + '/serial.log')
    report = load(run + '/probes-1/report.json')
    isolation, = load(guest + '/isolation.json')
    host = isolation['HostConfig']
    if (host['NetworkMode'] != 'none' or isolation['Mounts'] or not host['ReadonlyRootfs']
            or isolation['Image'] != session['runtime_image']
            or isolation['Config']['Labels']['org.glyph.package-sha256'] != session['package_sha256']
            or not session['accepted'] or session['guest_exit'] or session['transcript_sha256'] != sha(serial)
            or session['package_sha256'] != digest(run + '/package/package.json')
            or session['installed_sha256'] != installed or pkg['installed'] != installed
            or session['runtime_sha256'] != runtime['resolved'] or pkg['parent_sha256'] != runtime['package_sha256']
            or pkg['driver_audit_sha256'] != digest(driver + '/guest/driver-audit.json')
            or pkg['binutils_audit_sha256'] != digest(tools + '/guest/binutils-audit.json')
            or pkg['binutils_checks_sha256'] != digest(tools + '/checks-2/report.json')
            or pkg['kernel_sha256'] != runtime['kernel_sha256']
            or digest(run + '/package/seed-kernel') != pkg['kernel_sha256']
            or digest(run + '/package/seed-initramfs.gz') != pkg['initramfs_sha256']):
        raise ValueError('Unexpected installed session')
    expected = {v['name']: v['sha256'] for v in session['artifacts']}
    if set(expected) != {'maþ.o', 'main.o', 'main-cxx.o', 'libprobe.a', 'probe-c', 'probe-cxx', 'compat', 'gate.log'}:
        raise ValueError('Unexpected application artifacts')
    for name, value in expected.items():
        if digest(guest + '/artifacts/' + name) != value:
            raise ValueError('Changed application artifact')
    expected.update(installed)
    expected.update(runtime['resolved'])
    outputs = extract_files(serial, set(expected))
    text = serial.split('Þornix:'.encode(), 1)[1].replace(b'\r', b'')
    text.decode()
    if ({k: sha(v) for k, v in outputs.items()} != expected or normalize(text) != text
            or text.count(b'\nGCC_GUEST_RESOLVE_OK\n') != (4 if pair else 2) or session['serial_seconds'] < 29
            or text.count(b'NATIVE C 42\n') != 6 or text.count(b'NATIVE CXX 42 ') != 6
            or b'\nGCC_GUEST_INSTALLED_OK\n' not in text or b'reboot: Power down' not in text
            or outputs['gate.log'] != b'gcc: error: noncanonical declared text, malformed input, or unsupported mode\n'):
        raise ValueError('Invalid installed tool or application transport')
    if pair:
        for marker in ('CPP', 'TINYCC', 'GATE', 'COMPAT', 'SERIAL', 'C_LINK', 'CXX_LINK'):
            if text.count(('\nGCC_GUEST_' + marker + '_OK\n').encode()) != 1:
                raise ValueError('Missing installed check ' + marker)
    if pair and any(report['compiler_sha256'][name] != installed[target]
                    for name, target in dict(targets, xgcc='/usr/bin/gcc', collect2=PREFIX + 'collect2').items()):
        raise ValueError('Probe compiler mismatch')
    summary = report['summary']
    if not summary['frontend_probes_passed'] or any(
            summary[k + '_passed'] != n or summary[k + '_total'] != n
            for k, n in [('negatives', 59), ('positives', 7), ('diagnostics', 2), ('sdk_headers', 6)]):
        raise ValueError('Incomplete installed probe suite')
    return dict(accepted=False, installed_passed=True, installed=installed, runtime=runtime['resolved'],
                probes=summary, probes_sha256=digest(run + '/probes-1/report.json'),
                session_sha256=digest(guest + '/acceptance.json'), transcript_sha256=sha(serial))


def install(base, tools, driver, run, projections=None, pair=None):
    files = artifacts(base, tools, 'binutils')
    files.update(artifacts(base, driver, 'driver'))
    prior = base + '/native-libc-replace-1'
    source = load(prior + '/package.json')
    inherited = {v['name']: v.get('sha256') for v in load(base + '/seed-23/audit/inventory.json')['files']}
    os.mkdir(run)
    extra = {}
    if pair:
        prior = base + '/native-installed-1/package'
        if verify_installed(base, tools, driver, base + '/native-installed-1') != load(
                base + '/native-installed-1/guest/installed-audit.json'):
            raise ValueError('Changed parent installation')
        extra = dict(pair=pair, native_companions=companions(base), native_frontends={k: PREFIX + k for k in pair},
                     installation_sha256=digest(prior + '/package.json'))
    if projections:
        from toolchain_driver import verify
        units = verify(base + '/seed-23', projections)
        os.mkdir(run + '/inputs')
        manifest = run + '/inputs/projections.json'
        shutil.copyfile(projections + '/projections.json', manifest)
        extra = dict(driver=True, repeat=True, resolved=check_runtime(base)['resolved'],
                     replacement_acceptance_sha256=digest(prior + '/guest/acceptance.json'),
                     projections_sha256=digest(manifest), sources={v['file']: v['sha256'] for v in units})
    out = run + '/package'
    os.mkdir(out)
    scratch = tempfile.TemporaryDirectory()
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', prior + '/seed-initramfs.gz'], cwd=root, check=True)
        installed = {}
        if projections:
            from toolchain_guest import usage
            os.mkdir(root + '/src/repro')
            for name, expected in extra['sources'].items():
                dest = root + '/src/repro/' + name
                shutil.copyfile(projections + '/' + name, dest)
                if digest(dest) != expected:
                    raise ValueError('Changed driver input ' + name)
            estimate = 2 * usage(root) + 256 * 1024 ** 2
            if estimate >= 1024 ** 3:
                raise ValueError('Guest memory budget exceeded')
            extra['boot_and_build_estimate_bytes'] = estimate
        for name, data in files.items():
            file = '/usr/bin/' + name
            target = root + file
            if digest(target) != (sha(data) if pair else inherited[file[1:]]) or not os.access(target, os.X_OK):
                raise ValueError('Unexpected inherited tool ' + name)
            stream = open(target, 'wb')
            try:
                stream.write(data)
            finally:
                stream.close()
            installed[file] = sha(data)
            if digest(target) != installed[file]:
                raise ValueError('Unexpected installed tool ' + name)
        for name in ('as', 'ld'):
            if digest(root + '/usr/x86_64-pc-linux-musl/bin/' + name) != installed['/usr/bin/' + name]:
                raise ValueError('Unexpected target tool ' + name)
        cc1 = '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/cc1'
        if digest(root + cc1) != inherited[cc1[1:]]:
            raise ValueError('Unexpected inherited frontend')
        if pair:
            from toolchain_guest import usage
            replacements = {PREFIX + k: v for k, v in pair.items()}
            replacements.update(extra['native_companions'])
            for dest, item in replacements.items():
                if digest(root + dest) != inherited[dest[1:]]:
                    raise ValueError('Unexpected parent frontend')
                shutil.copyfile(item['file'], root + dest)
                if digest(root + dest) != item['sha256'] or not os.access(root + dest, os.X_OK):
                    raise ValueError('Invalid native frontend')
                installed[dest] = item['sha256']
            estimate = 2 * usage(root) + 256 * 1024 ** 2
            if estimate >= 1024 ** 3:
                raise ValueError('Guest memory budget exceeded')
            extra['boot_and_build_estimate_bytes'] = estimate
        else:
            extra.update(inherited_cc1=cc1, inherited_cc1_sha256=inherited[cc1[1:]])
        target = out + '/seed-initramfs.gz'
        stream = open(target, 'xb')
        try:
            subprocess.run(['sh', '-ec', 'set -o pipefail; find . -print0 | cpio --null -o --format=newc | gzip -n -9'],
                           cwd=root, stdout=stream, check=True)
        finally:
            stream.close()
        shutil.copyfile(prior + '/seed-kernel', out + '/seed-kernel')
        save(out + '/package.json', dict(source, initramfs_sha256=digest(target), installed=installed,
             binutils_audit_sha256=digest(tools + '/guest/binutils-audit.json'),
             binutils_checks_sha256=digest(tools + '/checks-2/report.json'),
             driver_audit_sha256=digest(driver + '/guest/driver-audit.json'),
             parent_sha256=digest(base + '/native-libc-replace-1/package.json'), **extra))
    finally:
        scratch.cleanup()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'tools', 'driver', 'run'):
        parser.add_argument(key)
    parser.add_argument('--repeat', help='Add verified projections for a second native driver build')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--native', action='store_true')
    args = parser.parse_args()
    if args.native and args.repeat:
        parser.error('Choose one installation mode')
    pair = native_pair(args.base) if args.native else None
    if args.audit:
        result = verify_installed(args.base, args.tools, args.driver, args.run, pair)
        save(args.run + '/guest/installed-audit.json', result)
        print('INSTALLED_TOOLS_PASSED=' + str(result['installed_passed']))
        raise SystemExit(2)
    install(args.base, args.tools, args.driver, args.run, args.repeat, pair)
    if pair:
        raise SystemExit(2)
