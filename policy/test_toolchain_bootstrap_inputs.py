"""Installed header evidence and generator input gates."""
import unittest

from toolchain_headers import parse_log, plan as header_plan, steps as header_steps
from toolchain_smallgen import (selected, remap_options, plan as generator_plan,
                                steps as generator_steps, case_edit, PROGRAMS, EXTRA, RUNS)
from toolchain_cc1 import commands


class BootstrapInputs(unittest.TestCase):
    def test_native_header_log_is_complete_and_unique(self):
        digest = 'ab' * 32
        data = ('0 7 ' + digest + '\n1 0 ' + digest + '\n').encode()
        self.assertEqual(parse_log(data, 2)[0], dict(size=7, sha256=digest))
        for bad in (data + data, data.splitlines()[0] + b'\n', data.replace(b'1 0 ', b'2 0 '),
                    data.replace(b'ab', b'zz', 1), data.replace(b'0 7 ', b'00 7 ')):
            self.assertRaises(ValueError, parse_log, bad, 2)
        self.assertRaises(UnicodeDecodeError, parse_log, bytes([255]), 1)

    def test_header_probe_reads_installed_files(self):
        source = dict(headers=dict(tools=['sh', 'gcc', 'awk']))
        result = header_steps(source)
        self.assertIn('./headers /src/repro/headers.list > headers.log', [v[1] for v in result])
        self.assertIn('test -x /usr/bin/$x', result[-1][1])
        self.assertNotIn('command -v', result[-1][1])
        self.assertEqual(commands(source), result)

    def test_source_selection_excludes_test_fixtures_and_extra_programs(self):
        for name in ('gcc/genmodes.c', 'gcc/errors.c', 'include/libiberty.h', 'gcc/config/i386/i386-modes.def'):
            self.assertTrue(selected(name), name)
        for name in ('gcc/testsuite/x.h', 'gcc/tree.c', 'gcc/Makefile.in', 'unknown/x.h'):
            self.assertFalse(selected(name), name)

    def test_native_options_preserve_semantics_and_reject_shell(self):
        result = remap_options(['-O2', '-DIN_GCC', '-DGENERATOR_FILE', '-std=gnu++98', '-I/old', '-Wall'], '/old')
        self.assertEqual(result[:4], ['-O2', '-DIN_GCC', '-DGENERATOR_FILE', '-std=gnu++98'])
        self.assertIn('-I../../tree/include', result)
        for bad in ('-DNAME=bad;id', '-DNAME=$HOME', '/usr/include'):
            self.assertRaises(ValueError, remap_options, [bad], '/old')

    def test_modes_are_generated_before_consumers(self):
        source = dict(smallgen=dict(recipes={p: dict(native=[]) for p in PROGRAMS + EXTRA},
                                    runs=[dict(program=p, args=a, output=o) for p, a, o in RUNS]))
        rows = generator_steps(source)
        consumer = next(i for i, (_, cmd, _) in enumerate(rows) if '-c ../../tree/gcc/gencheck.c ' in cmd)
        for product in ('insn-modes.h', 'insn-modes-inline.h'):
            generated = next(i for i, (_, cmd, _) in enumerate(rows)
                             if 'cp ' + product + ' /src/repro/build/gcc/' + product in cmd)
            self.assertLess(generated, consumer)
        self.assertEqual(commands(source), rows)

    def test_recorded_case_edit_is_guarded(self):
        raw = b'#include "system.h"\n  for (p = ret; *p; p++)\n    *p = TOUPPER (*p);\n'
        output = case_edit(raw, '/recipe/guest/toolchain-case.h')
        self.assertIn(b'  glyph_upper_name (ret);', output)
        self.assertIn(b'#include "/recipe/guest/toolchain-case.h"', output)
        self.assertRaises(ValueError, case_edit, raw + raw, '/recipe/guest/toolchain-case.h')
        self.assertRaises(ValueError, case_edit, output, '/recipe/guest/toolchain-case.h')

    def test_fresh_run_numbers_are_required(self):
        self.assertRaisesRegex(ValueError, 'from 138', header_plan, '/missing', 137)
        self.assertRaisesRegex(ValueError, 'from 139', generator_plan, '/missing', 138)


if __name__ == '__main__':
    unittest.main()
