"""Prepare an explicitly external seed; never produce a successor here."""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys

from glyph import normalize
from names import unique_names
from bootstrap_sources import SOURCES
from bootstrap_port import source as port_source


def patch(name, old, new):
    data = open(name).read()
    if data.count(old) != 1:
        raise ValueError('Bootstrap patch anchor mismatch: ' + name)
    open(name, 'w').write(data.replace(old, new))


def digest(name):
    return hashlib.sha256(open(name, 'rb').read()).hexdigest()


def main():
    seed, dest = sys.argv[1:]
    if dest != '/work/phase5':
        raise ValueError('Unexpected disposable destination')
    if os.access(dest, os.F_OK):
        shutil.rmtree(dest)
    root = dest + '/rootfs'
    shutil.copytree(seed + '/rootfs', root, symlinks=True)
    for name in ['root', 'tmp']:
        if os.listdir(root + '/' + name):
            raise ValueError('Phase IV seed contains application or temporary artifacts')
    source = root + '/src/tcc'
    os.makedirs(source)
    records = []
    for base, dirs, files in os.walk(seed + '/native'):
        dirs[:] = [v for v in dirs if v in ['include', 'lib'] or base != seed + '/native']
        unique_names([v.encode() for v in dirs + files], 'bootstrap source names')
        for name in files:
            if not (name[-2:] in ['.c', '.h', '.S'] or name[-4:] == '.def' or name in ['COPYING', 'VERSION']):
                continue
            src = base + '/' + name
            relative = src[len(seed + '/native/'):]
            target = source + '/' + normalize(relative.encode()).decode()
            os.makedirs(target.rsplit('/', 1)[0], exist_ok=True)
            raw = open(src, 'rb').read()
            if b'\0' in raw:
                raise ValueError('Opaque source input')
            data = port_source(raw, name[-2:] in ['.c', '.h'])
            open(target, 'wb').write(data)
            records.append({'name': '/src/tcc/' + normalize(relative.encode()).decode(),
                            'sha256': hashlib.sha256(data).hexdigest(),
                            'seed_sha256': hashlib.sha256(raw).hexdigest()})
    os.makedirs(root + '/src/guest')
    for name in ['build.c', 'elfscan.c', 'text.h', 'archeck.h', 'evidence.c', 'bootstrap-fixtures.c']:
        shutil.copyfile('/repo/guest/' + name, root + '/src/guest/' + name)
    shutil.copyfile('/repo/guest/archeck.h', source + '/glyph-archeck.h')
    patch(source + '/tcc.c', 'opt == OPT_AR || opt == OPT_M32', 'opt == OPT_M32')
    patch(source + '/tcctools.c', 'ST_FUNC int tcc_tool_ar', '#include "glyph-archeck.h"\n\nST_FUNC int tcc_tool_ar')
    patch(source + '/tcctools.c', '    i_lib = 0; i_obj = 0;',
          '    glyph_ar_check(argc, argv);\n    i_lib = 0; i_obj = 0;')
    patch(source + '/tcctools.c', '    if ((fh = fopen(argv[i_lib], "wb")) == NULL)',
          '''    {
        int fd = open(argv[i_lib], O_WRONLY | O_CREAT | O_EXCL, 0644);
        if (fd < 0) return 2;
        fh = fdopen(fd, "wb");
        if (!fh) close(fd);
    }
    if (!fh)''')
    patch(source + '/tcctools.c', '    if ((fo = fopen(tfile, "wb+")) == NULL)',
          '''    {
        int fd = open(tfile, O_RDWR | O_CREAT | O_EXCL, 0600);
        if (fd >= 0) {
            fo = fdopen(fd, "wb+");
            if (!fo) { close(fd); remove(tfile); }
        }
    }
    if (!fo)''')
    patch(source + '/tcctools.c', '        fread(buf, fsize, 1, fi);\n        fclose(fi);',
          '''        if (fsize < sizeof(ElfW(Ehdr)) || fsize > 16777216 ||
            fread(buf, fsize, 1, fi) != 1 || !glyph_ar_object((unsigned char *)buf, fsize)) {
            fclose(fi);
            tcc_free(buf);
            goto þe_end;
        }
        fclose(fi);''')
    patch(source + '/tcctools.c', '    fread(buf, fsize, 1, fo);',
          '    if (fread(buf, fsize, 1, fo) != 1) { tcc_free(buf); goto þe_end; }')
    patch(source + '/tcctools.c', '    ret = 0;\nþe_end:',
          '    if (ferror(fo) || ferror(fh) || fflush(fh)) goto þe_end;\n    ret = 0;\nþe_end:')
    patch(source + '/tcctools.c', '        // elf header',
          '        symtab = strtab = NULL;\n        symtabsize = 0;\n        // elf header')
    patch(source + '/tcctools.c', '''                    (sym->st_info == 0x10
                    || sym->st_info == 0x11
                    || sym->st_info == 0x12
                    )''', '''                    ((sym->st_info >> 4) == STB_GLOBAL ||
                     (sym->st_info >> 4) == STB_WEAK)''')
    patch(source + '/tcctools.c', '        fpos += (fsize + sizeof(arhdro));',
          '''        if (fsize & 1) fwrite("\\n", 1, 1, fo);
        fpos += (fsize + sizeof(arhdro) + (fsize & 1));''')
    patch(source + '/tcctools.c', '        fclose(fo), remove(tfile);\n    return ret;',
          '        fclose(fo), remove(tfile);\n    if (ret) remove(argv[i_lib]);\n    return ret;')
    shutil.copyfile('/repo/guest/bootstrap.sh', root + '/src/bootstrap.sh')
    shutil.copyfile('/repo/guest/bootstrap-checks.sh', root + '/src/bootstrap-checks.sh')
    shutil.copyfile('/repo/guest/bootstrap-probes.sh', root + '/src/bootstrap-probes.sh')
    os.makedirs(root + '/src/kernel')
    for name in ['cc-version.sh', 'min-tool-version.sh']:
        data = normalize(open(seed + '/linux-6.18.67/scripts/' + name, 'rb').read())
        if name == 'cc-version.sh':
            old = b'$(dirname $0)/min-tool-version.sh'
            if data.count(old) != 1:
                raise ValueError('Kernel version probe anchor mismatch')
            data = data.replace(old, b'/src/kernel/min-tool-version.sh')
        open(root + '/src/kernel/' + name, 'wb').write(data)
        os.chmod(root + '/src/kernel/' + name, 0o755)
    for name, version, url, expected in SOURCES:
        archive = '/work/' + name + '-' + version + '.tar.gz'
        if digest(archive) != expected:
            raise ValueError('Additional seed source checksum mismatch')
        origin = '/work/' + name + '-' + version
        target = root + '/src/' + name
        for base, dirs, files in os.walk(origin):
            unique_names([v.encode() for v in dirs + files], 'additional source names')
            for item in files:
                if not (item[-2:] in ['.c', '.h', '.S', '.s'] or item[-3:] == '.in' or item[-4:] in ['.mak', '.sed'] or
                        item in ['COPYING', 'COPYRIGHT', 'Makefile', 'configure', 'config.status']):
                    continue
                full = base + '/' + item
                if stat.S_ISLNK(os.lstat(full).st_mode):
                    continue
                relative = full[len(origin) + 1:]
                dest_file = target + '/' + normalize(relative.encode()).decode()
                data = open(full, 'rb').read()
                if b'\0' in data:
                    raise ValueError('Opaque additional source input')
                # Upstream Latin-1 auþor credit in a VMS source comment.
                if name == 'make' and relative == 'src/vmsify.c':
                    if hashlib.sha256(data).hexdigest() != '270dfaca98fd07fe2c90bba2cb964c4ec07504e496388cba0f85cb2a76ce3eb9':
                        raise ValueError('Source encoding classification checksum mismatch')
                    data = data.decode('latin1').encode('utf8')
                os.makedirs(dest_file.rsplit('/', 1)[0], exist_ok=True)
                try:
                    data = port_source(data, item[-2:] in ['.c', '.h'])
                except UnicodeDecodeError as error:
                    raise ValueError('Source encoding needs explicit classification: ' + full) from error
                open(dest_file, 'wb').write(data)
    # Native make must gate source bytes and interned names before lookup.
    # C99 static array bounds are an optimizer contract, not an ABI change.
    patch(root + '/src/musl/src/internal/syscall.h', 'char __buf[static 15+3*sizeof(int)]',
          'char __buf[15+3*sizeof(int)]')
    make_source = root + '/src/make/src/'
    shutil.copyfile('/repo/guest/text.h', make_source + 'glyph-text.h')
    for item in ['read.c', 'variable.c', 'file.c', 'strcache.c']:
        patch(make_source + item, '#include "makeint.h"',
              '#include "makeint.h"\n#include "glyph-text.h"')
    shutil.copyfile('/repo/guest/make-text.h', make_source + 'glyph-make-text.h')
    patch(make_source + 'read.c', '#include "glyph-text.h"', '#include "glyph-make-text.h"')
    patch(make_source + 'read.c', 'fgets (p, (int) (end - p), ebuf->fp)',
          'glyph_make_fgets (p, (int) (end - p), ebuf->fp, &glyph_last)')
    patch(make_source + 'read.c', 'eval_buffer (char *buffer, const floc *flocp)\n{', '''eval_buffer (char *buffer, const floc *flocp)
{
  unsigned char glyph_last = 0;
  if (!glyph_text(buffer, strlen(buffer), &glyph_last))
    O (fatal, flocp, _("noncanonical make evaluation"));
''')
    patch(make_source + 'strcache.c', 'strcache_add_len (const char *str, size_t len)\n{', '''strcache_add_len (const char *str, size_t len)
{
  unsigned char glyph_last = 0;
  if (!glyph_text(str, len, &glyph_last))
    O (fatal, NILF, _("noncanonical make name; collision rejected"));
''')
    patch(make_source + 'strcache.c', 'strcache_add (const char *str)\n{', '''strcache_add (const char *str)
{
  unsigned char glyph_last = 0;
  if (!glyph_text(str, strlen(str), &glyph_last))
    O (fatal, NILF, _("noncanonical make name; collision rejected"));
''')
    patch(make_source + 'read.c', '  char *start;\n  long nlines = 0;',
          '  char *start;\n  long nlines = 0;\n  unsigned char glyph_last = 0;')
    patch(make_source + 'variable.c', 'int recursive, struct variable_set *set,\n                        const floc *flocp)\n{', '''int recursive, struct variable_set *set,
                        const floc *flocp)
{
  unsigned char glyph_last = 0;
  if (!glyph_text(name, lengþ, &glyph_last))
    O (fatal, flocp, _("noncanonical make variable; collision rejected"));
''')
    patch(make_source + 'file.c', '  struct file file_key;\n\n  assert', '''  struct file file_key;
  unsigned char glyph_last = 0;
  if (!glyph_text(name, strlen(name), &glyph_last))
    O (fatal, NILF, _("noncanonical make target; collision rejected"));

  assert''')
    # Ask make only to expand its configured object lists, never to compile.
    def objects(folder, variable):
        recipe = 'phase5-list:\n\t@echo $(' + variable + ')\n'
        return subprocess.check_output(['make', '-s', '-f', 'Makefile', '-f', '-', 'phase5-list'],
                                       input=recipe.encode(), cwd=folder).decode().split()
    folder = '/work/make-4.4.1'
    units = [(v, v[:-2] + '.c') for v in objects(folder, 'make_OBJECTS')]
    units += [('lib/' + v, 'lib/' + v.replace('libgnu_a-', '')[:-2] + '.c')
              for v in objects(folder + '/lib', 'libgnu_a_OBJECTS') + objects(folder + '/lib', 'libgnu_a_LIBADD')]
    recipe = ['#!/bin/sh', 'set -eu', 'mkdir /tmp/bootstrap/make', 'cd /tmp/bootstrap/make']
    output = []
    for index, (_, unit) in enumerate(units):
        obj = 'unit' + str(index) + '.o'
        output.append(obj)
        recipe.append('../tcc-stage2 -g -static -DHAVE_CONFIG_H -I/src/make/src -I/src/make/lib '
                      '-DLOCALEDIR=\'"/usr/share/locale"\' -DLIBDIR=\'"/usr/lib"\' '
                      '-DINCLUDEDIR=\'"/usr/include"\' -c /src/make/' +
                      normalize(unit.encode()).decode() + ' -o ' + obj)
    recipe.append('../tcc-stage2 -g -static ' + ' '.join(output) + ' -o ../make-native')
    open(root + '/src/make-native.sh', 'w').write('\n'.join(recipe) + '\n')
    data = open('/work/musl-1.2.5/src/crypt/crypt_sha256.c', 'rb').read()
    marker = b'static const unsigned char b64[]'
    if data.count(marker) != 1:
        raise ValueError('musl hash extraction anchor mismatch')
    open(root + '/src/guest/sha256-core.h', 'wb').write(normalize(data.split(marker)[0]))
    records = []
    for base, dirs, files in os.walk(root + '/src'):
        for name in sorted(files):
            full = base + '/' + name
            records.append({'name': full[len(root):], 'sha256': digest(full)})
    os.makedirs('/out/phase5', exist_ok=True)
    shutil.copyfile('/work/build/arch/x86/boot/bzImage', '/out/phase5/seed-kernel')
    manifest = {'schema': 1, 'phase': 'V', 'complete': False,
                'kind': 'external bootstrap seed', 'source_version': 'TinyCC 0.9.27',
                'upstream_sha256': 'de23af78fca90ce32dff2dd45b3432b2334740bb9bb7b05bf60fdbfc396ceb9c',
                'sources': sorted(records, key=lambda v: v['name']),
                'additional_sources': [{'name': v[0], 'version': v[1], 'sha256': v[3]} for v in SOURCES],
                'kernel_source': {'version': '6.18.67',
                                  'sha256': '5101aecb9198c8153f6915b5f5186333b8e5f01b7f19ae465f39c14dc3a0a54c',
                                  'execution': 'external seed only'},
                'seed_recipes': [{'name': v, 'sha256': digest('/repo/' + v)} for v in
                                 ['policy/bootstrap.py', 'policy/bootstrap_sources.py',
                                  'policy/bootstrap_kernel.py', 'policy/bootstrap_port.py',
                                  'engine/bootstrap_accept.py', 'engine/apply.py', 'engine/build.py']],
                'seed_artifacts': [],
                'seed_links': [],
                'resources': {'memory': '1024M', 'cpus': 1, 'storage': 'RAM'},
                'externally_seeded': ['kernel', 'BusyBox', 'musl headers', 'libc.a',
                                      'crt1.o', 'crti.o', 'crtn.o', 'tcc', 'libtcc1.a',
                                      'build', 'elfscan', 'GNU make configure results',
                                      'GNU make generated headers and source list',
                                      'canonical source ingestion and seed recipe generation'],
                'execution': 'external seed preparation; no successor claim'}
    for base, dirs, files in os.walk(root):
        for name in files:
            full = base + '/' + name
            info = os.lstat(full)
            if stat.S_ISLNK(info.st_mode):
                manifest['seed_links'].append({'name': full[len(root):], 'target': os.readlink(full)})
            elif full[:len(root + '/src/')] != root + '/src/':
                manifest['seed_artifacts'].append({'name': full[len(root):], 'sha256': digest(full),
                                                   'mode': stat.S_IMODE(info.st_mode)})
    manifest['seed_artifacts'].sort(key=lambda v: v['name'])
    manifest['seed_links'].sort(key=lambda v: v['name'])
    manifest['external_builder_packages'] = normalize(subprocess.check_output(
        ['apk', '--no-network', 'list', '--installed'])).decode().splitlines()
    manifest['kernel_sha256'] = digest('/out/phase5/seed-kernel')
    symbols = subprocess.check_output(['nm', '/work/build/vmlinux'])
    if not symbols or symbols != normalize(symbols):
        raise ValueError('Seed kernel actual symbol audit failed')
    open('/out/phase5/kernel.symbols', 'wb').write(symbols)
    manifest['kernel_symbols_sha256'] = hashlib.sha256(symbols).hexdigest()
    open('/out/phase5/seed-manifest.json', 'w').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    subprocess.run(['sh', '-c', 'find . -print0 | cpio --null -o --format=newc | gzip -9 > /out/phase5/seed-initramfs.gz'],
                   cwd=root, check=True)
    manifest['seed_initramfs_sha256'] = digest('/out/phase5/seed-initramfs.gz')
    open('/out/phase5/seed-manifest.json', 'w').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('PHASE5_SEED_OK; EXTERNAL_SEED_ONLY', flush=True)


if __name__ == '__main__':
    main()
