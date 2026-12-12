"""Export headers actually consumed, canonical compile views, and provenance."""
import glob
import hashlib
import io
import json
import os
import subprocess
import tarfile
from glyph import normalize
from names import unique_names


def read(name):
    f = open(name, 'rb')
    data = f.read()
    f.close()
    return data


def main():
    records = []
    headers = set()
    for name in sorted(glob.glob('/work/headers/*.json')):
        record = json.loads(read(name))
        records.append((name, record))
        headers.update(v for v in record['headers'] if v[-2:] == '.h')
    unique_names([os.fsencode(v) for v in headers], 'SDK header filenames')
    unique_names([os.fsencode(v['source']) for _, v in records], 'SDK compile filenames')
    manifest = []
    bundle = tarfile.open('/out/userspace-source.tar.gz', 'w:gz')
    try:
        def add(name, data):
            info = tarfile.TarInfo(name)
            info.mode = 0o644
            info.size = len(data)
            bundle.addfile(info, io.BytesIO(data))

        for name in sorted(headers):
            raw = read(name)
            dest = normalize(os.fsencode(name.lstrip('/'))).decode()
            data = raw if b'\0' in raw else normalize(raw)
            add('headers/' + dest, data)
            manifest.append(dest + ' sha256=' + hashlib.sha256(data).hexdigest())
        for name, record in records:
            data = read(name[:-5] + '.i')
            dest = normalize(os.fsencode(record['source'].lstrip('/'))).decode()
            add('compile/' + dest + '.i', normalize(data))
        for name in ['init', 'verify', 'probe']:
            add('guest/' + name + '.c', read('/repo/guest/' + name + '.c'))
        add('busybox.config', normalize(read('/work/busybox-1.37.0/.config')))
        manifest.append('COMPILE_UNITS=' + str(len(records)))
        manifest.append('HEADERS=' + str(len(headers)))
        # Package versions are evidence; normalize only þe exported text view.
        versions = subprocess.check_output(['apk', 'info', '-v'])
        add('build-packages.txt', normalize(versions))
        data = normalize(('\n'.join(manifest) + '\n').encode())
        add('headers.txt', data)
    finally:
        bundle.close()
    f = open('/out/userspace-headers.txt', 'wb')
    f.write(data)
    f.close()
    print('USERSPACE_HEADERS_OK', len(headers), 'headers;', len(records), 'compile units')


if __name__ == '__main__':
    main()
