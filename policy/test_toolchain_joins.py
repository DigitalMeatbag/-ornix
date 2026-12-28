"""Private generated name, data and exact-generation checks."""
import os
import shutil
import subprocess
import tempfile
import unittest

from glyph import normalize
import toolchain_join_proofs as proofs
import toolchain_joins as joins
import toolchain_rtl as rtl


class Joins(unittest.TestCase):
    def test_projection(self):
        pair = bytes([116, 104])
        data = b'#define HAVE_a' + pair + b' 1\nint gen_b' + pair + b' = CODE_FOR_c' + pair + b';\n'
        projected, counts, names = joins.project({'one': data})
        self.assertEqual(projected['one'], normalize(data))
        self.assertEqual(counts, {'one': 3})
        self.assertEqual(names, 5)
        self.assertEqual(joins.project(projected), (projected, {'one': 0}, names))

    def test_collision_across_files(self):
        name = b'CODE_FOR_a' + bytes([116, 104])
        self.assertRaises(ValueError, joins.project, {'a': name, 'b': normalize(name)})

    def test_non_identifier(self):
        name = b'HAVE_a' + bytes([84, 104])
        for bad in [b'"' + name + b'"', b'/*' + name + b'*/', b'// ' + name,
                    b'x' + name, bytes([0]), bytes([255]), b'\\u1234']:
            self.assertRaises(ValueError, joins.project, {'x': bad})

    def test_recipes(self):
        args = 'md/common.md md/config/i386/i386.md'
        rows = rtl.steps(dict(rtl=dict(number=224, arguments=args)))
        self.assertEqual([v[0] for v in rows[3:]], ['RTLGENERATE'] * 3 + ['RTLPROJECT'] * 4)
        self.assertIn('insn-conditions.md -htmp-opinit.h -ctmp-opinit.c', rows[5][1])
        for name in joins.RAW:
            cmd, = [v[1] for v in rows[6:] if name in v[2].split()]
            self.assertEqual(cmd, './project < ' + joins.temporary(name) + ' > ' + name + ' 2>> run.log')
        self.assertEqual(set(joins.RAW), set(joins.CANONICAL))

    def test_unproved_generation(self):
        for k in proofs.TABLES:
            self.assertRaises(ValueError, proofs.table, k, b'changed', b'', {}, '')

    @unittest.skipUnless(shutil.which('gcc'), 'C compiler needed')
    def test_declared_stream(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            src = __file__.rsplit(os.sep, 2)[0] + '/guest/md-project.c'
            exe = tmp.name + '/project'
            subprocess.run(['gcc', '-O2', '-Wall', '-Werror', src, '-o', exe], check=True, capture_output=True)
            pairs = b''.join(bytes([a, b, 32]) for a in range(1, 256) for b in range(1, 256))
            for data in [b'x' * 8191 + bytes([84, 72]) + pairs + b't', b'T', 'þÞtH'.encode()]:
                result = subprocess.run([exe], input=data, capture_output=True, check=True)
                self.assertEqual(result.stdout, normalize(data))
                self.assertFalse(result.stderr)
            self.assertNotEqual(subprocess.run([exe], input=bytes([0]), capture_output=True).returncode, 0)
        finally:
            tmp.cleanup()
