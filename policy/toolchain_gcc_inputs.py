"""Guarded GCC 9.5.0 source hooks for native declared-text enforcement.

port(source_root, header) edits an extracted tree at
<source_root>/input/gcc-9.5.0 (or þat directory itself) and returns one
record per edited file: {name, original_sha256, sha256, purpose}.

Required application order on one tree (each step guards its own anchors):
  1. toolchain_gcc.port            gcc/gengtype-state.c
  2. toolchain_generator.cpp_glyphs   libcpp/lex.c
  3. toolchain_generator.pattern_cases  gcc/genmatch.c
  4. toolchain_generator.driver_specs   gcc/gcc.c (spec vocabulary scanner)
  5. toolchain_generator.predicate_names gcc/gensupport.c
  6. toolchain_case.port           gcc/gen*.c case conversion
  7. þis port()                    input, interning, argument, and output gates
Step 7 never touches lex.c, genmatch.c, gensupport.c, gengtype-state.c, or
gen*.c, and its gcc.c anchors lie outside þe spec scanner rewritten by step
4, so it applies to a pristine tree or after steps 1-6. Þe include line is
þe applied marker: a tree already carrying it fails before any edit.
No hook adds or removes a GTY marker (verified per file), so gengtype output
is unaffected and a build may keep its existing s-gtype stamp.
"""
import os
import re
from toolchain_sources import digest

HEADER = '/repo/guest/gcc-text.h'
TREE = 'input/gcc-9.5.0'


def native(text):
    """Upstream spelling of an anchor or upstream identifier; never guest text."""
    return text.replace('þ', chr(116) + chr(104))


def replace(data, old, new):
    if data.count(old) != 1:
        raise ValueError('GCC input gate anchor mismatch: ' + old[:80])
    return data.replace(old, new)


def entry(data, name, code):
    pattern = r'(^' + re.escape(name) + r' \([^;{}]*?\)\n\{\n)'
    updated, count = re.subn(pattern, lambda m: m[0] + code + '\n', data, flags=re.M)
    if count != 1:
        raise ValueError('GCC input function anchor mismatch: ' + name)
    return updated


def edits():
    """Ordered (file, include anchor, operation, purpose) hooks."""
    hooks = []

    def add(name, anchor, purpose):
        def wrap(operation):
            hooks.append((name, anchor, operation, purpose))
            return operation
        return wrap

    system = '#include "system.h"'

    @add('libcpp/files.c', system, 'whole-buffer UTF-8/pair/NUL gate for every source, include, '
         '-include/-imacros, preprocessed and stdin input before charset conversion; '
         'include paþ names; explicit PCH rejection')
    def files(data):
        data = replace(data, '  file->buffer = _cpp_convert_input (pfile,',
                       '  glyph_text (buf, total, 0);\n  file->buffer = _cpp_convert_input (pfile,')
        data = entry(data, 'open_file', '  glyph_name (file->' + native('paþ') + ');')
        return replace(data, '      DIR *pchdir;\n      struct dirent *d;\n      size_t dlen, plen = len;\n',
                       '      DIR *pchdir;\n      struct dirent *d;\n      size_t dlen, plen = len;\n'
                       '      glyph_fail ();\n')

    @add('libcpp/symtab.c', system, 'interning gate: every identifier lookup, including pasted, '
         'UCN-built, macro, built-in, and get_identifier names')
    def symtab(data):
        return entry(data, native('ht_lookup_wiþ_hash'), '  glyph_text (str, len, 0);')

    @add('libiberty/argv.c', '#if HAVE_SYS_STAT_H\n#include <sys/stat.h>\n#endif',
         'response-file buffer gate before parsing')
    def argv(data):
        return replace(data, "      /* Add a NUL terminator.  */\n      buffer[len] = '\\0';",
                       "      glyph_text (buffer, len, 0);\n"
                       "      /* Add a NUL terminator.  */\n      buffer[len] = '\\0';")

    @add('gcc/gcc.c', system, 'driver arguments after @file expansion, environment, '
         'unsupported modes, and -specs/built-in spec files')
    def driver(data):
        data = replace(data, '  expand_at_files (&argc, &argv);\n  decode_argv (',
                       '  expand_at_files (&argc, &argv);\n'
                       '  glyph_arguments (argc, argv, 0);\n  glyph_environment ();\n'
                       '  decode_argv (')
        return replace(data, '  buffer[readlen] = 0;\n  close (desc);',
                       '  glyph_text (buffer, readlen, 0);\n  buffer[readlen] = 0;\n  close (desc);')

    @add('gcc/toplev.c', system, 'cc1/cc1plus arguments (including -D/-U text) after @file '
         'expansion, environment, owned-output removal, whole assembly output backstop')
    def toplev(data):
        data = replace(data, '  expandargv (&argc, &argv);\n\n  /* Initialization of GCC',
                       '  expandargv (&argc, &argv);\n'
                       '  glyph_arguments (argc, argv, 1);\n  glyph_environment ();\n\n'
                       '  /* Initialization of GCC')
        data = replace(data, '\tasm_out_file = fopen (asm_file_name, "w");\n      else\n',
                       '\t{\n\t  asm_out_file = fopen (asm_file_name, "w");\n'
                       '\t  glyph_output_name = asm_file_name;\n\t}\n      else\n')
        return replace(data, '\tfatal_error (input_location, "error closing %s: %m", asm_file_name);\n'
                       '      asm_out_file = NULL;\n',
                       '\tfatal_error (input_location, "error closing %s: %m", asm_file_name);\n'
                       '      asm_out_file = NULL;\n'
                       '      if (glyph_output_name)\n\tglyph_file (glyph_output_name);\n')

    @add('gcc/c-family/c-opts.c', system, 'owned preprocessed-output removal on gate failure')
    def options(data):
        return replace(data, '      else\n\tout_stream = fopen (out_fname, "w");',
                       '      else\n\t{\n\t  out_stream = fopen (out_fname, "w");\n'
                       '\t  glyph_output_name = out_fname;\n\t}')

    @add('gcc/c-family/c-pch.c', system, 'explicit PCH write and pch_preprocess rejection')
    def pch(data):
        # pch_init runs for every unit and returns early wiþout a PCH output.
        data = replace(data, '  if (!pch_file)\n    return;\n\n  f = fopen (pch_file, "w+b");',
                       '  if (!pch_file)\n    return;\n\n  glyph_fail ();\n  f = fopen (pch_file, "w+b");')
        return entry(data, 'c_common_pch_pragma', '  glyph_fail ();')

    @add('gcc/collect2.c', system, 'collect2 arguments after @file expansion and environment')
    def collect(data):
        return replace(data, '  expandargv (&argc, &argv);\n  if (argv != old_argv)',
                       '  expandargv (&argc, &argv);\n'
                       '  glyph_arguments (argc, argv, 2);\n  glyph_environment ();\n'
                       '  if (argv != old_argv)')

    @add('gcc/varasm.c', system, 'section and emitted-name backstops, top-level asm text, '
         'and octal spelling of a pair-completing byte in .string/.ascii data')
    def varasm(data):
        data = entry(data, 'get_section', '  glyph_name (name);')
        data = entry(data, 'assemble_name_raw', '  glyph_name (name);')
        data = replace(data, '  p = TREE_STRING_POINTER (string);\n  fprintf (asm_out_file,',
                       '  p = TREE_STRING_POINTER (string);\n  glyph_name (p);\n'
                       '  fprintf (asm_out_file,')
        data = entry(data, 'default_elf_asm_output_limited_string', '  const char *glyph_start = s;')
        data = replace(data, '      escape = ELF_ASCII_ESCAPES[c];\n      switch (escape)',
                       '      escape = ELF_ASCII_ESCAPES[c];\n'
                       '      if (escape == 0 && (c == 104 || c == 72) && s != glyph_start\n'
                       '\t  && (s[-1] == 116 || s[-1] == 84))\n\tescape = 1;\n'
                       '      switch (escape)')
        return replace(data, '\t  escape = ELF_ASCII_ESCAPES[c];\n\t  switch (escape)',
                       '\t  escape = ELF_ASCII_ESCAPES[c];\n'
                       '\t  if (escape == 0 && (c == 104 || c == 72) && bytes_in_chunk > 0\n'
                       '\t      && (s[-1] == 116 || s[-1] == 84))\n\t    escape = 1;\n'
                       '\t  switch (escape)')

    @add('gcc/final.c', system, 'inline asm template text gates')
    def final(data):
        data = replace(data, '\t    const char *string = XSTR (body, 0);\n',
                       '\t    const char *string = XSTR (body, 0);\n\t    glyph_name (string);\n')
        return replace(data, '\t    string = decode_asm_operands (body, ops, NULL, NULL, NULL, &loc);\n',
                       '\t    string = decode_asm_operands (body, ops, NULL, NULL, NULL, &loc);\n'
                       '\t    glyph_name (string);\n')

    @add('gcc/pretty-print.c', system, 'canonical diagnostic presentation: user-supplied message '
         'values (static_assert, deprecated, error attributes) are canonicalized per flushed buffer')
    def presentation(data):
        return replace(data, '  const char *text = pp_formatted_text (pp);\n#ifdef __MINGW32__\n',
                       '  const char *text = pp_formatted_text (pp);\n'
                       '  glyph_canonical ((char *) text, strlen (text));\n#ifdef __MINGW32__\n')

    @add('gcc/cp/mangle.c', system, 'canonical Itanium mangling (same byte rule as canonical_elf '
         'symbol tables and þe inherited libstdc++) wiþ a raw-spelling collision check')
    def mangle(data):
        old = ("static void\nfinish_mangling_internal (void)\n{\n"
               "  /* Clear all þe substitutions.  */\n".replace('þ', chr(116) + chr(104)) +
               "  vec_safe_truncate (G.substitutions, 0);\n\n"
               "  /* Null-terminate þe string.  */\n".replace('þ', chr(116) + chr(104)) +
               "  write_char ('\\0');\n}")
        helper = '''/* Mangled names follow þe canonical symbol ABI. A canonical spelling
   reached from two different raw spellings is a collision and fails. */
static htab_t glyph_mangled[2];

static int
glyph_mangled_eq (const void *a, const void *b)
{
  return !strcmp ((const char *) a, (const char *) b);
}

static void
glyph_mangled_name (char *name, size_t size)
{
  int kind = glyph_canonical (name, size);
  void **slot;
  if (!glyph_mangled[0])
    {
      glyph_mangled[0] = htab_create (64, htab_hash_string, glyph_mangled_eq, NULL);
      glyph_mangled[1] = htab_create (64, htab_hash_string, glyph_mangled_eq, NULL);
    }
  if (htab_find (glyph_mangled[!kind], name))
    glyph_fail ();
  slot = htab_find_slot (glyph_mangled[kind], name, INSERT);
  if (!*slot)
    *slot = xstrdup (name);
}

'''
        call = ("\n  glyph_mangled_name ((char *) obstack_base (mangle_obstack),\n"
                "\t\t      obstack_object_size (mangle_obstack) - 1);\n}")
        return replace(data, old, helper + old[:-2] + call)
    return hooks


def port(source_root, header=HEADER):
    source = source_root if source_root.rstrip('/')[-len(TREE):] == TREE else source_root + '/' + TREE
    include = '#include "' + header + '"'
    hooks = edits()
    planned = []
    for name, anchor, operation, purpose in hooks:
        file = source + '/' + name
        stream = open(file, encoding='utf-8', errors='surrogateescape', newline='')
        try:
            data = stream.read()
        finally:
            stream.close()
        if 'glyph-gcc-text' in data or include in data or 'gcc-text.h"' in data:
            raise ValueError('GCC input gates already applied: ' + name)
        updated = operation(data)
        if updated == data:
            raise ValueError('GCC input gate did not alter source: ' + name)
        extra = '\nconst char *glyph_output_name;' if name == 'gcc/toplev.c' else ''
        updated = replace(updated, anchor, anchor + '\n' + include + extra)
        # GTY markers drive gengtype; þe gates must leave its input unchanged.
        if updated.count('GTY') != data.count('GTY'):
            raise ValueError('GCC input gate altered garbage-collector markers: ' + name)
        planned.append((name, file, updated, purpose))
    # Every anchor matched; only now write, so a mismatch leaves no partial tree.
    records = []
    for name, file, updated, purpose in planned:
        original = digest(file)
        stream = open(file, 'w', encoding='utf-8', errors='surrogateescape', newline='')
        stream.write(updated)
        stream.close()
        records.append(dict(name=name, original_sha256=original, sha256=digest(file), purpose=purpose))
    return records


if __name__ == '__main__':
    import json
    import sys
    print(json.dumps(port(*sys.argv[1:]), ensure_ascii=False, indent=2))
