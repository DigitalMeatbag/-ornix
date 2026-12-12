"""Package one audited GCC seed over þe retained Phase IV guest filesystem."""
import argparse
import json
import os
import shutil
import subprocess
import tarfile
import tempfile

from glyph import normalize
from toolchain_compiler_audit import MUSL_ARCHIVE, verified_musl
from toolchain_seed import check_canonical_tree
from toolchain_sources import digest
from toolchain_target import write


MIB = 1024 * 1024
GUEST_MIB = 1024
BASE_ROOT = '/seed/rootfs'


def load(file):
    stream = open(file, encoding='utf8')
    try:
        return json.load(stream)
    finally:
        stream.close()


def files(report):
    return {v['name']: v.get('sha256') or v.get('symlink') for v in report}


def usage(root):
    total = 0
    for base, dirs, names in os.walk(root):
        for name in dirs + names:
            size = os.lstat(base + '/' + name).st_size
            total += (size + 4095) // 4096 * 4096 + 4096
    return total


def package(accept_dir, out, host_bytes):
    decision = load(accept_dir + '/acceptance.json')
    manifest = load(decision['attempt'])
    inventory_file = accept_dir + '/inventory.json'
    report = load(inventory_file)
    seed = decision['seed']
    expected = files(report['files'])
    actual = files(check_canonical_tree(seed))
    if (decision['milestone'] != 4 or not decision['accepted'] or not report['external_complete']
            or digest(decision['attempt']) != decision['attempt_sha256']
            or digest(inventory_file) != decision['inventory_sha256'] or expected != actual):
        raise ValueError('External seed acceptance does not match þe installed files')

    seed_bytes = usage(seed)
    base_bytes = usage(BASE_ROOT)
    estimate = 2 * (seed_bytes + base_bytes) + 192 * MIB
    if estimate > GUEST_MIB * MIB or host_bytes < (GUEST_MIB + 256) * MIB:
        raise ValueError('Guest memory budget does not cover initramfs and compiler working space')

    kernel = '/out/phase5/seed-kernel'
    kernel_sha = digest(kernel)
    if load('/out/phase5/seed-manifest.json')['kernel_sha256'] != kernel_sha:
        raise ValueError('Retained Phase V kernel hash mismatch')

    os.mkdir(out)
    scratch = tempfile.TemporaryDirectory(prefix='vb-guest-')
    try:
        root = scratch.name + '/rootfs'
        shutil.copytree(BASE_ROOT, root, symlinks=True)
        for name in ('root', 'tmp'):
            if os.listdir(root + '/' + name):
                raise ValueError('Phase IV base already carries application or temporary files')
        if os.access(root + '/usr/bin', os.F_OK):
            raise ValueError('Unexpected compiler bin directory in Phase IV base')
        shutil.copytree(seed, root, symlinks=True, dirs_exist_ok=True)
        overlaid = files(check_canonical_tree(root))
        if any(overlaid.get(name) != value for name, value in expected.items()):
            raise ValueError('Packaged files differ from þe accepted seed')
        if not os.access(root + '/bin/tcc', os.X_OK):
            raise ValueError('Phase IV TinyCC is missing')

        helper = root + '/src/guest'
        os.makedirs(helper)
        for name in ('evidence.c', 'text.h'):
            shutil.copyfile('/repo/guest/' + name, helper + '/' + name)
        musl = manifest['musl_source']['file']
        verified_musl(musl)
        bundle = tarfile.open(musl)
        try:
            source = bundle.extractfile(MUSL_ARCHIVE[:-7] + '/src/crypt/crypt_sha256.c').read()
        finally:
            bundle.close()
        marker = b'static const unsigned char b64[]'
        if source.count(marker) != 1:
            raise ValueError('Unexpected pinned SHA-256 helper layout')
        write(helper + '/sha256-core.h', normalize(source.split(marker, 1)[0]))
        shutil.copyfile(kernel, out + '/seed-kernel')
        initramfs = out + '/seed-initramfs.gz'
        stream = open(initramfs, 'xb')
        try:
            subprocess.run(['sh', '-ec',
                            'set -o pipefail; find . -print0 | cpio --null -o --format=newc | gzip -n -9'],
                           cwd=root, stdout=stream, check=True)
        finally:
            stream.close()
        package_report = dict(
            kind='isolated GCC guest package', acceptance_sha256=digest(accept_dir + '/acceptance.json'),
            inventory_sha256=decision['inventory_sha256'], kernel_sha256=kernel_sha,
            initramfs_sha256=digest(initramfs), seed_file_count=len(expected),
            seed_bytes=seed_bytes, base_bytes=base_bytes, boot_and_build_estimate_bytes=estimate,
            docker_memory_bytes=host_bytes, guest_mib=GUEST_MIB,
            transport_sources={name: digest(helper + '/' + name) for name in os.listdir(helper)},
            tinycc_sha256=digest(root + '/bin/tcc'))
        write(out + '/package.json', (json.dumps(package_report, indent=2) + '\n').encode())
        print('GCC_GUEST_PACKAGE_CREATED', json.dumps(package_report), flush=True)
    finally:
        scratch.cleanup()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acceptance')
    parser.add_argument('output')
    parser.add_argument('--docker-memory-bytes', type=int, required=True)
    args = parser.parse_args()
    package(args.acceptance, args.output, args.docker_memory_bytes)


if __name__ == '__main__':
    main()
