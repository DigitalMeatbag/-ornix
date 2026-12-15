"""Native GMP generator gates."""
import os
import tempfile
import unittest

from toolchain_generate import GENERATORS, differing_lines, plan, recorded_configuration, steps
from glyph import normalize


class Generate(unittest.TestCase):
    def test_recorded_configuration(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            folder = scratch.name + '/build/gmp'
            os.makedirs(folder)
            text = 'GMP_LIMB_BITS = 64\nGMP_NAIL_BITS = 0\nLIBM_FOR_BUILD = -lm\n'
            open(folder + '/Makefile', 'w').write(text)
            self.assertEqual(recorded_configuration(scratch.name),
                             dict(GMP_LIMB_BITS='64', GMP_NAIL_BITS='0', LIBM_FOR_BUILD='-lm'))
            open(folder + '/Makefile', 'w').write(text + 'GMP_LIMB_BITS = 32\n')
            self.assertRaisesRegex(ValueError, 'Missing recorded', recorded_configuration, scratch.name)
        finally:
            scratch.cleanup()

    def test_glyph_lines_are_reported(self):
        pair = bytes([84, 104])
        staged = b'/* ' + pair + b'is file */\nint x;\n'
        native = normalize(staged)
        self.assertEqual(differing_lines(native, staged), [1])
        self.assertIsNone(differing_lines(native + b'\n', staged))

    def test_steps_follow_þe_recorded_rules(self):
        source = dict(generate=dict(configuration=dict(GMP_LIMB_BITS='64', GMP_NAIL_BITS='0', LIBM_FOR_BUILD='-lm'),
                                    generators=[dict(program=p, libm=m, runs=[dict(mode=a, output=o, staged=s)
                                                                              for a, o, s in r])
                                                for p, m, r in GENERATORS]))
        result = steps(source)
        commands = [v[1] for v in result]
        self.assertIn('./gen-bases table 64 0 > mp_bases.c 2>> run.log', commands)
        self.assertIn('d=/src/repro && /usr/bin/gcc $d/gmp/gen-psqr.c -o gen-psqr -lm 2>> compile.log', commands)
        self.assertEqual(sum(v[0] == 'GENERATE' for v in result), 6)
        for cmd in commands:
            self.assertEqual(normalize(cmd.encode()), cmd.encode())

    def test_runs_use_new_numbers(self):
        self.assertRaisesRegex(ValueError, 'from 137', plan, '/nonexistent', 136)


if __name__ == '__main__':
    unittest.main()
