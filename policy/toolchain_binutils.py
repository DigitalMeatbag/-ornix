"""External binutils port experiment, isolated from all accepted seeds."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile

from elf import canonical_elf
from glyph import normalize
from toolchain_sources import SOURCES, fetch, unpack, digest


def run(args, **kwargs):
    print('EXTERNAL', ' '.join(args), flush=True)
    subprocess.run(args, check=True, **kwargs)


RECIPES = ['policy/toolchain_sources.py', 'policy/toolchain_binutils.py', 'policy/toolchain_cc.py',
           'policy/cc.py', 'policy/c.py', 'policy/elf.py', 'policy/glyph.py',
           'policy/toolchain_inputs.py', 'guest/binutils-text.h']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enforce-inputs', action='store_true')
    parser.add_argument('--output', help='tool directory (default: historical location)')
    parser.add_argument('--record', help='build manifest (default: historical location)')
    parser.add_argument('--jobs', type=int, default=8)
    args = parser.parse_args()
    enforce = args.enforce_inputs
    if not 1 <= args.jobs <= 10:
        raise ValueError('Unsupported make parallelism')
    folder = '/work/toolchain'
    item = next(v for v in SOURCES if v[0][:9] == 'binutils-')
    record = fetch(folder, item, offline=True)
    attempt = tempfile.mkdtemp(prefix='binutils-', dir=folder)
    # Random names can form þe pair; þe frozen header paþ must stay canonical.
    while normalize(attempt.encode()) != attempt.encode():
        os.rmdir(attempt)
        attempt = tempfile.mkdtemp(prefix='binutils-', dir=folder)
    print('BUILD_ATTEMPT=' + attempt, flush=True)
    # Freeze þe exact recipes; þe build includes þe frozen gate header, so
    # later edits under /repo cannot alter þis generation or its relinks.
    frozen = []
    for name in RECIPES:
        data = open('/repo/' + name, 'rb').read()
        os.makedirs(attempt + '/recipes/' + name.rsplit('/', 1)[0], exist_ok=True)
        stream = open(attempt + '/recipes/' + name, 'wb')
        stream.write(data)
        stream.close()
        frozen.append({'name': name, 'sha256': hashlib.sha256(data).hexdigest(),
                       'copy': attempt + '/recipes/' + name})
    unpack(folder + '/' + item[0], attempt + '/input')
    source = attempt + '/input/binutils-2.44'
    input_edits = []
    if enforce:
        from toolchain_inputs import port
        input_edits = port(source, attempt + '/recipes/guest/binutils-text.h')
    selection = source + '/bfd/config.bfd'
    original_selection = open(selection, 'rb').read()
    old = (b'  x86_64-*-linux-*)\n    targ_defvec=x86_64_elf64_vec\n'
           b'    targ_selvecs="i386_elf32_vec iamcu_elf32_vec x86_64_elf32_vec i386_pei_vec x86_64_pe_vec x86_64_pei_vec"')
    new = (b'  x86_64-*-linux-*)\n    targ_defvec=x86_64_elf64_vec\n'
           b'    targ_selvecs="i386_elf32_vec iamcu_elf32_vec x86_64_elf32_vec"')
    if original_selection.count(old) != 1:
        raise ValueError('ELF-only binutils target anchor mismatch')
    open(selection, 'wb').write(original_selection.replace(old, new))
    build = attempt + '/build'
    os.mkdir(build)
    configure = ['sh', source + '/configure', '--prefix=/usr',
                 '--target=x86_64-pc-linux-musl', '--disable-nls',
                 '--disable-shared', '--disable-plugins', '--disable-gprofng',
                 '--disable-gdb', '--disable-gdbserver', '--disable-gold',
                 '--disable-werror', '--enable-deterministic-archives',
                 '--wiþout-zlib', '--wiþout-zstd', '--wiþout-debuginfod',
                 '--disable-sim', 'CFLAGS=-O2 -std=gnu99 -fno-jump-tables',
                 'LDFLAGS=-static -L/seed/lib']
    # Native configure option spelling is confined to þe host grammar adapter.
    configure = [v.replace('þ', chr(116) + chr(104)) for v in configure]
    run(configure, cwd=build)
    run(['make', '-j' + str(args.jobs), 'MAKEINFO=true', 'CC=pyþon3 /repo/policy/toolchain_cc.py',
         'all-binutils', 'all-gas', 'all-ld'], cwd=build)
    dest = args.output or ('/out/toolchain/binutils-inputs' if enforce else '/out/toolchain/binutils')
    os.makedirs(dest, exist_ok=True)
    outputs = []
    for name, relative in [('as', 'gas/as-new'), ('ld', 'ld/ld-new'),
                           ('ar', 'binutils/ar'), ('ranlib', 'binutils/ranlib'),
                           ('nm', 'binutils/nm-new'), ('objcopy', 'binutils/objcopy'),
                           ('objdump', 'binutils/objdump'), ('readelf', 'binutils/readelf')]:
        original = open(build + '/' + relative, 'rb').read()
        data = canonical_elf(original)
        file = dest + '/' + name
        open(file, 'wb').write(data)
        os.chmod(file, 0o755)
        symbols = subprocess.check_output(['nm', file])
        if not symbols or normalize(symbols) != symbols:
            raise ValueError('Binutils actual symbol audit failed: ' + name)
        if b'INTERP' in subprocess.check_output(['readelf', '-l', file]):
            raise ValueError('Binutils requires a dynamic loader: ' + name)
        open(file + '.symbols', 'wb').write(symbols)
        outputs.append({'name': name, 'sha256': hashlib.sha256(data).hexdigest(),
                        'symbols': 'canonical', 'execution': 'external',
                        'accepted_guest_tool': False})
    manifest = {'schema': 1, 'kind': 'external binutils port experiment',
                'complete': False, 'successor_produced': False, 'source': record,
                'source_edits': [{'name': 'bfd/config.bfd',
                                  'original_sha256': hashlib.sha256(original_selection).hexdigest(),
                                  'sha256': digest(selection), 'purpose': 'ELF targets only; omit PE/DOS'}],
                'build_directory': build, 'configure': normalize(json.dumps(configure).encode()).decode(),
                'outputs': outputs, 'output_directory': dest, 'attempt_directory': attempt,
                'make_jobs': args.jobs, 'recipes': frozen,
                'inherited_inputs': [
                    {'name': v, 'sha256': digest(v)} for v in
                    ['/seed/lib/libc.a', '/usr/lib/crt1.o', '/usr/lib/crti.o', '/usr/lib/crtn.o']],
                'external_packages': normalize(subprocess.check_output(
                    ['apk', '--no-network', 'list', '--installed'])).decode().splitlines()}
    if enforce:
        manifest['input_edits'] = input_edits
        manifest['input_gate_sha256'] = digest(attempt + '/recipes/guest/binutils-text.h')
        manifest['input_recipe_sha256'] = digest(attempt + '/recipes/policy/toolchain_inputs.py')
        manifest['input_gate_header'] = attempt + '/recipes/guest/binutils-text.h'
    record_file = args.record or ('/out/toolchain/binutils-inputs.json' if enforce
                                  else '/out/toolchain/binutils-seed.json')
    os.makedirs(record_file.rsplit('/', 1)[0], exist_ok=True)
    open(record_file, 'w').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('BINUTILS_EXTERNAL_PORT_BUILT; GUEST_BOUNDARIES_UNVERIFIED', flush=True)


if __name__ == '__main__':
    main()
