"""Guard native repeat diagnostics and configuration provenance."""
import os
import unittest
from toolchain_as import load, read_bytes
from toolchain_config_consumers import GROUP
from toolchain_consume import BATCH
from toolchain_cxxconfig import stamp_values, STAMPS
from toolchain_gmp_abi import compiler_policy
from toolchain_edit_replay import transform, replay
from toolchain_host_finish import declaration, DECL
from toolchain_preprocess import REPEATS, BATCHES
from toolchain_repeat import divergence


class Repeats(unittest.TestCase):
    def test_duplicate(self):
        self.assertRaises(ValueError, transform, 'libcpp/files.c', b'#include "gcc-text.h"', 'x')
        self.assertRaises(ValueError, transform, 'unregistered.c', b'', 'x')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained archive')
    def test_edits(self):
        result = replay(os.environ['GLYPH_AS_FIXTURES'])
        self.assertEqual(result['splices'], 30)
        self.assertFalse(result['native'] or result['accepted'])

    def test_disjoint(self):
        pending = [n for group in REPEATS.values() for n in group]
        self.assertEqual(len(pending), 23)
        self.assertEqual(set(pending), set(range(906)) - {43, 44} - {n for group in BATCHES for n in group})
        self.assertEqual([BATCH[n] for n in GROUP], [120, 124, 31])
        self.assertEqual([BATCH[n] for n in GROUP.values()], [120, 124, 31])

    def test_join(self):
        old = b'# 1347 "unit.cc"\n"one two");\n'
        new = b'# 1349 "unit.cc"\n"one "\n"two");\n'
        result = divergence('f449.ii', old, new)
        self.assertEqual(result['joins'][0]['end'], 1350)
        for bad in (new.replace(b'two', b'too'), new.replace(b'1349', b'1348'),
                    new.replace(b'unit.cc', b'system.h')):
            self.assertRaises(ValueError, divergence, 'f449.ii', old, bad)

    def test_identity(self):
        old = b'# 652 "unit.cc"\nindent, "15.2.0");\n'
        self.assertRaises(ValueError, divergence, 'f364.ii', old, old)
        self.assertEqual(divergence('f364.ii', old, old.replace(b'15.2', b'9.5'))['line'], 652)

    def test_stamps(self):
        rule = b'stamp-%s:\n\techo %s > stamp-%s\n'
        data = b''.join(rule % (n.encode(), b'1' if n != 'float128' else
                                b"'define _GLIBCXX_USE_FLOAT128 1'", n.encode()) for n in STAMPS)
        self.assertEqual(len(stamp_values(data)), 7)
        for bad in (data+data, data.replace(b'echo 1', b'echo 2'), data[1:]):
            self.assertRaises(ValueError, stamp_values, bad)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained configuration')
    def test_config(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base + '/autohost-264-129/'
        answers = read_bytes(run+'guest/artifacts/answers.in')
        for n in DECL:
            self.assertEqual(declaration(n, answers), read_bytes(run+f'inputs/e{n}.cpp'))
            for bad in (answers.replace(b'ICONV_CONST ', b'ICONV_CONST'),
                        answers.replace(b'STDC_HEADERS 1', b'STDC_HEADERS 0', 1)):
                self.assertRaises(ValueError, declaration, n, bad)
        resolution = load(base+'/frontend-inputs-1/resolution.json')
        self.assertIn(b'-DNO_ASM', compiler_policy(resolution)[b'CFLAGS'])
        resolution['units'][486]['recipe']['flags'][-1] = '-g'
        self.assertRaises(ValueError, compiler_policy, resolution)
