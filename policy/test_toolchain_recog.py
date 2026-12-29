"""Recognition labels, instruction numbers and native link order."""
import unittest
from unittest.mock import patch
from glyph import normalize
import toolchain_attrtab as tables
import toolchain_recog as recog
import toolchain_rtl as rtl


class Recognizer(unittest.TestCase):
    def test_return(self):
        raw = b'      return 23; /* *x' + bytes([116, 104]) + b'i */\n'
        reference = [normalize(raw.replace(b'      return 23; ', b'    case 23:  ').strip(b'\n'))]
        result, report = tables.project({'a': raw * 2}, reference, recog.RETURN)
        self.assertEqual(result['a'], normalize(raw * 2))
        self.assertEqual(report['codes'], {'23': '*xþi'})
        self.assertEqual(report['changes'], {'a': 2})
        for bad in (raw.replace(b'23', b'24'), raw.replace(b'return', b'goto'), raw.replace(b'x', b'z')):
            self.assertRaises(ValueError, tables.project, {'a': bad}, reference, recog.RETURN)
        self.assertRaises(ValueError, tables.project, {'a': raw}, reference)

    def test_link(self):
        rows = rtl.steps(dict(rtl=dict(number=233, flags=['-O2'])))
        self.assertEqual([v[0] for v in rows], ['RTLLOG', 'RTLUNIT', 'RTLUNIT', 'RTLLINK'])
        self.assertIn('inchash.c', rows[2][1])
        self.assertEqual(rows[2][2], 'inchash.o inchash.d compile.log')
        self.assertIn('/src/repro/errors.o inchash.o /src/repro/libiberty.a -o genrecog ', rows[3][1])
        self.assertEqual(rtl.extra_units(('genautomata',)), ())

    def test_execution(self):
        rows = rtl.steps(dict(rtl=dict(number=234, arguments='common.md i386.md')))
        self.assertEqual(rows[3][1], 'build/genrecog common.md i386.md insn-conditions.md > tmp-recog.c 2>> run.log')
        self.assertIn('./project < tmp-recog.c > insn-recog.c', rows[4][1])

    @patch.object(rtl, 'elf_record', return_value={'passed': True})
    def test_exact_statistics(self, elf):
        stats = b'Statistics for recog:\n'
        files = {'layout': b'', 'layout.log': b'', 'run.log': stats, 'product': b'C'}
        pins = {'product': rtl.sha(b'C')}
        self.assertFalse(rtl.execution_audit(files, pins)['probe_passed'])
        self.assertTrue(rtl.execution_audit(files, pins, stats)['probe_passed'])
        for data in (b'', stats + b'warning', stats[:-1], stats + stats):
            self.assertFalse(rtl.execution_audit({**files, 'run.log': data}, pins, stats)['probe_passed'])
        self.assertFalse(rtl.execution_audit({**files, 'layout.log': stats}, pins, stats)['probe_passed'])
