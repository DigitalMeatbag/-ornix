"""Table projections are limited to verified instruction comments."""
import unittest
from glyph import normalize
import toolchain_attrtab as tables
import toolchain_rtl as rtl


class Tables(unittest.TestCase):
    line = b'    case 12:  /* *a' + bytes([116, 104]) + b'i */'

    def test_repeat(self):
        line = self.line
        raw = {'a': (line + b'\n') * 2, 'b': line + b'\n'}
        projected, report = tables.project(raw, [normalize(line)])
        self.assertEqual(projected, {k: normalize(v) for k, v in raw.items()})
        self.assertEqual(report, dict(codes={'12': '*aþi'}, labels=1, changes={'a': 2, 'b': 1}))

    def test_scope(self):
        line = self.line
        for bad in (line + b' extra', b'"' + line + b'"', line.replace(b'12', b'13'),
                    line.replace(b'case', b'block'), line + b'\n' + bytes([84, 72])):
            self.assertRaises(ValueError, tables.project, {'a': bad + b'\n'}, [normalize(line)])

    def test_collisions(self):
        line = self.line
        for second in (line.replace(b'12', b'13'), line.replace(b'*a', b'*b'), normalize(line)):
            raw = {'a': line + b'\n', 'b': second + b'\n'}
            self.assertRaises(ValueError, tables.project, raw, [normalize(line), normalize(second)])

    def test_recipes(self):
        rows = rtl.steps(dict(rtl=dict(number=227, flags=['-O2'])))
        self.assertEqual([v[0] for v in rows], ['RTLLOG', 'RTLUNIT', 'RTLLINK'])
        rows = rtl.steps(dict(rtl=dict(number=228, arguments='common.md i386.md')))
        self.assertEqual(rows[3][1], 'build/genattrtab common.md i386.md insn-conditions.md '
                         '-Atmp-attrtab.c -Dtmp-dfatab.c -Ltmp-latencytab.c 2>> run.log')
        self.assertEqual({v[2].split()[0] for v in rows[4:]}, set(tables.RAW))
