"""Audit one fresh external GCC seed before any guest packaging."""
import argparse
import json
import os
import subprocess
import sys

from glyph import normalize
from toolchain_inventory import GCC_LIB, LIBEXEC, inventory
from toolchain_seed import BINUTILS, DERIVED_LIBC, PHASE4_LIBC, STAGES
from toolchain_seed_scan import inspect
from toolchain_sources import digest
from toolchain_target import write


DRIVERS = {'xgcc': 'usr/bin/gcc', 'xg++': 'usr/bin/g++', 'cpp': 'usr/bin/cpp',
           **{v: LIBEXEC + v for v in ('cc1', 'cc1plus', 'collect2')}}


def read(file):
    stream = open(file, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


def save(file, value):
    write(file, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def load(file):
    return json.loads(read(file))


def hashes(tree, names):
    return {name: digest(tree + '/' + relative) for name, relative in names.items()}


def manifest_files(report):
    return {v['name']: v.get('sha256') or v.get('symlink') for v in report['files']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempt')
    parser.add_argument('output')
    parser.add_argument('--build-container', required=True, help='final Docker inspection for þe build')
    args = parser.parse_args()
    manifest = load(args.attempt)
    out = args.output.rstrip('/')
    os.mkdir(out)
    seed = manifest['attempt_directory'] + '/seed'
    musl = manifest['musl_source']['file']
    shipped_libc = seed + '/usr/lib/libc.a'
    binutils = seed + '/usr/bin'
    tools = hashes(seed, {v: 'usr/bin/' + v for v in BINUTILS})
    compilers = hashes(seed, DRIVERS)

    checks = {}
    statuses = {}
    build = load(args.build_container)[0]
    mounts = {v['Destination']: v for v in build['Mounts']}
    phase4_volume = read('/out/phase4-volume.txt').decode('utf-8-sig').strip()
    checks['offline build and read-only Phase IV volume'] = (
        build['HostConfig']['NetworkMode'] == 'none'
        and build['State']['Status'] == 'exited' and build['State']['ExitCode'] == 0
        and mounts['/seed']['Name'] == phase4_volume and not mounts['/seed']['RW']
        and mounts['/work']['Name'] == 'glyph-toolchain-work' and not mounts['/repo']['RW'])

    def start(name, script, *argv):
        stream = open(out + '/' + name + '.log', 'wb')
        try:
            command = [sys.executable, __file__.rsplit('/', 1)[0] + '/' + script, *argv]
            return subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        finally:
            stream.close()

    def finish(name, process):
        statuses[name] = process.wait()
        print(name, statuses[name], flush=True)

    audit = out + '/compiler/audit.json'
    maps = out + '/maps'
    binary_audit = out + '/binutils/audit.json'
    libc_audit = out + '/libc/shipped-audit.json'
    scan_file = out + '/scan.json'
    reports = {
        'compiler': ('toolchain_compiler_audit.py', '--attempt-record', args.attempt, '--output',
                     out + '/compiler', '--relink', maps, '--musl', musl),
        'frontend': ('toolchain_compiler_probes.py', '--attempt', args.attempt,
                     '--seed', seed, '--output', out + '/frontend'),
        'libc': ('toolchain_libc_audit.py', '--archive', shipped_libc, '--musl', musl,
                 '--output', out + '/libc', '--shipped-only'),
        'binutils': ('toolchain_tool_audit.py', '--record', manifest['binutils_record'],
                     '--artifacts', binutils, '--output', out + '/binutils'),
        'binutils-input': ('toolchain_input_accept.py', '--tools', binutils, '--libc', shipped_libc,
                           '--strip-tools', manifest['strip_objcopy'].rsplit('/', 1)[0],
                           '--output', out + '/binutils-input'),
    }
    jobs = {k: start(k, *v) for k, v in reports.items()}
    for name, process in jobs.items():
        finish(name, process)
    library = out + '/library.json'
    if os.access(audit, os.R_OK) and os.access(maps + '/relink.json', os.R_OK):
        finish('library', start('library', 'toolchain_library_audit.py', '--attempt-record',
                               args.attempt, '--maps', maps, '--compiler-audit', audit,
                               '--output', library))
    proof_files = [p for p in (audit, binary_audit, libc_audit) if os.access(p, os.R_OK)]
    finish('scan', start('scan', 'toolchain_seed_scan.py', seed, scan_file, *proof_files))
    scan = load(scan_file) if os.access(scan_file, os.R_OK) else {}

    reports = {k: load(p) if os.access(p, os.R_OK) else {} for k, p in (
        ('compiler', audit), ('libc', libc_audit), ('binutils', binary_audit), ('library', library),
        ('frontend', out + '/frontend/report.json'), ('binutils-input', out + '/binutils-input/report.json'))}
    outputs = lambda report: {v['name']: v['sha256'] for v in report.get('outputs', [])}
    manifest_sha = digest(args.attempt)
    checks['fresh enforced recipe'] = (
        manifest['complete_recipe'] and manifest['fresh_from_source'] and manifest['input_enforcement']
        and manifest['binutils']['official'] and set(manifest['stages']) == set(STAGES)
        and all(v == 'complete' for v in manifest['stages'].values())
        and manifest['relink']['second_pass'] == compilers)
    checks['compiler and driver audit'] = (
        reports['compiler'].get('complete', False) and outputs(reports['compiler']) == compilers
        and reports['compiler']['relink']['attempt_record_sha256'] == manifest_sha)
    checks['linked library audit'] = (
        reports['library'].get('complete', False) and reports['library']['executables'] == compilers)
    libc_hash = digest(shipped_libc)
    derivation = manifest['libc']['derivation']
    checks['libc derivation and audit'] = (
        reports['libc'].get('complete', False)
        and reports['libc']['archive_sha256'] == libc_hash == DERIVED_LIBC == derivation['derived_sha256']
        and derivation['original_sha256'] == PHASE4_LIBC and not derivation['unsupported']
        and reports['libc']['musl'] == manifest['musl_source'])
    checks['binutils tool audit'] = (
        reports['binutils'].get('complete', False) and outputs(reports['binutils']) == tools
        and reports['binutils']['record_sha256'] == manifest['binutils']['build_record_sha256'])
    binprobe = reports['binutils-input']
    checks['binutils input and output checks'] = (
        binprobe.get('success', False) and binprobe['operations'] == len(binprobe['records']) == 390
        and not binprobe['findings'] and binprobe['tool_sha256'] == tools and binprobe['libc_sha256'] == libc_hash
        and all(v['derived_sha256'] == digest(seed + '/usr/lib/' + name)
                for name, v in binprobe['startup'].items()) and len(binprobe['startup']) == 3)
    frontend = reports['frontend']
    assembled = frontend.get('assembled_outputs', [])
    checks['frontend input, diagnostics and output checks'] = (
        frontend.get('attempt_manifest_sha256') == manifest_sha and frontend.get('seed_tree') == str(seed)
        and frontend.get('noncanonical_source_rejected')
        and frontend['compiler_sha256'] == {k: compilers[k] for k in ('xgcc', 'cc1', 'cc1plus', 'collect2')}
        and frontend['summary']['frontend_probes_passed'] and len(assembled) == 3
        and all(v['status'] == 0 and not v['diagnostics_hex'] and v['canonical_metadata']
                and not v['candidates'] and digest(out + '/frontend/' + v['name'] + '.o') == v['sha256']
                for v in assembled)
        and any(v.get('kernel_model_sign_extended_relocation') and v.get('stack_adjustment_present')
                for v in assembled)
        and all(len(frontend[key]) == count and all(v['passed'] for v in frontend[key]) for key, count in (
            ('boundary_negatives', 59), ('boundary_positives', 7), ('diagnostic_probes', 2),
            ('sdk_header_probes', 6))))
    runtime = load(manifest['runtime']['report'])
    runtime_out = manifest['runtime']['report'].rsplit('/', 1)[0]
    runtime_files = [inspect(v, read(runtime_out + '/' + v), {})
                     for v in ('hello-c', 'hello-cxx', 'hello-cxx-2', 'kernel.o')]
    assembly = read(runtime_out + '/kernel.s')
    libnames = {v: 'usr/lib/' + v for v in ('libc.a', 'crt1.o', 'crti.o', 'crtn.o',
                                            'libstdc++.a', 'libsupc++.a', 'libm.a')}
    libnames.update({v: GCC_LIB + v for v in ('crtbeginT.o', 'crtend.o', 'libgcc.a')})
    checks['runtime outputs and seed inputs'] = (
        runtime['passed'] and len(runtime['checks']) == 46 and all(v['passed'] for v in runtime['checks'])
        and runtime['seed'] == str(seed) and runtime['seed_file_hashes'] == hashes(seed, libnames)
        and digest(manifest['runtime']['report']) == manifest['runtime']['sha256']
        and assembly and normalize(assembly) == assembly and all(v['passed'] for v in runtime_files))
    save(out + '/runtime-outputs.json', runtime_files)
    report = inventory(str(seed), manifest, scan=scan)
    save(out + '/inventory.json', report)
    initial = manifest['inventory']['file']
    checks['whole-seed scan and inventory'] = (
        scan.get('tree') == str(seed) and scan.get('scanned', 0) > 0 and scan['failed'] == 0
        and len(proof_files) == 3 and report['external_complete']
        and digest(initial) == manifest['inventory']['sha256']
        and manifest_files(load(initial)) == manifest_files(report))
    checks = {k: bool(v) for k, v in checks.items()}
    complete = all(checks.values()) and len(statuses) == 7 and all(v == 0 for v in statuses.values())
    evidence = dict(kind='external GCC seed acceptance', milestone=4, accepted=complete,
                    attempt=str(args.attempt), attempt_sha256=manifest_sha, seed=str(seed),
                    build_container_sha256=digest(args.build_container),
                    inventory_sha256=digest(out + '/inventory.json'), checks=checks, statuses=statuses)
    save(out + '/acceptance.json', evidence)
    failed = [k for k, v in checks.items() if not v]
    print('EXTERNAL_SEED_ACCEPTED=' + str(complete), 'FAILED_CHECKS', failed, flush=True)
    return 0 if complete else 2


if __name__ == '__main__':
    raise SystemExit(main())
