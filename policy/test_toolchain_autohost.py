"""Configuration answer lineage and private substitution checks."""
import subprocess
import tempfile
import unittest
from glyph import normalize
from toolchain_autohost import project

STATUS = b'D["A"]=" 1"\nD["B"]=" "\nD["A"]=" 1"\n'
LOG = b'#define A 1\n#define B \n#define A 1\n'
TEMPLATE = b'# undef A\n#undef B\n#  undef C\n# define Z 1\n'


class Substitution(unittest.TestCase):
    def test_projection(self):
        data, raw, counts = project(TEMPLATE, STATUS, LOG)
        self.assertEqual(counts, dict(records=3, distinct=2, used=2, missing=1))
        self.assertEqual(data, b'A 1\nB \nA 1\n\n' + TEMPLATE)
        self.assertIn(b'# define A 1\n#define B \n/* #  undef C */\n# define Z 1\n', raw)

    def test_changed_answers(self):
        for status, log in ((STATUS, LOG[:-3]), (STATUS + b'D["A"]=" 2"\n', LOG + b'#define A 2\n'),
                            (STATUS, LOG.replace(b'A 1', b'A 2'))):
            self.assertRaises(ValueError, project, TEMPLATE, status, log)
        self.assertRaises(ValueError, project, b'#undef X extra\n', STATUS, LOG)
        self.assertRaises(ValueError, project, b'x' * 255, STATUS, LOG)

    def test_generator(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        exe = tmp.name + '/autohost'
        subprocess.run(['gcc', '-O2', '/repo/guest/autohost.c', '-o', exe], check=True)
        data, raw, _ = project(TEMPLATE + bytes([116, 104, 10]), STATUS, LOG)
        result = subprocess.run([exe], input=data, capture_output=True, check=True)
        self.assertEqual(result.stdout, normalize(raw))
        self.assertFalse(result.stderr)
        for bad in (b'A 1\nA 2\n\n#undef A\n', b'A 1\n', b'\n', b'X ' + b'x' * 255 + b'\n'):
            result = subprocess.run([exe], input=bad, capture_output=True)
            self.assertEqual((result.returncode, result.stdout), (2, b''))
