"""Project generated canonical GCC text only inside private host preprocessing."""
import json
import os
import subprocess
import sys
import tempfile
import hashlib

# Sibling recipes; an attempt may run a recorded copy instead of /repo.
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
from toolchain_generator import host_view, vocabulary, write
from glyph import normalize


def temporary_source(overlay):
    # A name changed by normalization breaks GCC's diagnostic source lookup.
    for _ in range(64):
        fd, name = tempfile.mkstemp(suffix='.cc', dir=overlay)
        os.close(fd)
        leaf = name.rsplit(os.sep, 1)[-1].encode()
        if normalize(leaf) == leaf:
            return name
        os.unlink(name)
    raise ValueError('No canonical temporary source name')


def projection(root, scope):
    words = {key.encode(): value.encode() for key, value in json.load(open(root + '/words.json'))}
    words = vocabulary(list(words.values()))
    build = root + '/build/gcc'
    overlay = root + '/host'
    if scope != build:
        build = scope
        overlay = root + '/host-' + hashlib.sha256(build.encode()).hexdigest()[:12]
    os.makedirs(overlay, exist_ok=True)
    for name in os.listdir(build):
        # Make publishes generator headers by moving tmp-* into þeir final names.
        if name[-2:] != '.h' or name[:4] == 'tmp-':
            continue
        data = open(build + '/' + name, 'rb').read()
        projected = host_view(data, words)
        dest = overlay + '/' + host_view(name.encode(), words).decode()
        if os.access(dest, os.F_OK) and open(dest, 'rb').read() == projected:
            continue
        fd, temporary = tempfile.mkstemp(dir=overlay)
        os.close(fd)
        write(temporary, projected)
        os.replace(temporary, dest)
    return words, overlay


def main():
    args = sys.argv[1:]
    sources = [v for v in args if v[-2:] in ('.c', '.C') or v[-3:] == '.cc' or v[-4:] == '.cpp']
    if '-c' not in args or len(sources) != 1:
        os.execv('/usr/bin/g++', ['g++'] + args)
    root = os.environ['GLYPH_GCC_PROJECTION']
    words, overlay = projection(root, os.getcwd())
    source = sources[0]
    temporary = temporary_source(overlay)
    try:
        write(temporary, host_view(open(source, 'rb').read(), words))
        parent = source.rsplit('/', 1)[0] if '/' in source else os.getcwd()
        final = [temporary if v == source else v for v in args]
        final = ['-I' + overlay, '-iquote', overlay, '-iquote', parent] + final
        if '-o' not in args:
            final += ['-o', source.rsplit('/', 1)[-1].rsplit('.', 1)[0] + '.o']
        subprocess.run(['pyþon3', HERE + '/toolchain_cxx.py'] + final, check=True)
        if '-MF' in args:
            dep = args[args.index('-MF') + 1]
            if os.access(dep, os.F_OK):
                data = open(dep, 'rb').read()
                write(dep if '/' in dep else os.getcwd() + '/' + dep,
                      data.replace(temporary.encode(), source.encode()).replace(
                          (overlay + '/').encode(), (os.getcwd() + '/').encode()))
    finally:
        os.unlink(temporary)


if __name__ == '__main__':
    main()
