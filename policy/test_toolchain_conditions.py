"""Private condition table gates."""
import unittest
from unittest.mock import patch

import toolchain_conditions as cond
import toolchain_rtl as rtl


class Conditions(unittest.TestCase):
    def test_commands(self):
        rows = rtl.steps(dict(rtl=dict(number=219, flags=['-O2'])))
        self.assertIn(' -c build/gencondmd.c ', rows[1][1])
        self.assertIn('gencondmd.d', rows[1][2])
        self.assertIn('gencondmd.o /src/repro/libiberty.a', rows[2][1])
        rows = rtl.steps(dict(rtl=dict(number=220)))
        self.assertIn('/src/repro/gencondmd > insn-conditions.md 2> run.log', rows[-1][1])
        self.assertRaises(ValueError, rtl.plan, '', 215)

    @patch.object(cond, 'elf_record', return_value={'passed': True})
    def test_build(self, elf):
        names = cond.GENERATED + ('insn-constants.h', 'insn-modes.h', 'insn-modes-inline.h',
                                  'options.h', 'auto-host.h', 'tm.h', 'tm_p.h', 'gtype-desc.h',
                                  'bversion.h', 'bconfig.h')
        files = {'build/gcc/' + n: b'' for n in names}
        deps = '/tmp/vb/gencondmd.o: ' + ' '.join(names)
        outputs = {'gencondmd.d': deps.encode(), 'gencondmd.o': b'', 'gencondmd': b'', 'compile.log': b''}
        self.assertTrue(cond.build_audit(outputs, files)['probe_passed'])
        for n in names:
            bad = {**outputs, 'gencondmd.d': deps.replace(n, '').encode()}
            self.assertRaises(ValueError, cond.build_audit, bad, files)
        outputs['compile.log'] = b'warning'
        self.assertFalse(cond.build_audit(outputs, files)['probe_passed'])
        outputs['compile.log'] = b''
        elf.return_value = {'passed': False}
        self.assertFalse(cond.build_audit(outputs, files)['probe_passed'])

    @patch.object(cond, 'elf_record', return_value={'passed': True})
    def test_table(self, elf):
        data = b'(define_conditions [])\n'
        pin = patch.object(cond, 'CONDITIONS', cond.sha(data))
        pin.start()
        self.addCleanup(pin.stop)
        outputs = {'loader': b'', 'loader.log': b'', 'run.log': b'', 'insn-conditions.md': data}
        self.assertTrue(cond.execution_audit(outputs)['probe_passed'])
        for name in ('loader.log', 'run.log', 'insn-conditions.md'):
            self.assertFalse(cond.execution_audit({**outputs, name: b'changed'})['probe_passed'])
        for bad in (bytes([116, 104]), bytes([0]), bytes([255])):
            self.assertRaises(ValueError, cond.execution_audit, {**outputs, 'insn-conditions.md': bad})
        elf.return_value = {'passed': False}
        self.assertFalse(cond.execution_audit(outputs)['probe_passed'])
