"""Explicitly canonicalize text input and its filename; refuse binary data."""
import os
import stat
import subprocess
import sys
import tempfile
from glyph import normalize

root = subprocess.check_output(['git', '-c', 'safe.directory=' + os.getcwd(),
                                'rev-parse', '--show-toplevel']).decode().strip()
frozen = set()
for base, dirs, names in os.walk(root + '/control'):
    for leaf in names:
        info = os.stat(base + '/' + leaf)
        frozen.add((info.st_dev, info.st_ino))
for name in sys.argv[1:]:
    info = os.lstat(name)
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('Input must be a regular file')
    if (info.st_dev, info.st_ino) in frozen:
        raise ValueError('Control is frozen')
    f = open(name, 'rb')
    data = f.read()
    f.close()
    if b'\0' in data:
        raise ValueError('Binary input refused')
    data.decode('utf8')
    pieces = name.replace('/', os.sep).rsplit(os.sep, 1)
    parent = pieces[0] + os.sep if len(pieces) == 2 else ''
    dest = parent + os.fsdecode(normalize(os.fsencode(pieces[-1])))
    if dest != name and os.access(dest, os.F_OK):
        raise ValueError('Canonical name collision')
    fd, temp = tempfile.mkstemp(prefix='.glyph-', dir=parent or '.')
    try:
        f = os.fdopen(fd, 'wb')
        f.write(normalize(data))
        f.close()
        os.chmod(temp, stat.S_IMODE(info.st_mode))
        os.replace(temp, dest)
        if dest != name:
            os.unlink(name)
    finally:
        if os.access(temp, os.F_OK):
            os.unlink(temp)
