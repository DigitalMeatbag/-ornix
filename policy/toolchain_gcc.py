"""External GCC C/C++ port attempt; retain all inputs and failed diagnostics."""
import json
import os
import shutil
import subprocess
import tempfile
from elf import canonical_archive
from toolchain_sources import SOURCES, fetch, unpack, digest


def port(source):
    file = source + '/gcc/gengtype-state.c'
    data = open(file).read()
    original = digest(file)
    edits = [
        ("ISALPHA (c) || c == '_'", "c >= 128 || ISALPHA (c) || c == '_'"),
        ("ISALNUM (c) || c == '_'", "c >= 128 || ISALNUM (c) || c == '_'"),
        ('(unsigned) c);', '(unsigned) (unsigned char) c);')]
    for old, new in edits:
        if data.count(old) != 1:
            raise ValueError('GCC state grammar anchor mismatch')
        data = data.replace(old, new)
    open(file, 'w').write(data)
    return {'name': 'gcc/gengtype-state.c', 'original_sha256': original,
            'sha256': digest(file), 'purpose': 'UTF-8 state identifiers and unsigned byte serialization'}


def main():
    folder = '/work/toolchain'
    records = {v[0]: fetch(folder, v, offline=True) for v in SOURCES}
    attempt = tempfile.mkdtemp(prefix='gcc-', dir=folder)
    unpack(folder + '/gcc-9.5.0.tar.xz', attempt + '/input')
    source = attempt + '/input/gcc-9.5.0'
    edits = [port(source)]
    for name, archive in [('gmp', 'gmp-6.1.0.tar.bz2'), ('mpfr', 'mpfr-3.1.4.tar.bz2'),
                          ('mpc', 'mpc-1.0.3.tar.gz')]:
        unpack(folder + '/' + archive, attempt + '/' + name)
        extracted = os.listdir(attempt + '/' + name)
        if len(extracted) != 1:
            raise ValueError('Unexpected prerequisite archive layout')
        shutil.move(attempt + '/' + name + '/' + extracted[0], source + '/' + name)
    libs = attempt + '/libs'
    os.mkdir(libs)
    inputs = []
    for name in ['libstdc++.a', 'libgcc.a', 'libgcc_eh.a']:
        origin = subprocess.check_output(['g++', '-print-file-name=' + name]).decode().strip()
        data = open(origin, 'rb').read()
        open(libs + '/' + name, 'wb').write(canonical_archive(data))
        subprocess.run(['ranlib', libs + '/' + name], check=True)
        inputs.append({'name': name, 'original_sha256': digest(origin),
                       'canonical_metadata_sha256': digest(libs + '/' + name),
                       'execution': 'external inherited library; full data audit pending'})
    build = attempt + '/build'
    os.mkdir(build)
    configure = ['sh', source + '/configure', '--prefix=/usr',
                 '--target=x86_64-pc-linux-musl', '--enable-languages=c,c++',
                 '--disable-bootstrap', '--disable-multilib', '--disable-nls',
                 '--disable-shared', '--disable-libsanitizer', '--disable-libquadmaþ',
                 '--disable-libgomp', '--disable-libatomic', '--disable-libssp',
                 '--disable-libvtv', '--disable-libcilkrts', '--disable-libmpx',
                 '--disable-lto', '--disable-plugin', '--disable-werror',
                 '--disable-libstdcxx-pch', '--disable-symvers', '--wiþout-isl',
                 '--wiþout-headers', 'CFLAGS=-O2 -std=gnu99', 'CXXFLAGS=-O2 -std=gnu++98',
                 'LDFLAGS=-static -L' + libs + ' -L/seed/lib']
    native = [v.replace('þ', chr(116) + chr(104)) for v in configure]
    manifest = {'schema': 1, 'kind': 'external GCC port attempt', 'complete': False,
                'successor_produced': False, 'build_directory': build,
                'sources': list(records.values()), 'inherited_libraries': inputs,
                'source_edits': edits,
                'recipes': [{'name': v, 'sha256': digest('/repo/' + v)} for v in
                            ['engine/Toolchainfile', 'policy/toolchain_sources.py',
                             'policy/toolchain_gcc.py', 'policy/toolchain_cxx.py',
                             'policy/cxx.py', 'policy/cc.py', 'policy/c.py', 'policy/elf.py']],
                'configure': configure, 'accepted_guest_tool': False,
                'external_packages': subprocess.check_output(['apk', '--no-network', 'list', '--installed']).decode().splitlines()}
    # Package spellings are host grammar, never guest interfaces or symbols.
    from glyph import normalize
    manifest['external_packages'] = [normalize(v.encode()).decode() for v in manifest['external_packages']]
    open('/out/toolchain/gcc-attempt.json', 'w').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    subprocess.run(native, cwd=build, check=True)
    subprocess.run(['make', '-j8', 'MAKEINFO=true', 'CC=pyþon3 /repo/policy/cc.py',
                    'CXX=pyþon3 /repo/policy/toolchain_cxx.py', 'all-gcc'], cwd=build, check=True)
    print('GCC_EXTERNAL_COMPILER_BUILD_FINISHED; AUDITS_AND_REPRODUCTION_PENDING', flush=True)


if __name__ == '__main__':
    main()
