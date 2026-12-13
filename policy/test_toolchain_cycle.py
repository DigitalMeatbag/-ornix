"""Native frontend installation and second generation checks."""
import os
import tempfile
import unittest

from bootstrap_evidence import extract_files
from toolchain_as import digest, load, sha
from toolchain_cc1 import write
from toolchain_frontend_guest import balanced, FIRST_INDEX
from toolchain_install import companions, PREFIX
from toolchain_repro import check_native


class Cycle(unittest.TestCase):
    def test_native_only(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        names = {'cc1': '/cc1', 'cc1plus': '/cc1plus'}
        installed, choices = {}, {}
        for name, dest in names.items():
            file = scratch.name + dest
            write(file, name.encode())
            os.chmod(file, 0o700)
            installed[dest] = digest(file)
            choices[name] = [file, digest(file), digest(file)]
        pkg = dict(native_frontends=names, installed=installed)
        args = scratch.name, pkg, dict(installed_sha256=installed.copy())
        check_native(*args, choices)
        self.assertRaises(ValueError, check_native, *args, None)
        for i in (1, 2):
            altered = choices['cc1plus'].copy()
            altered[i] = sha(b'display')
            self.assertRaises(ValueError, check_native, *args, dict(choices, cc1plus=altered))
        os.remove(scratch.name + '/cc1')
        write(scratch.name + '/cc1', b'display')
        os.chmod(scratch.name + '/cc1', 0o700)
        self.assertRaises(ValueError, check_native, *args, choices)

    def test_artifact_limits(self):
        for name in ('cc1', 'cc1plus', PREFIX + 'cc1', PREFIX + 'cc1plus', '/tmp/cc1', 'cc1.o'):
            header = ('FILE_BEGIN %s 16777217 %s\n' % (name, '0' * 64)).encode()
            reason = 'Invalid artifact size' if name in ('/tmp/cc1', 'cc1.o') else 'Truncated'
            self.assertRaisesRegex(ValueError, reason, extract_files, header, {name})
            self.assertRaisesRegex(ValueError, 'Invalid artifact size', extract_files,
                                   header.replace(b'16777217', b'33554433'), {name})

    def test_balance(self):
        units = {k: dict(usage=dict(seconds=n)) for k, n in zip('dcba', [1, 2, 2, 3])}
        self.assertEqual(balanced(units, 2), [['a', 'd'], ['b', 'c']])

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_inputs(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        file = base + '/frontend-batch-07-2/objects.json'
        if not os.access(file, os.F_OK):
            self.skipTest('No native batches')
        self.assertEqual(digest(file), FIRST_INDEX)
        groups = balanced(load(file)['objects'])
        self.assertEqual(len(groups), 20)
        names = sum(groups, [])
        self.assertEqual(len(names), 904)
        self.assertEqual(len(set(names)), 904)
        self.assertFalse({'f043.ii', 'f044.ii'} & set(names))
        self.assertEqual(set(companions(base)), {'/usr/bin/g++', '/usr/bin/cpp', PREFIX + 'collect2'})

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_second_generation(self):
        from toolchain_cc1 import inventory, reproduced
        base = os.environ['GLYPH_AS_FIXTURES']
        index = base + '/cycle-2.json'
        if not os.access(index, os.F_OK):
            self.skipTest('No second generation')
        _, _, entries, _ = inventory(base)
        fresh = reproduced(base, base + '/native-pair-2', index, entries)
        self.assertEqual(len(fresh), 904)
        self.assertRaises(ValueError, reproduced, base, base + '/native-pair-2',
                          base + '/frontend-batch-07-2/objects.json', entries)
