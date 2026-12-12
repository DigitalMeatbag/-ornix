"""Verify external frontend archive membership and trace binding."""
import unittest
from toolchain_frontend_plan import parse


class Frontend(unittest.TestCase):
    def test_backend(self):
        data = (b'Archive\n\ninsn.o   reference\nlibcommon.a(opts.o) caller\n\n'
                b'LOAD c/c-lang.o\nLOAD libbackend.a\nLOAD libcommon.a\n')
        trace = b'c/c-lang.o\nlibbackend.a\ninsn.o\nlibcommon.a\n'
        record = parse(data, trace, '/clone')
        self.assertEqual(record['units'], [('gcc', 'c/c-lang.o'), ('gcc', 'insn.o'), ('gcc', 'opts.o')])
        self.assertRaises(ValueError, parse, data, trace.replace(b'insn.o\n', b''), '/clone')
        self.assertRaises(ValueError, parse, data.replace(b'opts.o', b'insn.o'), trace, '/clone')
        self.assertRaises(ValueError, parse, data + b'LOAD /alien/lib.a\n', trace, '/clone')
