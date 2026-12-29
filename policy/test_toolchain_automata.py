"""Native automaton recipes and exact C output."""
import unittest
from unittest.mock import patch
import toolchain_automata as automata
import toolchain_rtl as rtl


class Automata(unittest.TestCase):
    def test_library_order(self):
        rows = rtl.steps(dict(rtl=dict(number=231, flags=['-O2'])))
        self.assertEqual([r[0] for r in rows], ['RTLLOG', 'RTLUNIT', 'RTLLINK'])
        self.assertIn('genautomata.c', rows[1][1])
        self.assertIn('/src/repro/libiberty.a -lm -o genautomata ', rows[-1][1])
        prior = rtl.steps(dict(rtl=dict(number=229, flags=['-O2'])))
        self.assertNotIn(' -lm ', prior[-1][1])

    def test_command(self):
        rows = rtl.steps(dict(rtl=dict(number=232, arguments='a.md b.md')))
        self.assertEqual(rows[-1][1], 'build/genautomata a.md b.md insn-conditions.md > insn-automata.c 2>> run.log')
        self.assertEqual(rows[-1][2], 'insn-automata.c run.log')
        self.assertEqual(len(rows), 3)

    @patch.object(rtl, 'elf_record', return_value={'passed': True})
    def test_output(self, elf):
        data = b'int state;\n'
        pin = patch.object(automata, 'REFERENCE', {automata.FILE: rtl.sha(data)})
        pin.start()
        self.addCleanup(pin.stop)
        files = {'layout': b'', 'layout.log': b'', 'run.log': b'', automata.FILE: data}
        self.assertTrue(automata.execution_audit('', files)['probe_passed'])
        for k in ('layout.log', 'run.log', automata.FILE):
            self.assertFalse(automata.execution_audit('', {**files, k: b'x'})['probe_passed'])
        for bad in (bytes([0]), bytes([84, 72]), bytes([255])):
            self.assertRaises(ValueError, automata.execution_audit, '', {**files, automata.FILE: bad})

    def test_generation(self):
        self.assertRaises(ValueError, automata.numeric_record, '', b'changed')
