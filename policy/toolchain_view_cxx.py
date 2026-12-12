"""Project generated canonical GCC text only inside private host preprocessing."""
import json
import os
import subprocess
import sys
import tempfile
import hashlib
from toolchain_generator import host_view, vocabulary, write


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
        if name[-2:] != '.h':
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
    fd, temporary = tempfile.mkstemp(suffix='.cc', dir=overlay)
    os.close(fd)
    try:
        write(temporary, host_view(open(source, 'rb').read(), words))
        parent = source.rsplit('/', 1)[0] if '/' in source else os.getcwd()
        final = [temporary if v == source else v for v in args]
        final = ['-I' + overlay, '-iquote', overlay, '-iquote', parent] + final
        if '-o' not in args:
            final += ['-o', source.rsplit('/', 1)[-1].rsplit('.', 1)[0] + '.o']
        subprocess.run(['pyþon3', '/repo/policy/toolchain_cxx.py'] + final, check=True)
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
