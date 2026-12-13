"""Native archive, checksum and runtime gates."""
import os
import subprocess
import tempfile
import unittest

from bootstrap_evidence import extract_files
from toolchain_cc1 import checksum, commands, load, write
from toolchain_link_inputs import generator, selection, steps
from toolchain_relink import steps as relink_steps
from toolchain_support import relocate, reference


class NativeInputs(unittest.TestCase):
    def test_names(self):
        for k in ['../x', 'a"b', '/input', 'a b', '', bytes([84, 72]).decode()]:
            self.assertRaises(ValueError, generator, [k])

    def test_archive_limit(self):
        for name, size, message in [('libbackend.a', 38372416, 'Truncated'),
                                    ('libbackend.a', 41943041, 'Invalid artifact'),
                                    ('/tmp/libbackend.a', 38372416, 'Invalid artifact')]:
            data = ('FILE_BEGIN %s %d %s\n' % (name, size, '0' * 64)).encode()
            self.assertRaisesRegex(ValueError, message, extract_files, data, {name})

    def test_relocation(self):
        line = b'#include "/view/a.h"\n'
        self.assertEqual(relocate(line * 2, '/view/'), b'#include "/src/repro/v/a.h"\n' * 2)
        self.assertRaises(ValueError, relocate, line, '/view/')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_recipes(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        if not os.access(base + '/cycle-2.json', os.F_OK):
            self.skipTest('Missing cycle')
        _, originals, archives, rows = reference(base)
        self.assertEqual(set(originals), set(rows))
        self.assertEqual(len(archives['libgcc.a']), 3)
        recipes = {}
        for tool in ['cc1', 'cc1plus']:
            source = selection(base, tool)
            recipe = steps(source)
            self.assertTrue(all(len(cmd.encode()) < 800 for _, cmd, _ in recipe))
            self.assertEqual([k for key, _, k in recipe if key == 'RETURN'], list(source['archives']))
            self.assertEqual(recipe[-1][2], 'checksum.ii')
            self.assertNotIn('checksum.ii', source['checksum_args'])
            known = load(base + '/cycle-' + tool + '-link-2/inputs/projections.json')
            recipes[tool] = dict(steps=commands(known))
        sequence = relink_steps(dict(relink=recipes))
        self.assertEqual([k for k, _, _ in sequence], ['INSTALL'] * 5 +
                         ['ABSENT', 'CHECKSUM', 'RELINK', 'COMPARE'] * 2)
        for label, cmd, _ in sequence:
            self.assertLessEqual(len(cmd.encode()), 910 if label == 'RELINK' else 800)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_checksum_program(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        if not os.access(base + '/cycle-2.json', os.F_OK):
            self.skipTest('Missing cycle')
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = scratch.name
        md = selection(base, 'cc1')['members']['libiberty.a(f695.o)']
        names = ['a', 'b', 'c', 'a']
        write(folder + '/linksum.c', generator(names))
        subprocess.run(['gcc', '-no-pie', 'linksum.c', md['file'], '-o', 'linksum'], cwd=folder, check=True)
        for name, size in zip(names, [80, 4112, 4240]):
            result = subprocess.run(['./linksum'], cwd=folder, capture_output=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b'', b''))
            write(folder + '/' + name, name.encode() * size)
        result = subprocess.run(['./linksum'], cwd=folder, check=True, capture_output=True)
        self.assertEqual(result.stdout, ('extern const ' + checksum(folder, names)).encode())
        self.assertFalse(result.stderr)
        self.assertEqual(subprocess.run(['./linksum', 'extra'], cwd=folder).returncode, 1)
