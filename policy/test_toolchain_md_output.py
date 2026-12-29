"""Instruction rows, generator references and opaque strings."""
import unittest
from glyph import normalize
import toolchain_md_output as output
import toolchain_rtl as rtl


class Output(unittest.TestCase):
    raw = b'abc' + bytes([116, 104])
    name = normalize(raw)

    def row(self, name, field):
        return b'\n  {\n    "' + name + b'",\n' + field + b'\n    &operand_data[0],\n  },'

    def test_internal(self):
        data = output.TABLE + self.row(b'*' + self.raw, b'    { 0 },') + b'\n};'
        files = {'insn-extract.c': b'    case 0:  /* *' + self.name + b' */\n'}
        projected, report = output.project(data, files)
        self.assertEqual(projected, normalize(data))
        self.assertFalse(report['functions'])
        self.assertRaises(ValueError, output.project, data, {'insn-extract.c': b''})

    def test_named(self):
        data = output.TABLE + self.row(self.raw, output.POINTER + self.raw + b' },') + b'\n};'
        files = {'insn-emit.c': b'\nrtx\ngen_' + self.name + b' (x)',
                 'insn-flags.h': b'extern rtx gen_' + self.name + b' (rtx);',
                 'insn-codes.h': b'CODE_FOR_' + self.name + b' = 0,'}
        projected, report = output.project(data, files)
        self.assertEqual(projected, normalize(data))
        self.assertEqual(report['functions'], [0])
        for n in files:
            self.assertRaises(ValueError, output.project, data, {**files, n: b''})
        self.assertRaises(ValueError, output.project, data.replace(b'gen_', b'bad_'), files)
        self.assertRaises(ValueError, output.project, data + b'\n"' + self.raw + b'"', files)

    def test_collision(self):
        row = self.row(self.raw, b'    { 0 },')
        data = output.TABLE + row + normalize(row) + b'\n};'
        self.assertRaisesRegex(ValueError, 'Canonical name collision', output.project, data, {})

    def test_commands(self):
        rows = rtl.steps(dict(rtl=dict(number=229, flags=['-O2'])))
        self.assertIn('genoutput.o', rows[-1][1])
        rows = rtl.steps(dict(rtl=dict(number=230, arguments='a.md b.md')))
        self.assertEqual(rows[3][1], 'build/genoutput a.md b.md insn-conditions.md > tmp-output.c 2>> run.log')
        self.assertIn('./project < tmp-output.c > insn-output.c', rows[4][1])
