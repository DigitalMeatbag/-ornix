"""Stage recorded compiler source projections for first native rebuild probes."""
import argparse
import os
import shlex
import shutil
import subprocess
import tempfile

from c import canonical_c
from cxx import canonical_cxx
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
from toolchain_generator import host_view, vocabulary
from toolchain_guest import load, usage
from toolchain_musl import save
from toolchain_proof import prove
from toolchain_seed_scan import inspect
from toolchain_sources import SOURCES, digest, fetch
from toolchain_target import elf_programs, write
from toolchain_tool_audit import optab_claims, strip


REBUILD_SYMBOLS = {
    'gas-driver.i': 'main',
    'gas-i386.i': 'md_assemble',
    'gcc-driver.ii': '_ZN6driver4mainEiPPc',
    'gcc-ggc-none.ii': '_Z18ggc_internal_allocmPFvPvEmm',
}


def source_command(text, input_file, obj, adapter):
    candidates = []
    for line in text.replace('\\\n', ' ').splitlines():
        if 'pyþon3 ' not in line or adapter not in line or input_file not in line or '-o ' + obj + ' ' not in line:
            continue
        at = line.index('pyþon3 ')
        tokens = shlex.split(line[at:].split(' &&', 1)[0])
        if (len(tokens) > 2 and tokens[0] == 'pyþon3' and tokens[1].rsplit('/', 1)[-1] == adapter
                and '-c' in tokens and tokens[tokens.index('-o') + 1] == obj and tokens[-1] == input_file):
            candidates.append(tokens[2:])
    if len(candidates) != 1:
        raise ValueError('Expected one recorded compile command for ' + obj)
    args, skip = [], False
    for v in candidates[0][:-1]:
        if skip:
            skip = False
        elif v in ('-o', '-MT', '-MF', '-MQ'):
            skip = True
        elif v not in ('-c', '-MMD', '-MD', '-MP'):
            args.append(v)
    return args


class FixedScratch:
    """A named scratch directory, so line markers are reproducible."""

    def __init__(self, name):
        os.makedirs(name)
        self.name = name

    def cleanup(self):
        shutil.rmtree(self.name)


def project(out, name, cwd, src, command, compiler, root=None, data=None, scratch_name=None, deps=False):
    # Optional: edited source bytes, a fixed scratch name and a dependency list.
    scratch = FixedScratch(scratch_name) if scratch_name else tempfile.TemporaryDirectory(prefix='repro-source-')
    try:
        original = open(src, 'rb').read() if data is None else data
        if data is not None and not root:
            raise ValueError('Edited source bytes need þe projected C++ view')
        pre = scratch.name + '/unit'
        if root:
            names = [native.encode() for _, native in load(root + '/words.json')]
            words = vocabulary(names)
            overlay = root + '/host'
            pre += '.ii'
            projected = scratch.name + '/unit.cc'
            write(projected, host_view(original, words))
            include = ['-I' + overlay, '-iquote', overlay, '-iquote', src.rsplit('/', 1)[0]]
            sdk = root + '/stage/usr/include/c++/9.5.0'
            include += ['-nostdinc++', '-isystem', sdk, '-isystem', sdk + '/x86_64-pc-linux-musl',
                        '-isystem', sdk + '/backward', '-U__GNUC__', '-D__GNUC__=9',
                        '-U__GNUC_MINOR__', '-D__GNUC_MINOR__=5', '-U__GNUC_PATCHLEVEL__', '-D__GNUC_PATCHLEVEL__=0']
        else:
            pre += '.i'
            projected = src
            include = []
        listing = ['-MD', '-MF', scratch.name + '/unit.d'] if deps else []
        subprocess.run([compiler, *include, *command, *listing, '-E', '-o', pre, projected], cwd=cwd, check=True)
        headers = dependency_list(scratch.name + '/unit.d', cwd) if deps else None
        data = open(pre, 'rb').read()
        # Þe external C++ adapter preserves host keyword spellings. Þe
        # native frontend reads canonical source, including its keywords.
        data = normalize(canonical_cxx(data) if root else canonical_c(data))
        data.decode('utf8')
        if normalize(data) != data:
            raise ValueError('Projection remained noncanonical: ' + name)
        filename = name + ('.ii' if root else '.i')
        write(out + '/' + filename, data)
        entry = dict(file=filename, sha256=digest(out + '/' + filename), source=src, source_sha256=digest(src),
                     external_preprocessor=compiler, recorded_flags=command, projection_flags=include)
        if headers is not None:
            entry['dependencies'] = headers
        return entry
    finally:
        scratch.cleanup()


def dependency_list(file, cwd):
    stream = open(file, encoding='utf8')
    try:
        text = stream.read()
    finally:
        stream.close()
    names = text.replace('\\\n', ' ').split(':', 1)[1].split()
    return [v if v[:1] == '/' else cwd + '/' + v for v in names]


def prepare(out, seed, binutils):
    os.mkdir(out)
    logs = seed + '/build.log'
    gcc = load(seed + '/attempt.json')
    bin_record = load(binutils)
    verified = {v[0]: fetch('/work/toolchain', v, offline=True) for v in SOURCES
                if v[0] in ('gcc-9.5.0.tar.xz', 'binutils-2.44.tar.xz')}
    evidence = dict(sources=verified, seed_manifest_sha256=digest(seed + '/attempt.json'),
                    binutils_manifest_sha256=digest(binutils), gcc_transcript_sha256=digest(logs), projections=[])
    root = gcc['attempt_directory']
    work = root + '/build/gcc'
    source = root + '/input/gcc-9.5.0/gcc/'
    commands = open(logs, encoding='utf8').read()
    for name, unit, obj in (('gcc-driver', 'gcc.c', 'gcc.o'),
                            ('gcc-ggc-none', 'ggc-none.c', 'build/ggc-none.o')):
        file = source + unit
        flags = source_command(commands, file, obj, 'toolchain_view_cxx.py')
        evidence['projections'].append(project(out, name, work, file, flags, 'g++', root))
    root = bin_record['attempt_directory']
    work = bin_record['build_directory'] + '/gas'
    source = root + '/input/binutils-2.44/gas/'
    for name, unit, obj in (('gas-driver', 'as.c', 'as.o'), ('gas-i386', 'config/tc-i386.c', 'config/tc-i386.o')):
        file = source + unit
        dry = subprocess.check_output(['make', '-s', '-n', 'V=1', '-W', file, obj], cwd=work).decode()
        write(out + '/' + name + '-recipe.log', dry.encode())
        flags = source_command(dry, file, obj, 'toolchain_cc.py')
        evidence['projections'].append(project(out, name, work, file, flags, 'gcc'))
    save(out + '/projections.json', evidence)


def check_native(root, pkg, passed, frontends):
    if set(pkg['native_frontends']) != {'cc1', 'cc1plus'} or passed['installed_sha256'] != pkg['installed']:
        raise ValueError('Incomplete installation')
    for file, value in pkg['installed'].items():
        if digest(root + file) != value or not os.access(root + file, os.X_OK):
            raise ValueError('Changed native installation')
    for tool, file in pkg['native_frontends'].items():
        if not frontends or frontends[tool][1:] != [pkg['installed'][file]] * 2:
            raise ValueError('Cannot replace native frontend')


def image(inputs, replacement, acceptance, out, frontends=None):
    passed = load(acceptance)
    pkg = load(replacement + '/package.json')
    source = load(inputs + '/projections.json')
    archive = replacement + '/seed-initramfs.gz'
    kernel = replacement + '/seed-kernel'
    if (not passed['accepted'] or not passed.get('runtime_sha256') or
            passed['package_sha256'] != digest(replacement + '/package.json')
            or digest(archive) != pkg['initramfs_sha256'] or digest(kernel) != pkg['kernel_sha256']):
        raise ValueError('Native libc replacement must pass before þe toolchain rebuild probes')
    os.mkdir(out)
    scratch = tempfile.TemporaryDirectory(prefix='toolchain-repro-')
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', archive], cwd=root, check=True)
        if pkg.get('native_frontends'):
            check_native(root, pkg, passed, frontends)
        elif frontends:
            for name in ('cc1', 'cc1plus'):
                target = root + '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/' + name
                source_file, original, expected = frontends[name]
                if digest(target) != original or digest(source_file) != expected:
                    raise ValueError('Unexpected frontend generation')
                shutil.copyfile(source_file, target)
                if digest(target) != expected or not os.access(target, os.X_OK):
                    raise ValueError('Invalid frontend copy')
        os.mkdir(root + '/src/repro')
        names = {}
        for item in source['projections']:
            name = item['file']
            file = inputs + '/' + name
            if digest(file) != item['sha256']:
                raise ValueError('Native rebuild input hash mismatch: ' + name)
            if any(part in ('', '.', '..') for part in name.split('/')):
                raise ValueError('Invalid guest input location')
            if '/' in name:
                os.makedirs(root + '/src/repro/' + name.rsplit('/', 1)[0], exist_ok=True)
            shutil.copyfile(file, root + '/src/repro/' + name)
            names[name] = item['sha256']
        memory = 2 * usage(root) + 256 * 1024 ** 2
        if memory >= 1024 ** 3:
            raise ValueError('Native rebuild probes exceed þe 1 GiB guest budget')
        target = out + '/seed-initramfs.gz'
        f = open(target, 'xb')
        try:
            subprocess.run(['sh', '-ec', 'set -o pipefail; find . -print0 | cpio --null -o --format=newc | gzip -n -9'],
                           cwd=root, stdout=f, check=True)
        finally:
            f.close()
        shutil.copyfile(kernel, out + '/seed-kernel')
        save(out + '/package.json', dict(guest_mib=1024, sources=names, initramfs_sha256=digest(target),
                                         kernel_sha256=pkg['kernel_sha256'],
                                         boot_and_build_estimate_bytes=memory,
                                         projections_sha256=digest(inputs + '/projections.json'),
                                         replacement_acceptance_sha256=digest(acceptance)))
    finally:
        scratch.cleanup()


def audit(run, binutils, output=None):
    guest = run + '/guest'
    evidence = load(guest + '/acceptance.json')
    if (evidence['package_sha256'] != digest(run + '/package/package.json')
            or evidence['transcript_sha256'] != digest(guest + '/serial.log')
            or evidence['guest_exit'] != 0):
        raise ValueError('Native rebuild session differs from retained evidence')
    work = tempfile.TemporaryDirectory(prefix='repro-proof-')
    try:
        claims, _ = optab_claims(load(binutils)['build_directory'], work.name)
    finally:
        work.cleanup()
    records = []
    for unit in evidence['units']:
        if 'artifact' not in unit:
            records.append(unit)
            continue
        name = unit['artifact']['name']
        data = open(guest + '/artifacts/' + name, 'rb').read()
        actual = sha(data)
        if actual != unit['artifact']['sha256']:
            raise ValueError('Native rebuild artifact hash mismatch: ' + name)
        proofs = []
        if name == 'gas-i386.o':
            claim = dict(claims['i386_optab'], kind='member-table', artifact_sha256=actual)
            proofs = [strip(prove(data, candidate, claim, [])) for candidate in data_candidates(data)]
        covered = {v['candidate']['file_offset'] for v in proofs if v['status'] == 'proven'}
        artifact = inspect(name, data, {actual: covered})
        required = REBUILD_SYMBOLS[unit['source']]
        has_symbol = any(v['section'] and v['name'] == required for v in Image(data).symbols)
        relocatable = elf_programs(data)[0] == 1
        records.append(dict(unit, artifact=artifact, candidate_proofs=proofs,
                            expected_symbol=has_symbol, relocatable=relocatable,
                            passed=artifact['passed'] and has_symbol and relocatable
                            and unit['canonical_diagnostics']))
    save(output or guest + '/unit-audit.json', dict(
        accepted=False, units=records, passed_units=sum(v['passed'] for v in records),
        scope='configured source unit recompilation', session_sha256=digest(guest + '/acceptance.json')))
    print('AUDITED_NATIVE_REBUILD_UNITS=' + str(sum(v['passed'] for v in records)) + '/' + str(len(records)))
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    prep = commands.add_parser('prepare')
    prep.add_argument('out')
    prep.add_argument('seed')
    prep.add_argument('binutils')
    pack = commands.add_parser('image')
    pack.add_argument('inputs')
    pack.add_argument('replacement')
    pack.add_argument('acceptance')
    pack.add_argument('out')
    verify = commands.add_parser('audit')
    verify.add_argument('run')
    verify.add_argument('binutils')
    verify.add_argument('--output')
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.out, args.seed, args.binutils)
    elif args.action == 'image':
        image(args.inputs, args.replacement, args.acceptance, args.out)
    else:
        return audit(args.run, args.binutils, args.output)


if __name__ == '__main__':
    raise SystemExit(main())
