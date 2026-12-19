"""Configuration list validation and private generator behavior."""
import os
import subprocess
import tempfile
import unittest
from toolchain_wrapper import settings, compare, NAMES

MAKE = b"""host_xm_include_list=auto-host.h ansidecl.h
host_xm_defines=
target_cpu_default=
tm_include_list=options.h defaults.h config/arch.h
tm_p_include_list=tm-preds.h
tm_defines=A=1 B=A
"""


class Wrappers(unittest.TestCase):
    def test_invalid_lists(self):
        for original, change in [(b'options.h', b'../x.h'), (b'options.h', b'bad".h'),
                                 (b'options.h', b'defaults.h'), (b'A=1', b'B=2'),
                                 (b'A=1', b'A=1;'), (b'auto-host.h', b'auto-build.h'),
                                 (b'cpu_default=', b'cpu_default=2')]:
            self.assertRaises(ValueError, settings, MAKE.replace(original, change))
        self.assertRaises(ValueError, settings, MAKE + MAKE)

    def test_comparison(self):
        row = compare('config.h', 'þ'.encode(), bytes([116, 104]))
        self.assertTrue(row['canonical_equal'])
        self.assertFalse(row['raw_equal'])
        self.assertFalse(compare('tm.h', b'x', b'y')['canonical_equal'])

    def test_recipe(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = tmp.name
        stream = open(root + '/settings.h', 'xb')
        stream.write(settings(MAKE))
        stream.close()
        subprocess.run(['gcc', '-I.', '/repo/guest/config-wrapper.c', '-o', 'wrap'], cwd=root, check=True)
        self.assertEqual(subprocess.run(['./wrap', 'bconfig.h'], cwd=root).returncode, 2)
        self.assertEqual(sorted(os.listdir(root)), ['settings.h', 'wrap'])
        subprocess.run(['./wrap'], cwd=root, check=True)
        self.assertEqual(set(os.listdir(root)), set(NAMES) | {'settings.h', 'wrap'})
        stream = open(root + '/tm.h', 'rb')
        data = stream.read()
        stream.close()
        self.assertIn(b'# define B A', data)
        self.assertLess(data.index(b'insn-modes.h'), data.index(b'defaults.h'))
        self.assertNotEqual(subprocess.run(['./wrap'], cwd=root).returncode, 0)
