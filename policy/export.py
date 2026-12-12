"""Export a canonical kernel source view; host build grammar stays private."""
import io
import os
import tarfile
from glyph import normalize
from names import unique_names

root = '/work/linux-6.18.67'
seen = set()
count = 0
bundle_name = '/out/þornix-source.tar.gz'
bundle = tarfile.open(bundle_name, 'w:gz')
try:
    for base, dirs, names in os.walk(root):
        dirs.sort()
        unique_names([os.fsencode(v) for v in dirs + names], base)
        for name in sorted(names):
            src = base + '/' + name
            relative = src[len(root) + 1:]
            dest = 'þornix-6.18.67/' + normalize(os.fsencode(relative)).decode('utf8', 'surrogateescape')
            if dest in seen:
                raise ValueError('Canonical source name collision: ' + dest)
            seen.add(dest)
            info = bundle.gettarinfo(src, arcname=dest)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ''
            if info.issym():
                info.linkname = normalize(os.fsencode(info.linkname)).decode('utf8', 'surrogateescape')
                bundle.addfile(info)
            elif info.isfile():
                f = open(src, 'rb')
                data = f.read()
                f.close()
                if b'\0' not in data:
                    data = normalize(data)
                info.size = len(data)
                bundle.addfile(info, io.BytesIO(data))
            else:
                bundle.addfile(info)
            count += 1
finally:
    bundle.close()
print('CANONICAL_SOURCE_OK', count, 'files')
