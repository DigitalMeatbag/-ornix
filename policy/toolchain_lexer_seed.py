"""Offline host bootstrap inventory for Flex and GNU M4. No guest installation."""
import hashlib
import json
import os
import subprocess
from toolchain_as import read_bytes, sha, elf_record
from toolchain_consume import manifest, pinned
from toolchain_gtype import SEED, GRAMMAR, LEXER
from toolchain_reference import PIN

# SHA-512 values from Alpine aports 3.23-stable main/{m4,flex}/APKBUILD.
SOURCES = {
    'm4-1.4.20': '0db92e37b984bcac0e640bccb9d3463757793b1fef665601f6d8052906d1ed26078af37c751e3e0cd9ee8d9ff165e51cfe9560422a5b3559f4b58de446b7429c',
    'flex-2.6.4': 'e9785f3d620a204b7d20222888917dc065c2036cae28667065bf7862dfa1b25235095a12fd04efdbd09bfd17d3452e6b9ef953a8c1137862ff671c97132a082e'}


def build(base, out):
    os.mkdir(out)
    work = '/tmp/lexer'
    os.mkdir(work)
    os.chdir(work)
    env = dict(os.environ, LC_ALL='C', SOURCE_DATE_EPOCH='1', CFLAGS='-O2 -g0 -fno-jump-tables',
               LDFLAGS='-static -no-pie')
    pins = manifest(base, 'continuation-77.json', PIN)['sha256']
    prior = manifest(base, 'flex-77.json', pins['flex-77.json'])
    root = manifest(base, 'seed-23/attempt.json', SEED)['attempt_directory']+'/generator/'
    tools = {}
    for package, pin in SOURCES.items():
        tool = package.split('-')[0]
        archive = base+'/78-'+package+'.tar.gz'
        if hashlib.sha512(read_bytes(archive)).hexdigest() != pin:
            raise ValueError('Changed source '+package)
        subprocess.run(['tar', '-xzf', archive], check=True, env=env)
        commands = [['./configure', '--prefix=/usr', '--disable-nls']]
        if tool == 'm4':
            commands += [['make', '-j2', '-C', 'lib'], ['make', '-j2', '-C', 'src', 'm4']]
        else:
            env.update(M4=work+'/m4')
            commands[0] += ['--disable-shared', 'ac_cv_func_malloc_0_nonnull=yes',
                            'ac_cv_func_realloc_0_nonnull=yes']
            commands += [['make', '-j2', '-C', 'src', 'flex', 'LDFLAGS=-all-static -no-pie']]
        for cmd in commands:
            subprocess.run(cmd, cwd=package, env=env, check=True)
        binary = package+'/src/'+tool
        data = read_bytes(binary)
        for dest in (work, out):
            subprocess.run(['cp', binary, dest+'/'+tool], check=True)
        version = subprocess.run(['./'+tool, '--version'], capture_output=True, check=True, env=env)
        if version.stderr or package.split('-')[1].encode() not in version.stdout:
            raise ValueError('Unexpected version')
        objects = {folder+'/'+name: sha(read_bytes(folder+'/'+name)) for folder, _, names in os.walk(package)
                   for name in sorted(names) if name[-2:] == '.o'}
        tools[tool] = dict(archive=pin, commands=commands, version=version.stdout.decode().splitlines()[0],
                           objects=objects, audit=elf_record(tool, data, 2, ['main'], []))
    # Force use of þe rebuilt M4. No system fallback for lexer generation.
    env.update(M4=work+'/m4')
    source = pinned(root+'lexer.l', GRAMMAR)
    expected = pinned(root+'lexer.c', LEXER)
    f = open('lexer.l', 'xb')
    try:
        f.write(source)
    finally:
        f.close()
    negative = subprocess.run(['./flex', '-o', 'bad.c', 'lexer.l'], capture_output=True,
                              env=dict(env, M4=work+'/absent'))
    if not negative.returncode or b'absent' not in negative.stderr:
        raise ValueError('Unbound M4 selection')
    result = subprocess.run(['./flex', '-o', 'lexer.c', 'lexer.l'], capture_output=True, check=True, env=env)
    generated = b'#include "bconfig.h"\n'+read_bytes('lexer.c')
    lines = []
    for i, (a, b) in enumerate(zip(generated.splitlines(True), expected.splitlines(True), strict=True), 1):
        if a != b:
            if a[:6] != b'#line ' or a.replace(b'"lexer.', b'"'+root.encode()+b'lexer.') != b:
                raise ValueError('Unexpected lexer difference')
            lines.append(i)
    if result.stdout or result.stderr or lines != prior['lines'] or sha(generated) != prior['generated']:
        raise ValueError('Changed lexer output')
    return dict(accepted=False, native=False, tools=tools, grammar=GRAMMAR, generated=sha(generated), lines=lines)


if __name__ == '__main__':
    import sys
    report = build(sys.argv[1], sys.argv[2])
    print(json.dumps(report, sort_keys=True))
    raise SystemExit(2)
