"""Regressions for generation-4 external link inventories."""
import os
import unittest

from toolchain_closure import parse, report, sha, verify


MAP = """Archive member included to satisfy reference by file (symbol)

../bfd/.libs/libbfd.a(hash.o)
                              hash.o (symbol)
/build/libctf/../libiberty/libiberty.a(xmalloc.o) hash.o (xmalloc)
/seed/lib/libc.a(exit.lo)     hash.o (exit)

LOAD hash.o
LOAD ../bfd/.libs/libbfd.a
LOAD /build/libctf/../libiberty/libiberty.a
LOAD /seed/lib/libc.a
"""


class Closure(unittest.TestCase):
    def test_folders_and_runtime(self):
        units, external = parse(MAP, '/build', 'binutils')
        self.assertEqual(units, [('binutils', 'hash.o'), ('bfd', 'hash.o'), ('libiberty', 'xmalloc.o')])
        self.assertEqual(external, ['/seed/lib/libc.a'])

    def test_unsupported_inputs(self):
        for changed in (MAP.replace('../bfd/', '/wrong/bfd/'), MAP.replace('hash.o)', 'hash.lo)'),
                        MAP.replace('LOAD hash.o', 'LOAD hash.o\nLOAD hash.o'),
                        MAP.replace('LOAD ../bfd/.libs/libbfd.a\n', ''), MAP + 'LOAD libnew.a\n'):
            self.assertRaises(ValueError, parse, changed, '/build', 'binutils')

    def test_binding(self):
        data = MAP.encode()
        expected = sha(b'original')
        item = dict(tool='ar', status=0, byte_identical=True, original_sha256=expected,
                    relinked_sha256=expected, map_sha256=sha(data))
        verify(item, expected, data)
        self.assertRaises(ValueError, verify, item, expected, data + b'\n')
        self.assertRaises(ValueError, verify, item, sha(b'changed'), data)
        for change in (dict(status=1), dict(byte_identical=False), dict(relinked_sha256='')):
            self.assertRaises(ValueError, verify, dict(item, **change), expected, data)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained generation-4 outputs')
    def test_retained(self):
        record = report(os.environ['GLYPH_AS_FIXTURES'])
        self.assertFalse(record['accepted'])
        self.assertEqual(record['missing_maps'], ['ar', 'ld', 'nm', 'objcopy', 'ranlib', 'readelf'])
        self.assertEqual(record['tools']['as']['shared'], 125)
        tool = record['tools']['objdump']
        self.assertEqual((len(tool['units']), tool['shared'], len(tool['additional'])), (126, 82, 44))
        self.assertIn(('opcodes', 'i386-dis.o'), tool['additional'])
        self.assertEqual(record['additional'], tool['additional'])
