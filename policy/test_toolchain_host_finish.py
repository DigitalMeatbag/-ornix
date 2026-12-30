"""Check native configuration decisions and reject substituted evidence."""
import os
import unittest
from toolchain_as import load, read_bytes
from toolchain_autohost import steps
import toolchain_host_finish as finish


class Decisions(unittest.TestCase):
    def test_pipeline(self):
        recipe = steps(264)
        self.assertEqual(len(set(finish.ROWS)), 54)
        self.assertEqual(len(finish.steps()), 48)
        self.assertFalse(any(key == 'DECIDE' for key, _, _ in steps(263)))
        self.assertFalse(any('/src/repro/asm.in' in cmd for _, cmd, _ in recipe))
        self.assertTrue(any('objects < decided.in' in cmd for _, cmd, _ in recipe))
        for flag in finish.OPTIONS:
            self.assertTrue(any('/usr/bin/ld '+flag+' -o opt' in cmd and 'test ! -e' in cmd
                                for _, cmd, _ in recipe))

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs private guest artifacts')
    def test_replay(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base+'/autohost-264-128'
        info = load(run+'/inputs/projections.json')['autohost']['probe']

        def folder(name):
            root = run+'/'+name+'/'
            return {k: read_bytes(root+k) for k in os.listdir(root)}

        files = folder('inputs')
        outputs = folder('guest/artifacts')
        result = finish.audit(base, info, files, outputs)
        self.assertEqual(result, load(run+'/guest/autohost-audit.json')['finish'])
        self.assertEqual(len(result['artifacts']['e115']['proofs']), 16)
        for name in ('e10', 'e8.ii', 'e9.ii', 'ctype.log', 'e115', 'e116.o', 'e119.log', 'e129.d',
                     'e160.o', 'e172.log', 'e193.log', 'opt3.log', 'ldhelp.log', 'ldver.log', 'gc239.log',
                     'shared.so', 'arrays', 'frames', 'decided.in', 'decide.log', 'decisions'):
            self.assertRaises(ValueError, finish.audit, base, info, files, dict(outputs, **{name: b'changed'}))
        for n in finish.DECL:
            name = f'e{n}.cpp'
            changed = dict(files)
            changed[name] = files[name].replace(b'STDC_HEADERS 1', b'STDC_HEADERS 0')
            self.assertRaises(ValueError, finish.audit, base, info, changed, outputs)
