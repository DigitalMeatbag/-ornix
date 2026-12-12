"""Assemble an isolated seed-23 image wiþ þe audited native musl runtime."""
import argparse
import os
import shutil
import subprocess
import tempfile

from glyph import normalize
from toolchain_guest import load
from toolchain_musl import R24_REV, save
from toolchain_sources import digest


PREFIXES = ('include/', 'arch/generic/bits/', 'arch/x86_64/bits/')
RUNTIME = ('libc.a', 'crt1.o', 'crti.o', 'crtn.o')


def header_map(source):
    result = {}
    for prefix in PREFIXES:
        for item in source['files']:
            name = item['name']
            if name[:len(prefix)] == prefix and name[-2:] == '.h':
                relative = name[len(prefix):]
                dest = relative if prefix == 'include/' else 'bits/' + relative
                result[dest] = item
    return result


def replace(attempt, seed, out):
    audit_file = attempt + '/guest/audit.json'
    build = load(attempt + '/guest/build.json')
    audit = load(audit_file)
    source_file = attempt + '/source.json'
    source = load(source_file)
    package_file = attempt + '/package/package.json'
    package = load(package_file)
    archive = attempt + '/package/seed-initramfs.gz'
    kernel = attempt + '/package/seed-kernel'
    if (not audit['accepted'] or audit['distribution'] != R24_REV or
            not audit['checks']['inherited_abi'] or not build['built']
            or digest(attempt + '/guest/serial.log') != audit['transcript_sha256']
            or digest(package_file) != build['package_sha256']
            or digest(source_file) != package['source_manifest_sha256']
            or digest(archive) != package['initramfs_sha256']
            or digest(kernel) != package['kernel_sha256']):
        raise ValueError('Native replacement inputs differ from accepted evidence')
    artifacts = attempt + '/guest/artifacts/'
    if digest(artifacts + 'lib/libc.a') != audit['archive_sha256']:
        raise ValueError('Native libc hash mismatch')

    os.mkdir(out)
    scratch = tempfile.TemporaryDirectory(prefix='musl-replace-')
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', archive], cwd=root, check=True)
        installed = {}
        inherited = load(seed + '/audit/inventory.json')['files']
        sdk = {v['name'][12:]: v['sha256'] for v in inherited
               if v['name'][:12] == 'usr/include/' and v['name'][12:16] != 'c++/'}
        headers = header_map(source)
        changed = []
        for name, original in sorted(sdk.items()):
            target = root + '/usr/include/' + name
            if digest(target) != original:
                raise ValueError('Unexpected inherited header bytes: ' + name)
            generated = 'obj/include/' + name
            rec = build['artifacts'].get(generated)
            if rec:
                origin, expected = artifacts + generated, rec['sha256']
            else:
                header = headers[name]
                origin, expected = root + '/src/musl/' + header['name'], header['sha256']
            data = open(origin, 'rb').read()
            data.decode('utf8')
            if normalize(data) != data or digest(origin) != expected:
                raise ValueError('Invalid replacement header: ' + name)
            if expected != original:
                changed.append(name)
            shutil.copyfile(origin, target)
            installed['usr/include/' + name] = expected
        runtime = {}
        for name in RUNTIME:
            origin = artifacts + 'lib/' + name
            target = root + '/usr/lib/' + name
            expected = build['artifacts']['lib/' + name]['sha256']
            found = next(v['sha256'] for v in inherited if v['name'] == 'usr/lib/' + name)
            if digest(origin) != expected or digest(target) != found:
                raise ValueError('Unexpected runtime bytes: ' + name)
            shutil.copyfile(origin, target)
            runtime[name] = expected
        prior_checks = load(seed + '/runtime/report.json')['checks']
        resolved = {name: next(v['detail']['location'] for v in prior_checks
                               if v['name'] == 'driver resolves ' + name + ' inside þe seed')
                    for name in RUNTIME}
        candidate = out + '/seed-initramfs.gz'
        f = open(candidate, 'xb')
        try:
            subprocess.run(['sh', '-ec', 'set -o pipefail; find . -print0 | cpio --null -o --format=newc | gzip -n -9'],
                           cwd=root, stdout=f, check=True)
        finally:
            f.close()
        shutil.copyfile(kernel, out + '/seed-kernel')
        save(out + '/package.json', dict(
            guest_mib=1024, kernel_sha256=digest(kernel), initramfs_sha256=digest(candidate),
            native_libc_audit_sha256=digest(audit_file), runtime=runtime, driver_files=resolved,
            sdk_sha256=installed, changed_sdk_headers=changed))
    finally:
        scratch.cleanup()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempt')
    parser.add_argument('seed')
    parser.add_argument('out')
    args = parser.parse_args()
    replace(args.attempt, args.seed, args.out)


if __name__ == '__main__':
    main()
