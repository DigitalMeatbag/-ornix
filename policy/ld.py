"""Apply canonical kernel symbols and sections in linker scripts."""
import os
import subprocess
import sys
import tempfile
from glyph import normalize
from link import canonical_link

args = sys.argv[1:]
args = ['--defsym=' + canonical_link(os.fsencode(v[9:])).decode() if v[:9] == '--defsym=' else v for v in args]
temps = []
try:
    for i in range(len(args)):
        prefix = ''
        name = ''
        if i and args[i - 1] in ('-T', '--script'):
            name = args[i]
        elif args[i][:2] == '-T' and os.access(args[i][2:], os.F_OK):
            prefix, name = '-T', args[i][2:]
        elif args[i][:9] == '--script=':
            prefix, name = '--script=', args[i][9:]
        if name:
            f = open(name, 'rb')
            data = canonical_link(f.read())
            f.close()
            fd, name = tempfile.mkstemp(suffix='.lds')
            os.write(fd, data)
            os.close(fd)
            temps.append(name)
            args[i] = prefix + name
    sys.exit(subprocess.call(['ld'] + args))
finally:
    for name in temps:
        os.unlink(name)
