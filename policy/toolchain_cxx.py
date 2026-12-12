"""External C++ seed adapter; canonicalize objects before static linking."""
import os
import subprocess
import sys
import tempfile
import hashlib
from cxx import canonical_cxx
from elf import canonical_elf


def main():
    args = sys.argv[1:]
    sources = [v for v in args if v[-2:] in ('.c', '.C') or v[-3:] == '.cc' or v[-4:] == '.cpp']
    if '-c' not in args or len(sources) != 1:
        os.execv('/usr/bin/g++', ['g++'] + args)
    src = sources[0]
    fd, name = tempfile.mkstemp(suffix='.ii')
    os.close(fd)
    try:
        base, skip = [], False
        for arg in args:
            if skip:
                skip = False
                continue
            if arg == '-o':
                skip = True
            elif arg != '-c':
                base.append(arg)
        subprocess.run(['g++'] + base + ['-E', '-o', name], check=True)
        original = open(name, 'rb').read()
        try:
            data = canonical_cxx(original)
        except ValueError:
            folder = os.environ.get('GLYPH_CXX_FAILURE')
            if folder:
                os.makedirs(folder, exist_ok=True)
                file = folder + '/' + hashlib.sha256(src.encode()).hexdigest() + '.ii'
                stream = open(file, 'wb')
                stream.write(original)
                stream.close()
            raise
        open(name, 'wb').write(data)
        final = [name if v == src else v for v in args]
        output = args[args.index('-o') + 1] if '-o' in args else src.rsplit('/', 1)[-1].rsplit('.', 1)[0] + '.o'
        if '-o' not in args:
            final += ['-o', output]
        subprocess.run(['g++'] + final, check=True)
        data = canonical_elf(open(output, 'rb').read())
        open(output, 'wb').write(data)
    finally:
        if os.access(name, os.F_OK):
            os.unlink(name)


if __name__ == '__main__':
    main()
