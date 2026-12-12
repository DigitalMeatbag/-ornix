"""Guarded source hooks for experimental binutils input enforcement."""
import re
from toolchain_sources import digest


def port(source):
    records = []

    def edit(name, operation):
        file = source + '/' + name
        data = open(file).read()
        original = digest(file)
        updated = operation(data)
        if updated == data:
            raise ValueError('Input gate did not alter source: ' + name)
        anchor = '#include "as.h"' if name[:4] == 'gas/' else '#include "sysdep.h"'
        if name[:10] == 'libiberty/':
            anchor = '#include "libiberty.h"'
        if name in ['ld/ldlex.l', 'ld/ldlex.c']:
            anchor = '#include "bfd.h"'
        updated = replace(updated, anchor, anchor + '\n#include "/repo/guest/binutils-text.h"')
        open(file, 'w').write(updated)
        records.append(dict(name=name, original_sha256=original, sha256=digest(file)))

    def replace(data, old, new):
        if data.count(old) != 1:
            raise ValueError('Input boundary anchor mismatch: ' + old[:80])
        return data.replace(old, new)

    def entry(data, name, code):
        pattern = r'(^' + re.escape(name) + r' \([^;{}]*?\)\n\{\n)'
        updated, count = re.subn(pattern, lambda m: m[0] + code + '\n', data, flags=re.M)
        if count != 1:
            raise ValueError('Input function anchor mismatch: ' + name)
        return updated

    def argv(data):
        data = replace(data, 'filename = (*argvp)[i];',
                       'filename = (*argvp)[i];\n      gt_name (filename);')
        data = replace(data, 'buffer[len] = \'\\0\';',
                       'gt_text (buffer, len, 0);\n      buffer[len] = \'\\0\';')
        return data
    edit('libiberty/argv.c', argv)
    for name, tool in [('binutils/nm.c', 'nm'), ('binutils/objcopy.c', 'objcopy'),
                       ('binutils/objdump.c', 'objdump'), ('binutils/readelf.c', 'readelf'),
                       ('ld/ldmain.c', 'ld')]:
        edit(name, lambda d, tool=tool: replace(d, '  expandargv (&argc, &argv);',
             '  expandargv (&argc, &argv);\n  gt_arguments (argc, argv, "' + tool + '");'))
    edit('gas/as.c', lambda d: replace(d, '  expandargv (argcp, argvp);',
         '  expandargv (argcp, argvp);\n  gt_arguments (*argcp, *argvp, "as");'))
    edit('binutils/ar.c', lambda d: replace(d, '  if (bfd_init () != BFD_INIT_MAGIC)',
         '  gt_arguments (argc, argv, is_ranlib ? "ranlib" : "ar");\n\n  if (bfd_init () != BFD_INIT_MAGIC)'))
    edit('gas/input-file.c', lambda d: entry(replace(d, '\n  c = getc (f_in);',
         '\n  f_in = gt_source (f_in);\n  c = getc (f_in);'), 'input_file_open', '  gt_name (filename);'))
    edit('bfd/opncls.c', lambda d: entry(d, 'bfd_fopen', '  gt_name (filename);'))
    edit('ld/ldfile.c', lambda d: entry(d, 'ldfile_open_command_file', '  gt_name (name);'))
    edit('bfd/targets.c', lambda d: replace(d,
         '  if (targname == NULL || strcmp (targname, "default") == 0)',
         '  if (targname && strcmp (targname, "default") && strcmp (targname, "elf64-x86-64")) gt_fail ();\n\n'
         '  if (targname == NULL || strcmp (targname, "default") == 0)'))

    def symbols(data):
        for name in ['save_symbol_name', 'symbol_find_exact_noref', 'symbol_find_noref']:
            data = entry(data, name, '  gt_name (name);')
        return data
    edit('gas/symbols.c', symbols)

    def lexer(data):
        data = entry(data, 'lex_push_file', '  file = gt_source (file);')
        return entry(data, 'lex_redirect', '  gt_name (string);')
    edit('ld/ldlex.l', lexer)
    # Release tarballs carry generated scanners; keep þe exact same hooks.
    edit('ld/ldlex.c', lexer)

    def hashes(data):
        for name in ['bfd_hash_lookup', 'bfd_hash_insert']:
            data = entry(data, name, '  gt_name (string);')
        return data
    edit('bfd/hash.c', hashes)
    edit('bfd/elf-strtab.c', lambda d: entry(d, '_bfd_elf_strtab_add', '  gt_name (str);'))

    gate = '''  if (bfd_read_p (abfd)) {
    ufile_ptr size = bfd_get_file_size (abfd);
    file_ptr saved = bfd_tell (abfd);
    unsigned char *buffer;
    if (size > GT_LIMIT || saved < 0 || bfd_seek (abfd, 0, SEEK_SET)) gt_fail ();
    buffer = malloc (size ? size : 1);
    if (!buffer || bfd_read (buffer, size, abfd) != size) gt_fail ();
    gt_binary (buffer, size, 0);
    free (buffer);
    if (bfd_seek (abfd, saved, SEEK_SET)) gt_fail ();
  }'''
    edit('bfd/format.c', lambda d: entry(d, 'bfd_check_format_matches', gate))
    edit('bfd/elf.c', lambda d: replace(d, '  return (char *) shstrtab;',
         '  if (shstrtab) gt_text (shstrtab, i_shdrp[shindex]->sh_size, 1);\n  return (char *) shstrtab;'))
    edit('bfd/archive.c', lambda d: replace(d,
         "      ared->filename[namelen] = '\\0';\n    }\n\n  return ared;",
         "      ared->filename[namelen] = '\\0';\n    }\n\n  gt_name (ared->filename);\n  return ared;"))
    edit('binutils/readelf.c', lambda d: replace(d,
         '  if (fread (armag, SARMAG, 1, filedata->handle) != 1)',
         '  gt_binary_file (filedata->handle);\n\n  if (fread (armag, SARMAG, 1, filedata->handle) != 1)'))
    return records
