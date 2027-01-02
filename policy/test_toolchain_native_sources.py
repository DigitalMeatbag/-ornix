"""Continuations 79 and 80 retain distinct raw and private generations."""
import os
import subprocess
import tempfile
import unittest
from toolchain_as import read_bytes
from toolchain_local_sources import dependency_rule
from toolchain_lexer_links import M4, M4_REPEAT, FLEX, FLEX_REPEAT, objects
from toolchain_lexer_native import TOOLS, REPEAT, tools
from toolchain_project import hooks
from toolchain_sdk_target import probe, remaining

BASE = os.environ.get('GLYPH_AS_FIXTURES')


class NativeTests(unittest.TestCase):
    def test_dependency_limit(self):
        prefix = b'x: '+b'a'*69
        self.assertEqual(dependency_rule(prefix+b' b c\n'), prefix+b' \\\n b c\n')
        self.assertEqual(dependency_rule(b'x: a \\\n b\n'), b'x: a b\n')

    def test_partial_edits(self):
        self.assertRaises((KeyError, ValueError), hooks, [])

    def test_policy(self):
        code, kinds = probe(['HAVE_SYS_RESOURCE_H', 'HAVE_ICONV', 'ICONV_CONST', 'HAVE_TLS'])
        self.assertEqual(kinds, ['include', 'declaration', 'signature', 'inherited'])
        self.assertIn(b'#include <sys/resource.h>', code)
        self.assertIn(b'puts("ICONV_CONST ");', code)
        self.assertRaises(KeyError, remaining, 'UNKNOWN')

    def test_condition(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            binary = scratch.name+'/adapter'
            subprocess.run(['gcc', '-Werror', '-Wall', '-O2', '/repo/guest/lexer-name.c', '-o', binary],
                           check=True)
            def run(mode, data):
                return subprocess.run([binary, mode], input=data, capture_output=True)
            name = 'GROUP_WIÞ_PARAMS\n'.encode()
            local = b'GROUP_OPTIONS\n'
            self.assertEqual(run('project', name*4).stdout, local*4)
            self.assertEqual(run('restore', local*3).stdout, name*3)
            for bad in (name*3, name*5, local+name*4, name*4+b'bad', name*4+local):
                self.assertEqual(run('project', bad).returncode, 2)
        finally:
            scratch.cleanup()

    @unittest.skipUnless(BASE and os.access((BASE or '')+'/lexer-406-185/guest/scanner-audit.json', os.F_OK),
                         'needs continuation 80')
    def test_disjoint_producers(self):
        for a, b in ((M4, M4_REPEAT), (FLEX, FLEX_REPEAT)):
            self.assertFalse(set(a) & set(b))
            self.assertTrue(objects(BASE, a) == objects(BASE, b))
        self.assertTrue(tools(BASE, TOOLS) == tools(BASE, REPEAT))
        for i in (405, 406):
            root = BASE+f'/lexer-{i}-185/guest/artifacts/'
            self.assertTrue(read_bytes(root+'flex') == tools(BASE, TOOLS)['flex.bin'])
