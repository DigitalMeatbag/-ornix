"""Private generator inventory, command separation and byte equality."""
import os
import subprocess
import tempfile
import unittest

import toolchain_gtype as gt
from toolchain_cc1 import transport_batches

ROOT = '/work/toolchain/seed-abc_123'


class GeneratorTests(unittest.TestCase):
    def test_layout(self):
        self.assertIn('gt-þ.h'.encode(), gt.layout(ROOT, ['gt-þ.h']))
        for root in ('/', ROOT + '/..', ROOT + '"', ROOT + bytes([116, 104]).decode()):
            self.assertRaises(ValueError, gt.layout, root, ['a.h'])
        for names in ([], ['a.h', 'a.h'], ['../a.h'], ['a.h b.c'], [bytes([84, 72]).decode() + '.h']):
            self.assertRaises(ValueError, gt.layout, ROOT, names)

    def test_compare(self):
        for a, b, pos in ((b'a', b'a', None), (b'', b'a', 0), (b'ba', b'b', 1),
                          (b'ab', b'ac', 1), (bytes([116, 104]), 'þ'.encode(), 0)):
            result = gt.comparison(a, b)
            self.assertEqual(result['identical'], pos is None)
            self.assertEqual(result['first_difference'], pos)

    def test_build(self):
        steps = gt.steps(dict(gtype=dict(mode='build', root=ROOT, flags=[])))
        self.assertEqual(len(steps), 7)
        for unit, (_, cmd, products) in zip(gt.UNITS, steps):
            self.assertEqual('-fmacro-prefix-map=../../tree/gcc=' + ROOT + '/generator' in cmd,
                             unit == 'gengtype')
            self.assertIn(unit + '.c', cmd)
            self.assertIn(unit + '.d', products.split())
            self.assertIn(unit + '.o', steps[-1][1].split())
        self.assertRaises(ValueError, gt.plan, '', 149)

    def test_execute(self):
        names = ['gt-unit-%d.h' % i for i in range(116)]
        steps = gt.steps(dict(gtype=dict(mode='execute', root=ROOT, outputs=names)))
        self.assertEqual([k for k, _, _ in steps], ['LAYOUT', 'WRITE', 'EMPTY', 'READ', 'INVENTORY'])
        self.assertIn(' -w /tmp/vb/state', steps[1][1])
        self.assertIn(' -r /tmp/vb/state', steps[3][1])
        self.assertNotIn('inputs.list', steps[3][1])
        files = steps[-1][2].split()
        self.assertEqual(files, ['inventory.log'] + ['out/' + n for n in names])
        groups = transport_batches(files)
        self.assertGreater(len(groups), 1)
        self.assertEqual(sum(groups, []), sorted(files))

    def test_inventory(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = tmp.name
        os.mkdir(root + '/out')
        gt.put(root + '/layout.h', gt.layout(ROOT, ['a.h', 'b.c']))
        subprocess.run(['gcc', '-I.', '/repo/guest/gtype-layout.c', '-o', 'layout'], cwd=root, check=True)

        def check(mode, ok):
            result = subprocess.run(['./layout', mode], cwd=root, capture_output=True)
            self.assertEqual(result.returncode, 0 if ok else 1)

        check('empty', True)
        gt.put(root + '/out/a.h', b'a')
        check('empty', False)
        check('complete', False)
        name = root + '/out/b.c'
        os.symlink('a.h', name)
        check('complete', False)
        os.unlink(name)
        gt.put(name, b'')
        check('complete', False)
        os.unlink(name)
        gt.put(name, b'b')
        check('complete', True)
        gt.put(root + '/out/extra.h', b'x')
        check('complete', False)
