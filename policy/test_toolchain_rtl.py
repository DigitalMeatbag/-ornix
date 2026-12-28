"""Private RTL prerequisites, recipes and audit gates."""
import unittest
from unittest.mock import patch

from glyph import normalize
import toolchain_rtl as rtl


class Rtl(unittest.TestCase):
    def test_bounded(self):
        self.assertRaises(ValueError, rtl.plan, '', 215)

    @patch.object(rtl, 'elf_record', return_value={'passed': True})
    def test_minimum_requires_clean_execution(self, elf):
        data = b'/* minimum */\n'
        pin = patch.object(rtl, 'MINIMUM', rtl.sha(data))
        pin.start()
        self.addCleanup(pin.stop)
        files = {'loader': b'', 'loader.log': b'', 'run.log': b'', rtl.MIN_FILE: data}
        self.assertTrue(rtl.mode_audit(files)['probe_passed'])
        for name in ('loader.log', 'run.log', rtl.MIN_FILE):
            self.assertFalse(rtl.mode_audit({**files, name: b'changed'})['probe_passed'])
        for bad in (bytes([255]), bytes([116, 104]), bytes([0])):
            self.assertRaises(ValueError, rtl.mode_audit, {**files, rtl.MIN_FILE: bad})
        elf.return_value = {'passed': False}
        self.assertFalse(rtl.mode_audit(files)['probe_passed'])

    def test_private_mode_command(self):
        rows = rtl.steps(dict(rtl=dict(number=216)))
        self.assertEqual(rows[-1][1], '/src/repro/genmodes -m > min-insn-modes.c 2> run.log')
        self.assertIn('run.log', rows[0][2])

    def test_build_commands(self):
        rows = rtl.steps(dict(rtl=dict(number=217, flags=['-O2'])))
        self.assertEqual([v[0] for v in rows], ['RTLLOG'] + ['RTLUNIT'] * 13 + ['RTLLINK'] * 2)
        for label, cmd, files in rows:
            self.assertEqual(normalize(cmd.encode()), cmd.encode())
            self.assertLess(len(cmd), 840)
            self.assertIn('compile.log', files.split())
            if label == 'RTLLINK':
                self.assertIn('min-insn-modes.o gensupport.o print-rtl.o', cmd)
                self.assertIn('/src/repro/libiberty.a', cmd)
        self.assertIn(' -c min-insn-modes.c ', next(cmd for _, cmd, _ in rows if ' -c min-' in cmd))

    def test_source_names(self):
        self.assertEqual(rtl.unit_source('sort'), 'tree/gcc/sort.cc')
        self.assertEqual(rtl.unit_source('min-insn-modes'), 'build/gcc/min-insn-modes.c')
        self.assertEqual(rtl.unit_source('genpreds'), 'tree/gcc/genpreds.c')

    def test_execution_commands(self):
        args = 'md/common.md md/config/i386/i386.md'
        rows = rtl.steps(dict(rtl=dict(number=218, arguments=args)))
        self.assertEqual([v[0] for v in rows], ['RTLLOG', 'RTLLAYOUT'] + ['RTLGENERATE'] * 4)
        self.assertEqual({row[2].split()[0] for row in rows[2:]}, set(rtl.REFERENCE))
        for label, cmd, products in rows[2:]:
            self.assertEqual(cmd.split()[0], 'build/genconditions' if 'gencondmd.c' in products else 'build/genpreds')
            self.assertIn(args, cmd)
            self.assertIn('run.log', products)
            self.assertEqual(normalize(cmd.encode()), cmd.encode())

    @patch.object(rtl, 'elf_record', return_value={'passed': True})
    def test_exact_execution(self, elf):
        data = {k: k.encode() for k in rtl.REFERENCE}
        pin = patch.object(rtl, 'REFERENCE', {k: rtl.sha(v) for k, v in data.items()})
        pin.start()
        self.addCleanup(pin.stop)
        files = {**data, 'layout': b'', 'layout.log': b'', 'run.log': b''}
        self.assertTrue(rtl.execution_audit(files)['probe_passed'])
        for name in [*data, 'layout.log', 'run.log']:
            self.assertFalse(rtl.execution_audit({**files, name: b'changed'})['probe_passed'])
        for bad in (bytes([255]), bytes([84, 72]), bytes([0])):
            self.assertRaises(ValueError, rtl.execution_audit, {**files, 'tm-preds.h': bad})
        elf.return_value = {'passed': False}
        self.assertFalse(rtl.execution_audit(files)['probe_passed'])
