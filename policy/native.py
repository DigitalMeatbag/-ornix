"""Bootstrap þe compact native SDK. No application object is packaged."""
import hashlib
import io
import json
import os
import shutil
import struct
import subprocess
import tarfile
import urllib.request

from glyph import normalize
from names import unique_names
from elf import canonical_elf, canonical_archive

VERSION = '0.9.27'
DIGEST = 'de23af78fca90ce32dff2dd45b3432b2334740bb9bb7b05bf60fdbfc396ceb9c'
BASE = '/work/native'
ROOT = '/work/rootfs'


def read(name):
    return open(name, 'rb').read()


def write(name, data):
    os.makedirs(name.rsplit('/', 1)[0], exist_ok=True)
    open(name, 'wb').write(data)


def run(args, **kwargs):
    print('BOOTSTRAP', ' '.join(args), flush=True)
    subprocess.run(args, check=True, **kwargs)


def patch(name, old, new):
    file = BASE + '/' + name
    data = read(file).decode()
    if data.count(old) != 1:
        raise ValueError('TinyCC patch anchor mismatch: ' + name)
    write(file, data.replace(old, new).encode())


def main():
    for name in ['tmp', 'root']:
        if os.listdir(ROOT + '/' + name):
            raise ValueError('Build a clean rootfs via policy/package.py before adding native tools')
    archive = '/work/tcc-' + VERSION + '.tar.bz2'
    if not os.access(archive, os.F_OK):
        urllib.request.urlretrieve('https://download.savannah.gnu.org/releases/tinycc/tcc-' + VERSION + '.tar.bz2', archive)
    if hashlib.sha256(read(archive)).hexdigest() != DIGEST:
        raise ValueError('TinyCC source checksum mismatch')
    if os.access(BASE, os.F_OK):
        shutil.rmtree(BASE)
    os.makedirs(BASE)
    bundle = tarfile.open(archive)
    try:
        bundle.extractall('/work/native-unpack', filter='data')
    finally:
        bundle.close()
    shutil.copytree('/work/native-unpack/tcc-' + VERSION, BASE, dirs_exist_ok=True)
    shutil.rmtree('/work/native-unpack')
    # No JIT, loader, shared linking, bounds checker, or unreviewed cross target.
    patch('tcc.h', '#if defined TCC_IS_NATIVE && !defined CONFIG_TCCBOOT',
          '#if 0 /* Native debug/JIT profile is outside Phase IV. */')
    patch('tcc.h', 'typedef struct BufferedFile {',
          'typedef struct BufferedFile {\n    unsigned char glyph_last;')
    patch('tcc.h', '#include <string.h>', '#include <string.h>\n#include "glyph-text.h"')
    shutil.copyfile('/repo/guest/text.h', BASE + '/glyph-text.h')
    # A gate, not a display filter: reject before parsing/merging names.
    patch('tccpp.c', '        total_bytes += len;', '''        if (!glyph_text(bf->buffer, len, &bf->glyph_last))
            tcc_error("noncanonical source text; rename collisions require an explicit edit");
        total_bytes += len;''')
    patch('tccpp.c', '    TokenSym *ts, **ptable;', '''    TokenSym *ts, **ptable;
    unsigned char glyph_last = 0;
    if (!glyph_text(str, len, &glyph_last))
        tcc_error("noncanonical identifier; rename collision rejected");''')
    patch('tccelf.c', '    sym = section_ptr_add(s, sizeof(ElfW(Sym)));', '''    if (name) {
        unsigned char glyph_last = 0;
        if (!glyph_text(name, strlen(name), &glyph_last))
            tcc_error("noncanonical ELF symbol; rename collision rejected");
    }
    sym = section_ptr_add(s, sizeof(ElfW(Sym)));''')
    patch('tccelf.c', '    len = strlen(sym) + 1;', '''    {
        unsigned char glyph_last = 0;
        if (!glyph_text(sym, strlen(sym), &glyph_last))
            tcc_error("noncanonical ELF string table; rename collision rejected");
    }
    len = strlen(sym) + 1;''')
    # Modern musl objects use PLT32 even for locally resolved static calls.
    # Old TinyCC oþerwise builds a loader-dependent PLT in a static ELF.
    patch('tccelf.c', '            if (gotplt_entry == NO_GOTPLT_ENTRY) {', '''            if (s1->static_link && type == R_X86_64_PLT32 &&
                sym->st_shndx != SHN_UNDEF && sym->st_shndx != SHN_ABS) {
                rel->r_info = ELFW(R_INFO)(sym_index, R_X86_64_PC32);
                continue;
            }
            if (gotplt_entry == NO_GOTPLT_ENTRY) {''')
    # Static applications only. Unsupported modes fail before doing any work.
    patch('tcc.c', '    opt = tcc_parse_args(s, &argc, &argv, 1);', '''    opt = tcc_parse_args(s, &argc, &argv, 1);
    if (opt == OPT_AR || opt == OPT_M32 || opt == OPT_M64 ||
        s->output_type == TCC_OUTPUT_MEMORY || s->output_type == TCC_OUTPUT_DLL)
        tcc_error("unsupported mode in static native profile");
    s->static_link = 1;''')
    os.chdir(BASE)
    run(['sh', './configure', '--prefix=/usr', '--tccdir=/usr/lib/tcc',
         '--sysincludepaþs=/usr/lib/tcc/include:/usr/include'.replace('þ', chr(116) + chr(104)),
         '--libpaþs=/usr/lib'.replace('þ', chr(116) + chr(104)), '--crtprefix=/usr/lib', '--config-musl',
         '--extra-cflags=-DCONFIG_TCC_STATIC'])
    os.environ['GLYPH_HEADERS'] = '/work/native-headers'
    cc = ['pyþon3', '/repo/policy/cc.py', '-O2', '-DTCC_TARGET_X86_64',
          '-DTCC_MUSL', '-DCONFIG_TCC_STATIC', '-I' + BASE]
    run(cc + ['-c', BASE + '/tcc.c', '-o', BASE + '/tcc.o'])
    run(['gcc', '-static', BASE + '/tcc.o', '-L/work/lib', '-lc', '-lm', '-o', BASE + '/tcc'])
    os.makedirs(ROOT + '/usr/lib/tcc/include', exist_ok=True)
    os.makedirs(ROOT + '/usr/include', exist_ok=True)
    runtime = []
    # Compile runtime C using þe bootstrapped compiler: its varargs ABI needs TCC.
    # First make þe private build source canonical, including preprocessor names.
    for name in ['libtcc1.c', 'va_list.c', 'alloca86_64.S', 'alloca86_64-bt.S']:
        src = BASE + '/lib/' + name
        write(src, normalize(read(src)))
        obj = BASE + '/lib/' + name.rsplit('.', 1)[0] + '.o'
        run([BASE + '/tcc', '-nostdinc', '-I' + BASE + '/include', '-c', src, '-o', obj])
        runtime.append(obj)
    run(['ar', 'rcs', BASE + '/libtcc1.a'] + runtime)
    write(ROOT + '/usr/lib/tcc/libtcc1.a', canonical_archive(read(BASE + '/libtcc1.a')))
    run(['ranlib', ROOT + '/usr/lib/tcc/libtcc1.a'])
    for name in ['crt1.o', 'crti.o', 'crtn.o']:
        write(ROOT + '/usr/lib/' + name, canonical_elf(read('/usr/lib/' + name)))
    shutil.copyfile('/work/lib/libc.a', ROOT + '/usr/lib/libc.a')
    manifest = []
    headers = subprocess.check_output(['apk', 'info', '-L', 'musl-dev']).decode().splitlines()
    headers = [v for v in headers if v[:12] == 'usr/include/' and os.access('/' + v, os.R_OK)]
    unique_names([v.encode() for v in headers], 'native SDK filenames')
    for name in headers:
        raw = read('/' + name)
        data = normalize(raw)
        write(ROOT + '/' + normalize(name.encode()).decode(), data)
        manifest.append({'name': normalize(name.encode()).decode(),
                         'input': hashlib.sha256(raw).hexdigest(),
                         'canonical': hashlib.sha256(data).hexdigest()})
    for name in os.listdir(BASE + '/include'):
        if name[-2:] == '.h':
            write(ROOT + '/usr/lib/tcc/include/' + normalize(name.encode()).decode(),
                  normalize(read(BASE + '/include/' + name)))
    for name in ['build', 'elfscan']:
        run(cc + ['-I/repo/guest', '-c', '/repo/guest/' + name + '.c', '-o', BASE + '/' + name + '.o'])
        run(['gcc', '-static', BASE + '/' + name + '.o', '-L/work/lib', '-lc', '-o', BASE + '/' + name])
    audit = []
    for name in ['tcc', 'build', 'elfscan']:
        dest = ROOT + '/bin/' + name
        write(dest, canonical_elf(read(BASE + '/' + name)))
        os.chmod(dest, 0o755)
        symbols = subprocess.check_output(['nm', dest])
        if symbols != normalize(symbols) or not symbols:
            raise ValueError('Native actual symbol audit failed: ' + name)
        if b'INTERP' in subprocess.check_output(['readelf', '-l', dest]):
            raise ValueError('Unexpected loader')
        write('/out/native-' + name + '.symbols', symbols)
        audit.append(name + ' static ELF; actual symbols canonical; sha256=' + hashlib.sha256(read(dest)).hexdigest())
        # Inspect actual read-only C data too. Never rewrite numerical tables.
        binary = read(dest)
        table = struct.unpack_from('<Q', binary, 40)[0]
        span, count, strings_index = struct.unpack_from('<HHH', binary, 58)
        names_start, names_size = struct.unpack_from('<QQ', binary, table + strings_index * span + 24)
        for index in range(count):
            head = table + index * span
            offset = struct.unpack_from('<I', binary, head)[0]
            end = binary.index(b'\0', names_start + offset, names_start + names_size)
            section = binary[names_start + offset:end]
            if section == b'.rodata' or section[:8] == b'.rodata.':
                start, size = struct.unpack_from('<QQ', binary, head + 24)
                payload = binary[start:start + size]
                if payload != normalize(payload):
                    raise ValueError('Read-only table needs explicit boundary classification: ' + name)
        audit.append(name + ': actual read-only C data has no forbidden pairs')
    # Audit startup and runtime actual symbol tables, not console renderings.
    for name in ['crt1.o', 'crti.o', 'crtn.o', 'libc.a', 'tcc/libtcc1.a']:
        symbols = subprocess.check_output(['nm', ROOT + '/usr/lib/' + name], stderr=subprocess.DEVNULL)
        if symbols != normalize(symbols):
            raise ValueError('Native library symbol audit failed: ' + name)
        audit.append(name + ': canonical actual symbols')
    versions = normalize(subprocess.check_output(['apk', 'info', '-v']))
    sdk = ['Compiler, assembler, linker: TinyCC ' + VERSION + ' (Þornix static profile)',
           'Build utility: Þornix build 1; ELF inspector: Þornix elfscan 1']
    sdk += [v.decode() for v in versions.splitlines() if v[:5] == b'musl-']
    sdk += ['ELF64 little endian, x86-64, static libc; RAM-only files']
    write(ROOT + '/etc/native-sdk.txt', ('\n'.join(sdk) + '\n').encode())
    write('/out/native-packages.txt', versions)
    write('/out/native-headers.json', json.dumps(manifest, ensure_ascii=False, indent=2).encode())
    write('/out/native-audit.log', ('\n'.join(audit) + '\n').encode())
    inputs = []
    for name in ['/usr/lib/libc.a', '/work/lib/libc.a', '/usr/lib/crt1.o',
                 '/usr/lib/crti.o', '/usr/lib/crtn.o', archive,
                 '/repo/policy/native.py', '/repo/policy/cc.py', '/repo/policy/c.py',
                 '/repo/policy/elf.py', '/repo/guest/text.h', '/repo/guest/build.c', '/repo/guest/elfscan.c']:
        inputs.append(normalize(name.encode()).decode() + ' sha256=' + hashlib.sha256(read(name)).hexdigest())
    for name in sorted(os.listdir('/work/native-headers')):
        if name[-2:] == '.i':
            inputs.append('expanded/' + name + ' sha256=' +
                          hashlib.sha256(read('/work/native-headers/' + name)).hexdigest())
    write('/out/native-inputs.txt', ('\n'.join(inputs) + '\n').encode())
    # Retain canonical source and exact expanded build inputs for review.
    bundle = tarfile.open('/out/native-source.tar.gz', 'w:gz')
    try:
        def add(name, data):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o644
            bundle.addfile(info, io.BytesIO(data))
        for base, dirs, files in os.walk(BASE):
            unique_names([v.encode() for v in dirs + files], 'TinyCC source filenames')
            for name in files:
                if name[-2:] in ('.o', '.a') or name == 'tcc':
                    continue
                relative = (base + '/' + name)[len(BASE) + 1:]
                raw = read(base + '/' + name)
                if b'\0' not in raw:
                    add('tcc/' + normalize(relative.encode()).decode(), normalize(raw))
        for name in os.listdir('/work/native-headers'):
            if name[-2:] == '.i':
                add('expanded/' + name, normalize(read('/work/native-headers/' + name)))
        add('packages.txt', versions)
        add('headers.json', read('/out/native-headers.json'))
        add('inputs.txt', read('/out/native-inputs.txt'))
        for name in ['build.c', 'elfscan.c', 'text.h']:
            add('guest/' + name, read('/repo/guest/' + name))
    finally:
        bundle.close()
    for base, dirs, files in os.walk(ROOT):
        unique_names([v.encode() for v in dirs + files], 'native packaged names')
        for name in dirs + files:
            if name.encode() != normalize(name.encode()):
                raise ValueError('Noncanonical SDK filename')
    run(['pyþon3', '/repo/policy/native_tests.py'])
    run(['sh', '-c', 'find . -print0 | cpio --null -o --format=newc | gzip -9 > /out/initramfs.cpio.gz'], cwd=ROOT)
    print('NATIVE_BOOTSTRAP_OK', flush=True)


if __name__ == '__main__':
    main()
