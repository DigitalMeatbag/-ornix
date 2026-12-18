"""Fixed generator interface, EOF and publication regressions."""
import os
import shutil
import subprocess
import tempfile
import unittest
from toolchain_recipe import DEFS, RECIPE, steps
from glyph import normalize


@unittest.skipUnless(shutil.which('gcc'), 'Host C compiler needed')
class Recipe(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.exe = self.temp.name + '/recipe'
        src = __file__.rsplit(os.sep, 2)[0] + '/guest/recipe.c'
        subprocess.run(['gcc', '-O2', '-Wall', '-Wextra', '-Werror', src, '-o', self.exe], check=True)

    def check(self, args, data, expected=None):
        r = subprocess.run([self.exe] + args, input=data, capture_output=True)
        self.assertEqual((r.returncode, r.stdout, r.stderr),
                         (2 if expected is None else 0, expected or b'', b''))

    def test_tree_selection(self):
        rows = [('#include "/src/repro/gcc/%s"\n' % n).encode() for n in DEFS[2:]]
        data = b''.join(rows)
        self.check(['tree'], data, data.replace(b'/src/repro/gcc/', b''))
        for bad in (data[:-1], data + rows[0], b''.join(reversed(rows)), data.replace(b'cp/', b'../')):
            self.check(['tree'], bad)

    def test_modes(self):
        for args in (['-f'], ['-i'], ['params', 'file'], ['--version'], ['tree', 'x'], ['-e', 'w file']):
            self.check(args, b'ok\n')
        self.assertNotIn('$', RECIPE)
        for _, cmd, _ in steps({}):
            self.assertEqual(cmd.encode(), normalize(cmd.encode()))

    def test_filter(self):
        self.check(['params'], b'# 1\n\n \n x#\n', b' \n x#\n')
        for data in (b'', b'\n', b'x', b'x\n#bad\x00\n', b'x' * 1048576 + b'\n'):
            self.check(['params'], data)
        for seq in ('þ', 'Þ', 'tH', '€', '𐀀'):
            raw = seq.encode()
            for i in range(1, len(raw)):
                data = b'x' * (8192-i) + raw + b'\n'
                self.check(['params'], data, data)
                self.check(['params'], data[:8192])
        for raw in (bytes([116,104]), bytes([84,104]), bytes([84,72]), b'\xff', b'\xc0\x80',
                    b'\xed\xa0\x80', b'\xf4\x90\x80\x80', b'\0'):
            for i in range(len(raw)):
                self.check(['params'], b'ok\n#' + b'x' * (8188-i) + raw + b'\n')
