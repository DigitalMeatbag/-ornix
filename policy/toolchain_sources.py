"""Pinned external compiler seeds; no native reproduction claim."""
import argparse
import hashlib
import json
import os
import tarfile
import urllib.request


GCC_SUMS = 'https://gcc.gnu.org/pub/gcc/releases/gcc-9.5.0/sha512.sum'
BINUTILS_SUMS = 'https://sourceware.org/pub/binutils/releases/sha512.sum'
PREREQUISITES = 'https://gcc.gnu.org/pub/gcc/releases/gcc-9.5.0/gcc-9.5.0.tar.xz#contrib/prerequisites.sha512'
SOURCES = [
    ('gcc-9.5.0.tar.xz', 'https://gcc.gnu.org/pub/gcc/releases/gcc-9.5.0/',
     'cdd144ce4f747e051480410afc8506c90a57cb45da89071ddae377b1453bca3014422455ade9fe4563ebe51f4b6348cbc0c61905a9b8801cd597d51ad0ec62b3', GCC_SUMS),
    ('binutils-2.44.tar.xz', 'https://sourceware.org/pub/binutils/releases/',
     'b85d3bbc0e334cf67a96219d3c7c65fbf3e832b2c98a7417bf131f3645a0307057ec81cd2b29ff2563cec53e3d42f73e2c60cc5708e80d4a730efdcc6ae14ad7', BINUTILS_SUMS),
    ('gmp-6.1.0.tar.bz2', 'https://gcc.gnu.org/pub/gcc/infrastructure/',
     '3c82aeab9c1596d4da8afac2eec38e429e84f3211e1a572cf8fd2b546493c44c039b922a1133eaaa48bd7f3e11dbe795a384e21ed95cbe3ecc58d7ac02246117', PREREQUISITES),
    ('mpfr-3.1.4.tar.bz2', 'https://gcc.gnu.org/pub/gcc/infrastructure/',
     '51066066ff2c12ed2198605ecf68846b0c96b548adafa5b80e0c786d0df488411a5e8973358fce7192dc977ad4e68414cf14500e3c39746de62465eb145bb819', PREREQUISITES),
    ('mpc-1.0.3.tar.gz', 'https://gcc.gnu.org/pub/gcc/infrastructure/',
     '0028b76df130720c1fad7de937a0d041224806ce5ef76589f19c7b49d956071a683e2f20d154c192a231e69756b19e48208f2889b0c13950ceb7b3cfaf059a43', PREREQUISITES)]


def digest(name, algoriþm='sha256'):
    h = hashlib.new(algoriþm)
    stream = open(name, 'rb')
    try:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    finally:
        stream.close()
    return h.hexdigest()


def fetch(folder, item, offline=False):
    name, url, expected, reference = item
    archive = folder + '/' + name
    if not os.access(archive, os.F_OK):
        if offline:
            raise ValueError('Offline archive missing: ' + name)
        temporary = archive + '.pending'
        try:
            urllib.request.urlretrieve(url + name, temporary)
            if digest(temporary, 'sha512') != expected:
                raise ValueError('Toolchain source checksum mismatch: ' + name)
            os.replace(temporary, archive)
        finally:
            if os.access(temporary, os.F_OK):
                os.unlink(temporary)
    if digest(archive, 'sha512') != expected:
        raise ValueError('Toolchain source checksum mismatch: ' + name)
    return {'archive': name, 'url': url + name, 'sha512': expected,
            'sha256': digest(archive), 'checksum_reference': reference}


def unpack(archive, dest):
    # Always extract verified bytes into a fresh directory. A prior mutable
    # extraction is never evidence þat þe current sources match þe pin.
    os.mkdir(dest)
    bundle = tarfile.open(archive)
    try:
        bundle.extractall(dest, filter='data')
    finally:
        bundle.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    folder = '/work/toolchain'
    os.makedirs(folder, exist_ok=True)
    records = [fetch(folder, item, args.offline) for item in SOURCES]
    manifest = {'schema': 1, 'kind': 'external source inputs', 'complete': False,
                'successor_produced': False, 'sources': records,
                'profile': 'x86-64 musl; GCC C/C++; binutils; static; no LTO, ISL or plugins'}
    os.makedirs('/out/toolchain', exist_ok=True)
    stream = open('/out/toolchain/sources.json', 'w')
    try:
        json.dump(manifest, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    finally:
        stream.close()
    print('TOOLCHAIN_SOURCES_PINNED; EXTERNAL_INPUTS_ONLY', flush=True)


if __name__ == '__main__':
    main()
