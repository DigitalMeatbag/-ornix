"""Prepare pinned musl source and a separate native build guest from seed-23."""
import argparse
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile

from bootstrap_port import source
from glyph import normalize
from names import unique_names
from toolchain_compiler_audit import MUSL_ARCHIVE, verified_musl
from toolchain_guest import load, usage
from toolchain_sources import digest, unpack
from toolchain_target import write


PREFIX = MUSL_ARCHIVE[:-7] + '/'
CONFIG = b'''ARCH = x86_64
CC = /usr/bin/gcc
AR = /usr/bin/ar
RANLIB = /usr/bin/ranlib
CFLAGS_AUTO = -O2 -g0 -fno-jump-tables -fno-stack-protector -fno-tree-loop-distribute-patterns -fno-unwind-tables -fno-asynchronous-unwind-tables -Wa,--noexecstack
CFLAGS_NOSSP = -fno-stack-protector
'''
GUEST_FILES = ('musl-native.sh', 'musl-headers.c', 'musl-probe.c', 'musl-probe.cc')
HEADERS = ('obj/include/bits/alltypes.h', 'obj/include/bits/syscall.h')
STARTUP = tuple('lib/' + v + '.o' for v in ('crt1', 'crti', 'crtn', 'Scrt1', 'rcrt1'))
ARTIFACTS = HEADERS + STARTUP + (
    'lib/libc.a', 'build.log', 'probe', 'probe.o', 'probe-cxx', 'probe-cxx.o', 'missing-libc.log')
HEADER_MARK = re.compile(rb'(?:^|\n)(?:' + 'þornix:'.encode() + rb'[^\n]*# )?MUSL_HEADERS_BUILT\n')
PROBE_MARKS = tuple(v.encode() for v in ('Þornix native libc 42\n', 'Þornix native libc C++ 42\n'))
R24_MARK = 'MUSL_R24_ABI_OK'
R24_REV = 'fd05fc094264bce4fb76efc6c7f61ba4abfcb609'
R24_PIN = 'f0002dae236af650ce9003f3c10176a98e8e88e7f2247f43fecef49ab3e4be0d'
R24_URL = 'https://gitlab.alpinelinux.org/alpine/aports/-/raw/' + R24_REV + '/main/musl/'


def selected(name):
    return (name in ('Makefile', 'VERSION', 'COPYRIGHT', 'tools/version.sh', 'tools/mkalltypes.sed')
            or name.rsplit('.', 1)[-1] in ('c', 'h', 's', 'S', 'in', 'mak'))


def stage_source(archive, dest, distribution=None):
    verified_musl(archive)
    if distribution:
        return stage_r24(archive, dest, distribution)
    bundle = tarfile.open(archive)
    try:
        entries = {}
        for entry in bundle:
            name = entry.name
            if name == PREFIX[:-1]:
                continue
            if name[:len(PREFIX)] != PREFIX or any(v in ('', '.', '..') for v in name[len(PREFIX):].split('/')):
                raise ValueError('Unexpected pinned source name: ' + name)
            if not entry.isreg() or not selected(name[len(PREFIX):]):
                continue
            if name in entries:
                raise ValueError('Duplicate pinned source name: ' + name)
            entries[name] = entry
        unique_names((v.encode() for v in entries), 'musl source names')
        records = []
        for name, entry in sorted(entries.items()):
            relative = normalize(name[len(PREFIX):].encode()).decode()
            file = dest + '/' + relative
            write(file, source(bundle.extractfile(entry).read(), name[-2:] in ('.c', '.h')))
            records.append(dict(name=relative, sha256=digest(file)))
        return records
    finally:
        bundle.close()


def r24_inputs(folder):
    build = folder + '/APKBUILD'
    if digest(build) != R24_PIN:
        raise ValueError('Alpine musl APKBUILD differs from þe recorded revision')
    recipe = open(build, 'rb').read()
    patches = re.findall(rb'^\s*([0-9a-f]{128})  ([A-Za-z0-9_.-]+\.patch)$', recipe, re.M)
    if len(patches) != 18:
        raise ValueError('Unexpected Alpine musl patch inventory')
    records = []
    for expected, name in patches:
        file = folder + '/' + name.decode()
        if digest(file, 'sha512') != expected.decode():
            raise ValueError('Alpine musl patch checksum mismatch: ' + name.decode())
        records.append(dict(name=name.decode(), sha512=expected.decode()))
    return dict(revision=R24_REV, recipe=R24_URL + 'APKBUILD', recipe_sha256=R24_PIN, patches=records,
                cache=folder)


def stage_r24(archive, dest, distribution):
    info = r24_inputs(distribution)
    scratch = tempfile.TemporaryDirectory(prefix='musl-r24-')
    try:
        unpack(archive, scratch.name + '/input')
        tree = scratch.name + '/input/' + PREFIX[:-1]
        for entry in info['patches']:
            subprocess.run(['git', 'apply', '--whitespace=nowarn', distribution + '/' + entry['name']],
                           cwd=tree, check=True)
        # Match þe x86-64 assembly selection in þe pinned APKBUILD.
        for name in ('memcpy', 'memmove'):
            os.unlink(tree + '/src/string/x86_64/' + name + '.s')
        inputs = []
        for base, dirs, files in os.walk(tree):
            for name in files:
                relative = (base + '/' + name)[len(tree) + 1:]
                if selected(relative):
                    inputs.append(relative)
        unique_names((v.encode() for v in inputs), 'Alpine musl source names')
        records = []
        for name in sorted(inputs):
            relative = normalize(name.encode()).decode()
            file = dest + '/' + relative
            raw = open(tree + '/' + name, 'rb').read()
            write(file, source(raw, name[-2:] in ('.c', '.h')))
            records.append(dict(name=relative, sha256=digest(file)))
        return records
    finally:
        scratch.cleanup()


def reference_headers(tree, dest):
    bits = tree + '/arch/x86_64/bits/'
    write(dest + '/alltypes.h', subprocess.check_output(
        ['sed', '-f', tree + '/tools/mkalltypes.sed', bits + 'alltypes.h.in', tree + '/include/alltypes.h.in']))
    calls = open(bits + 'syscall.h.in', 'rb').read()
    write(dest + '/syscall.h', calls + subprocess.check_output(['sed', '-n', 's/__NR_/SYS_/p'], input=calls))
    return {v: digest(dest + '/' + v) for v in ('alltypes.h', 'syscall.h')}


def phase5_make(dest):
    phase5 = '/out/phase5/'
    record = load(phase5 + 'provenance.json')
    file = phase5 + 'audited/make-native'
    actual = digest(file)
    expected = next(v for v in record['outputs'] if v['name'] == 'make-native')
    checked = next(v for v in record['actual_artifact_audit'] if v['name'] == 'make-native')
    if (expected['sha256'] != actual or expected['execution'] != 'Þornix guest'
            or checked['sha256'] != actual or checked['actual_symbols'] != 'canonical'
            or checked['actual_string_tables'] != 'canonical' or checked['writable_data_candidates']
            or checked['read_only_data'] != 'no forbidden pairs'):
        raise ValueError('Retained native make differs from its audited bytes')
    shutil.copyfile(file, dest)
    os.chmod(dest, 0o755)
    return actual


def overlay(out, base, seed, make, records, memory, distribution=None):
    root = base + '/rootfs'
    os.mkdir(root)
    archive = seed + '/guest/package/seed-initramfs.gz'
    kernel = seed + '/guest/package/seed-kernel'
    metadata = load(seed + '/guest/package/package.json')
    native = load(seed + '/guest/native-4/acceptance.json')
    if (not native['accepted'] or digest(archive) != metadata['initramfs_sha256']
            or digest(kernel) != metadata['kernel_sha256']
            or digest(seed + '/guest/package/package.json') != native['package_sha256']):
        raise ValueError('GCC base differs from its accepted bytes')
    subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                    'sh', archive], cwd=root, check=True)
    staged = root + '/src/musl'
    shutil.copytree(base + '/musl', staged)
    shutil.copyfile(make, root + '/bin/make-native')
    os.chmod(root + '/bin/make-native', 0o755)
    guest_files = GUEST_FILES + (('musl-compat.c',) if distribution else ())
    for name in guest_files:
        shutil.copyfile('/repo/guest/' + name, root + '/src/guest/' + name)
    write(root + '/src/guest/musl-config.mak', CONFIG)
    before = usage(root)
    estimate = 2 * before + 256 * 1024 ** 2
    if estimate >= 1024 ** 3 or memory < 1280 * 1024 ** 2:
        raise ValueError('Native libc experiment exceeds its 1 GiB guest budget')
    out += '/package'
    os.mkdir(out)
    shutil.copyfile(kernel, out + '/seed-kernel')
    dest = out + '/seed-initramfs.gz'
    f = open(dest, 'xb')
    try:
        subprocess.run(['sh', '-ec', 'set -o pipefail; find . -print0 | cpio --null -o --format=newc | gzip -n -9'],
                       cwd=root, stdout=f, check=True)
    finally:
        f.close()
    record = dict(base_acceptance_sha256=digest(seed + '/guest/native-4/acceptance.json'),
                  base_image=native['runtime_image'], kernel_sha256=digest(kernel), initramfs_sha256=digest(dest),
                  make_sha256=digest(make), source_files=len(records), source_manifest_sha256=digest(out + '/../source.json'),
                  guest_mib=1024,
                  boot_and_build_estimate_bytes=estimate)
    if distribution:
        record['distribution'] = R24_REV
    for name in guest_files + ('musl-config.mak',):
        record.setdefault('recipe_sha256', {})[name] = digest(root + '/src/guest/' + name)
    save(out + '/package.json', record)


def save(file, payload):
    write(file, (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed')
    parser.add_argument('out')
    parser.add_argument('--docker-memory-bytes', type=int, required=True)
    parser.add_argument('--r24', help='directory containing þe pinned Alpine recipe and verified patch inputs')
    args = parser.parse_args()
    seed = args.seed
    out = args.out
    if not load(seed + '/audit/acceptance.json')['accepted']:
        raise ValueError('External seed acceptance is required')
    archive = load(seed + '/attempt.json')['musl_source']['file']
    os.mkdir(out)
    work = tempfile.TemporaryDirectory(prefix='native-libc-')
    try:
        records = stage_source(archive, work.name + '/musl', args.r24)
        make = work.name + '/make-native'
        phase5_make(make)
        report = dict(pinned_source=verified_musl(archive), files=records,
                      reference_headers=reference_headers(work.name + '/musl', out + '/reference'))
        if args.r24:
            report['distribution'] = r24_inputs(args.r24)
        save(out + '/source.json', report)
        overlay(out, work.name, seed, make, records, args.docker_memory_bytes, args.r24)
    finally:
        work.cleanup()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
