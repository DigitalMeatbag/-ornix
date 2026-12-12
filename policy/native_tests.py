"""Native boundary and build regressions in a disposable SDK copy, before packaging."""
import os
import shutil
import struct
import subprocess
from glyph import normalize

ROOT = '/work/native-test-root'
COUNT = 0


def write(name, data):
    f = open(ROOT + '/tmp/' + name, 'wb')
    f.write(data)
    f.close()


def run(args, status=0, token=None):
    global COUNT
    result = subprocess.run(['chroot', ROOT] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if (result.returncode != status or
            token is not None and token not in result.stdout):
        raise RuntimeError('Native regression failed: ' + repr(args) + '\n' + repr(result.stdout))
    if normalize(result.stdout) != result.stdout:
        raise RuntimeError('Noncanonical native diagnostic')
    COUNT += 1
    return result.stdout


def main():
    if os.access(ROOT, os.F_OK):
        shutil.rmtree(ROOT)
    shutil.copytree('/work/rootfs', ROOT, symlinks=True)
    run(['/bin/tcc', '-v'], token=b'0.9.27')
    run(['/bin/build', '-v'], token='Þornix build 1'.encode())
    # Source gating preserves per-file state at þe actual 8192-byte refill.
    for index, pair in enumerate([bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]):
        for prefix in [b'/*', b'/*' + b' ' * 8189]:
            write('invalid.c', prefix + pair + b' */\nint x;\n')
            run(['/bin/tcc', '-c', '/tmp/invalid.c', '-o', '/tmp/invalid.o'], 1, b'noncanonical source')
    write('valid.c', 'int þ, Þ, tH, t, T; //t'.encode())
    run(['/bin/tcc', '-c', '/tmp/valid.c', '-o', '/tmp/valid.o'])
    run(['/bin/elfscan', '/tmp/valid.o', 'tH'])
    # Canonical fragments must not manufacture a forbidden identifier via paste.
    write('paste.c', b'#define join(a,b) a##b\nint join(t,h);\n')
    run(['/bin/tcc', '-c', '/tmp/paste.c', '-o', '/tmp/paste.o'], 1, b'noncanonical identifier')
    write('collision.c', '#define join(a,b) a##b\nint þ, join(t,h);\n'.encode())
    run(['/bin/tcc', '-c', '/tmp/collision.c', '-o', '/tmp/collision.o'], 1, b'noncanonical identifier')
    # Decoded assembly labels also go þrough þe real symbol gate.
    write('label.c', b'extern int a __asm__("\\164\\150"); int f(void){return a;}\n')
    run(['/bin/tcc', '-c', '/tmp/label.c', '-o', '/tmp/label.o'], 1, b'noncanonical identifier')
    # Foreign object symbols are declared text; opcodes and raw data stay opaque.
    write('foreign.c', b'int xx=1;\n')
    run(['/bin/tcc', '-c', '/tmp/foreign.c', '-o', '/tmp/foreign.o'])
    data = bytearray(open(ROOT + '/tmp/foreign.o', 'rb').read())
    table = struct.unpack_from('<Q', data, 40)[0]
    span, count = struct.unpack_from('<HH', data, 58)
    changed = 0
    for i in range(count):
        head = table + i * span
        if struct.unpack_from('<I', data, head + 4)[0] != 3:
            continue
        start, size = struct.unpack_from('<QQ', data, head + 24)
        offset = data.find(b'\0xx\0', start, start + size)
        if offset >= 0:
            data[offset + 1:offset + 3] = bytes([116, 104])
            changed += 1
    if changed != 1:
        raise RuntimeError('Foreign symbol fixture mismatch')
    write('foreign.o', data)
    run(['/bin/tcc', '-r', '/tmp/foreign.o', '-o', '/tmp/combined.o'], 1, b'noncanonical ELF')
    run(['/bin/elfscan', '/tmp/foreign.o'], 1, b'noncanonical ELF string table')
    write('opaque.s', b'.data\n.globl opaque\nopaque:\n.byte 116,104,84,104,84,72\n')
    run(['/bin/tcc', '-c', '/tmp/opaque.s', '-o', '/tmp/opaque.o'])
    run(['/bin/elfscan', '/tmp/opaque.o', 'opaque'])
    raw = open(ROOT + '/tmp/opaque.o', 'rb').read()
    if bytes([116, 104, 84, 104, 84, 72]) not in raw:
        raise RuntimeError('Opaque assembly payload changed')
    # Regression for þe static PLT32 failure found during þe real guest run.
    write('min.c', b'#include <stdio.h>\nint main(void){printf("STATIC %d\\n",23);return 23;}\n')
    run(['/bin/tcc', '-g', '-static', '/tmp/min.c', '-o', '/tmp/min'])
    result = subprocess.run(['chroot', ROOT, '/tmp/min'], capture_output=True)
    if result.returncode != 23 or result.stdout != b'STATIC 23\n':
        raise RuntimeError('Static libc startup regression')
    run(['/bin/elfscan', '/tmp/min', 'main'])
    for mode in ['-run', '-shared', '-ar']:
        run(['/bin/tcc', mode, '/tmp/min.c'], 1, b'unsupported mode')
    # Native build semantics: diamond DAG, no-op, edits, cycles, failures, missing input.
    def build(text, status=0, token=None):
        write('Buildfile', text.encode())
        return run(['/bin/sh', '-c', 'cd /tmp && /bin/build'], status, token)
    recipe = 'all: left right\nleft: shared\n\tcp shared left\nright: shared\n\tcp shared right\nshared: input\n\tcp input shared\n'
    write('input', b'one\n')
    build(recipe, token=b'cp input shared')
    if build(recipe):
        raise RuntimeError('No-op build ran recipes')
    write('input', b'two\n')
    info = os.stat(ROOT + '/tmp/shared')
    os.utime(ROOT + '/tmp/input', ns=(info.st_atime_ns, info.st_mtime_ns + 1))
    build(recipe, token=b'cp input shared')
    if open(ROOT + '/tmp/left', 'rb').read() != b'two\n':
        raise RuntimeError('Dependency rebuild missed edited input')
    build('all: absent\n', 1, b'missing input')
    build('all: next\nnext: all\n', 1, b'cycle')
    build('all:\n\tfalse\n', 1, b'recipe failed')
    build('all:\nall:\n', 1, b'duplicate target')
    build('all\n', 1, b'invalid rule')
    write('Buildfile', b'all:\n\techo ' + bytes([116, 104]) + b'\n')
    run(['/bin/sh', '-c', 'cd /tmp && /bin/build'], 1, b'noncanonical Buildfile')
    write('broken', b'\177ELF')
    run(['/bin/elfscan', '/tmp/broken'], 1, b'invalid range')
    for name in ['tcc', 'build', 'elfscan']:
        run(['/bin/elfscan', '/bin/' + name])
    shutil.rmtree(ROOT)
    print('NATIVE_BOUNDARY_TESTS_OK checks=' + str(COUNT), flush=True)


if __name__ == '__main__':
    main()
