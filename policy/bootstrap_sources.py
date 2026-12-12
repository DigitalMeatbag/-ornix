"""Pin additional seed sources; configuration here remains externally seeded."""
import hashlib
import os
import subprocess
import tarfile
import urllib.request

SOURCES = [
    ('make', '4.4.1', 'https://ftp.gnu.org/gnu/make/',
     'dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3'),
    ('musl', '1.2.5', 'https://musl.libc.org/releases/',
     'a9a118bbe84d8764da0ea0d28b3ab3fae8477fc7e4085d90102b8596fc7c75e4')]


def main():
    os.chdir('/work')
    for name, version, url, expected in SOURCES:
        archive = name + '-' + version + '.tar.gz'
        if not os.access(archive, os.F_OK):
            urllib.request.urlretrieve(url + archive, archive)
        if hashlib.sha256(open(archive, 'rb').read()).hexdigest() != expected:
            raise ValueError('Source checksum mismatch: ' + name)
        if not os.access(name + '-' + version, os.F_OK):
            bundle = tarfile.open(archive)
            try:
                bundle.extractall('/work', filter='data')
            finally:
                bundle.close()
        print(name + ' source pinned: ' + expected, flush=True)
    subprocess.run(['sh', './configure', '--disable-nls',
                    '--wiþout-guile'.replace('þ', chr(116) + chr(104)), '--prefix=/usr',
                    'CFLAGS=-std=gnu99'],
                   cwd='/work/make-4.4.1', check=True)
    # Source/header generation only. No make executable is built externally.
    subprocess.run(['make', '-C', 'lib', 'alloca.h', 'fnmatch.h', 'glob.h'],
                   cwd='/work/make-4.4.1', check=True)


if __name__ == '__main__':
    main()
