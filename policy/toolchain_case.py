"""Guard generator case conversions before canonical names are emitted."""
import re
from toolchain_generator import write
from toolchain_sources import digest


def port(source, header='/repo/guest/toolchain-case.h'):
    records = []

    def patch(name, edits):
        file = source + '/' + name
        data = open(file, 'rb').read()
        original = digest(file)
        include = b'#include "' + header.encode() + b'"'
        if include in data:
            return
        for old, new, amount in edits:
            if data.count(old) != amount:
                raise ValueError('Generator case anchor mismatch: ' + name)
            data = data.replace(old, new)
        anchor = b'#include "system.h"'
        if data.count(anchor) != 1:
            raise ValueError('Generator case include anchor mismatch')
        data = data.replace(anchor, anchor + b'\n' + include)
        write(file, data)
        records.append(dict(name=name, original_sha256=original, sha256=digest(file)))

    patch('genattr-common.c', [
        (b'  for (; *str; str++)\n    putchar (TOUPPER (*str));',
         b'  glyph_upper_span (stdout, str, strlen (str));', 1),
        (b'\t  while (tag != p)\n\t    putchar (TOUPPER (*tag++));',
         b'\t  glyph_upper_span (stdout, tag, p - tag);\n\t  tag = p;', 1)])
    patch('genattrtab.c', [
        (b'\tfor (p = string; *p; p++)\n\t  *p = TOUPPER (*p);',
         b'\tglyph_upper_name (string);', 1),
        (b'      fputc (TOUPPER (*str), outf);\n      str++;',
         b'      glyph_upper_span (outf, str, strlen (str));\n      str += strlen (str);', 1)])
    for name, variable in [('genemit.c', b'p1'), ('genpeep.c', b'p1'), ('genrecog.c', b'p')]:
        old = b'  for (' + variable + b' = GET_RTX_NAME (code); *' + variable + b'; ' + variable + b'++)\n    putchar (TOUPPER (*' + variable + b'));'
        patch(name, [(old, b'  glyph_upper_span (stdout, GET_RTX_NAME (code), strlen (GET_RTX_NAME (code)));', 1)])
    patch('genpreds.c', [
        (b'      while (code < codes)\n\t{\n\t  putchar (TOUPPER (*code));\n\t  code++;\n\t}',
         b'      glyph_upper_span (stdout, code, codes - code);\n      code = codes;', 2)])
    patch('genhooks.c', [
        (b'  for (p = ret; *p; p++)\n    *p = TOUPPER (*p);', b'  glyph_upper_name (ret);', 1)])
    patch('gentarget-def.c', [
        (b'  for (i = 0; name[i]; ++i)\n    upper_name[i] = TOUPPER (name[i]);\n  upper_name[i] = 0;',
         b'  strcpy (upper_name, name);\n  glyph_upper_name (upper_name);', 1)])
    return records
