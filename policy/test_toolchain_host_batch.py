"""Grouped probes must retain each decision and reject damaged evidence."""
import os
import unittest
from toolchain_as import load, read_bytes
from toolchain_autohost import steps
from toolchain_evidence import Image
import toolchain_host_batch as batch


class Batch(unittest.TestCase):
    def test_flags(self):
        units = [cmd for key, cmd, _ in steps(263) if key == 'GASBATCH']
        self.assertEqual(len(units), 23)
        self.assertIn('--64 --fatal-warnings', units[5])
        self.assertEqual(units[11], '/usr/bin/as -o a11.o /src/repro/a11.s 2> a11.log')
        for i in batch.NEGATIVE:
            self.assertIn(f'test ! -e a{i}.o', units[i])
        for i in range(12, 17):
            self.assertIn('--64 --32', units[i])
        self.assertIn('--compress-debug-sections=zlib-gnu', units[21])
        self.assertEqual(len(set(batch.ROWS)), 32)
        self.assertFalse(any(key == 'GASBATCH' for key, _, _ in steps(262)))

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained configure probes')
    def test_evidence(self):
        run = os.environ['GLYPH_AS_FIXTURES'] + '/autohost-263-124'
        info = load(run + '/inputs/projections.json')['autohost']['probe']
        files = {n: read_bytes(run + '/inputs/' + n) for n in os.listdir(run + '/inputs')}
        outputs = {n: read_bytes(run + '/guest/artifacts/' + n)
                   for n in os.listdir(run + '/guest/artifacts')}
        report = batch.audit(info, files, outputs)['checks']
        self.assertEqual(report['a1']['decoded']['advance'], 75040)
        self.assertEqual(report['a17']['decoded']['lines'], [[0, 2, 0, 7], [1, 3, 1, 0]])
        self.assertEqual(report['a10']['decoded']['views'], [0, 0])
        for i, label, offset in [(0, '.eh_frame', 49), (1, '.eh_frame', 42), (2, '.rela.eh_frame', 0),
                                 (3, '.debug_frame', 4), (4, '.stabstr', 18), (5, '.group', 4),
                                 (8, '.debug_line', 54), (10, '.data', 1), (17, '.debug_line', 42)]:
            data = bytearray(outputs[f'a{i}.o'])
            image = Image(data)
            data[image.sections[image.names.index(label)][4]+offset] ^= 1
            self.assertRaises(ValueError, batch.decode, i, bytes(data))
        for name in ('a9.log', 'a11.log', 'a13.o', 'a18.log', 'a21.log', 'h17.d', 'h48.log', 'h49.d',
                     'answers.in'):
            changed = dict(outputs)
            changed[name] = b'changed'
            self.assertRaises(ValueError, batch.audit, info, files, changed)
