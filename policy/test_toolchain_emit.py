"""Emitter definitions must bind to a single inherited machine reference."""
import unittest
from glyph import normalize
import toolchain_emit as emit
import toolchain_rtl as rtl


class Emitter(unittest.TestCase):
    def test_binding(self):
        word = b'gen_kashif' + bytes([116, 104]) + b'i'
        call = b'emit_insn (' + normalize(word) + b' (x, lowpart_subreg (HImode, y)));\n'
        body = (b'\nrtx\n' + word + b' (rtx operand0 ATTRIBUTE_UNUSED,\n\trtx operand1 ATTRIBUTE_UNUSED,'
                b'\n\trtx operand2 ATTRIBUTE_UNUSED)\n{\n  return gen_rtx_ASHIFT (HImode, x, y);\n}\n')
        files = {'sse.md': emit.SHIFT + emit.MODES + b'\n' + call, 'i386.md': emit.OPS,
                 'insn-flags.h': b'extern rtx ' + word + b' (rtx, rtx, rtx);',
                 'insn-codes.h': b'CODE_FOR_' + word[4:] + b' = 1325,'}
        self.assertEqual(emit.binding(body + call, word, files)['code'], 1325)
        for k in files:
            self.assertRaises(ValueError, emit.binding, body + call, word, {**files, k: b''})
        for bad in (body, call, body + body + call, body + call + call,
                    body.replace(b'HImode', b'QImode') + call):
            self.assertRaises(ValueError, emit.binding, bad, word, files)

    def test_reject_overlapping_identifiers(self):
        name = b'gen_a' + bytes([116, 104])
        for data, error in [(name + b' ' + normalize(name), 'Canonical name collision'),
                            (b'"' + name + b'"', 'Unexpected change outside'),
                            (b'/* ' + name + b' */', 'Unexpected name comment')]:
            self.assertRaisesRegex(ValueError, error, emit.project, {emit.EMIT: data, emit.EXTRACT: b'x'}, {})

    def test_recipes(self):
        rows = rtl.steps(dict(rtl=dict(number=225, flags=['-O2'])))
        self.assertEqual([r[0] for r in rows], ['RTLLOG', 'RTLUNIT', 'RTLUNIT', 'RTLLINK', 'RTLLINK'])
        rows = rtl.steps(dict(rtl=dict(number=226, arguments='common.md target.md')))
        self.assertEqual([r[0] for r in rows[3:]], ['RTLGENERATE'] * 2 + ['RTLPROJECT'] * 2)
        for i, n in enumerate(emit.PROGRAMS):
            temp = 'tmp-' + n[3:] + '.c'
            self.assertEqual(rows[i+3][1], 'build/' + n + ' common.md target.md insn-conditions.md > ' +
                             temp + ' 2>> run.log')
            self.assertIn('./project < ' + temp, rows[i+5][1])
