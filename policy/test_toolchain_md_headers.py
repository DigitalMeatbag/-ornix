"""Condition-dependent generator recipes and audit gates."""
import unittest
from unittest.mock import patch

from glyph import normalize
import toolchain_md_headers as headers
import toolchain_rtl as rtl


class MachineHeaders(unittest.TestCase):
    def test_build(self):
        rows = rtl.steps(dict(rtl=dict(number=221, flags=['-O2'])))
        self.assertEqual([r[0] for r in rows], ['RTLLOG'] + ['RTLUNIT'] * 4 + ['RTLLINK'] * 4)
        for i, n in enumerate(headers.PROGRAMS):
            self.assertIn('../../tree/gcc/' + n + '.c', rows[i + 1][1])
            link = rows[i + 5][1].split()
            self.assertEqual(link[4], n + '.o')
            self.assertEqual(link[5:16], ['/src/repro/' + k + '.o' for k in rtl.SUPPORT])
            self.assertEqual(link[16:19], ['/src/repro/libiberty.a', '-o', n])
        for _, cmd, files in rows:
            self.assertIn('compile.log', files.split())
            self.assertEqual(normalize(cmd.encode()), cmd.encode())
            self.assertLess(len(cmd), 840)

    def test_recorded_lines(self):
        for eol in ('\r\n', '\n'):
            self.assertEqual(headers.joined_log('a \\' + eol + '  b'), 'a b')
        self.assertEqual(headers.joined_log('a \\ b'), 'a \\ b')

    def test_execution(self):
        args = 'md/common.md md/config/i386/i386.md'
        rows = rtl.steps(dict(rtl=dict(number=222, arguments=args)))
        self.assertEqual(len(rows), 6)
        self.assertEqual(set(headers.REFERENCE), {r[2].split()[0] for r in rows[2:]})
        for n, (_, cmd, files) in zip(headers.PROGRAMS, rows[2:]):
            self.assertIn('build/' + n, rows[1][1])
            self.assertEqual(cmd, 'build/' + n + ' ' + args + ' insn-conditions.md > insn-' + n[3:] +
                             '.h 2>> run.log')
            self.assertIn('run.log', files.split())
        for n in ('genflags', 'gencodes', 'genopinit'):
            self.assertNotIn(n, headers.PROGRAMS)

    @patch.object(headers, 'elf_record', return_value={'passed': True})
    def test_deps(self, elf):
        files = {'build/gcc/insn-constants.h': b'', 'tree/gcc/toolchain-case.h': b'',
                 'tree/gcc/target-insns.def': b''}
        outputs = {'compile.log': b''}
        for n in headers.PROGRAMS:
            files[rtl.unit_source(n)] = b''
            deps = '/tmp/vb/' + n + '.o: ../../tree/gcc/' + n + '.c insn-constants.h'
            if n in headers.CASE:
                deps += ' ../../tree/gcc/toolchain-case.h'
            if n == 'gentarget-def':
                deps += ' ../../tree/gcc/target-insns.def'
            outputs[n + '.d'] = deps.encode()
            outputs[n + '.o'] = outputs[n] = b''
        self.assertTrue(headers.build_audit(outputs, files)['probe_passed'])
        for n in headers.PROGRAMS:
            k = n + '.d'
            for dep in outputs[k].split()[1:]:
                bad = {**outputs, k: outputs[k].replace(dep, b'')}
                self.assertRaises(ValueError, headers.build_audit, bad, files)
        self.assertFalse(headers.build_audit({**outputs, 'compile.log': b'warning'}, files)['probe_passed'])
        elf.return_value = {'passed': False}
        self.assertFalse(headers.build_audit(outputs, files)['probe_passed'])

    @patch.object(rtl, 'elf_record', return_value={'passed': True})
    def test_headers(self, elf):
        outputs = {k: k.encode() for k in headers.REFERENCE}
        pins = {k: rtl.sha(v) for k, v in outputs.items()}
        outputs.update({'layout': b'', 'layout.log': b'', 'run.log': b''})
        self.assertTrue(rtl.execution_audit(outputs, pins)['probe_passed'])
        for k in pins:
            self.assertFalse(rtl.execution_audit({**outputs, k: b'different'}, pins)['probe_passed'])
            self.assertRaises(ValueError, rtl.execution_audit, {**outputs, k: bytes([116, 104])}, pins)
