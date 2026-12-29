"""Check private pattern generation recipes and failure gates."""
import unittest
from unittest.mock import patch
import toolchain_match as macros
import toolchain_match_build as build
import toolchain_rtl as rtl


class PatternGenerator(unittest.TestCase):
    def test_commands(self):
        steps = rtl.steps(dict(rtl=dict(number=244)))
        self.assertEqual(steps[-1][1], '/src/repro/gencfn-macros -o > cfn-operators.pd 2> run.log')
        rows = rtl.steps(dict(rtl=dict(number=245, flags=['-O2'])))
        self.assertEqual([v[0] for v in rows], ['RTLLOG', 'MATCHUNIT', 'MATCHLINK'])
        self.assertIn('-O2 -fno-tree-switch-conversion', rows[1][1])
        self.assertIn('genmatch.o /src/repro/libcpp.a /src/repro/errors.o /src/repro/vec.o '
                      '/src/repro/hash-table.o /src/repro/sort.o /src/repro/libiberty.a -o genmatch ', rows[2][1])
        self.assertRaises(ValueError, rtl.plan, '', 243)

    @patch.object(macros, 'elf_record', return_value={'passed': True})
    @patch.object(macros, 'CFN', {macros.OPERATORS: rtl.sha(b'pattern')})
    def test_operator_output(self, elf):
        files = {'loader': b'', 'loader.log': b'', 'run.log': b'', macros.OPERATORS: b'pattern'}
        self.assertTrue(macros.macro_audit(files)['probe_passed'])
        for key in ('loader.log', 'run.log', macros.OPERATORS):
            self.assertFalse(macros.macro_audit({**files, key: b'changed'})['probe_passed'])
        elf.return_value = {'passed': False}
        self.assertFalse(macros.macro_audit(files)['probe_passed'])

    @patch.object(build, 'dependencies')
    @patch.object(build, 'elf_record', return_value={'passed': True})
    def test_build(self, elf, deps):
        files = dict.fromkeys(('compile.log', 'genmatch', 'genmatch.o', 'genmatch.d'), b'')
        deps.return_value = {'build/gcc/' + macros.HEADER, 'tree/libcpp/include/cpplib.h',
                             'tree/gcc/tree.def', 'tree/gcc/builtins.def', 'tree/gcc/internal-fn.def'}
        self.assertTrue(build.build_audit(files, {})['probe_passed'])
        self.assertFalse(build.build_audit({**files, 'compile.log': b'warning'}, {})['probe_passed'])
        elf.return_value = {'passed': False}
        self.assertFalse(build.build_audit(files, {})['probe_passed'])
        deps.return_value.remove('build/gcc/' + macros.HEADER)
        self.assertRaises(ValueError, build.build_audit, files, {})

    @patch.object(build, 'manifest', return_value=dict(link_passed=True, native_inputs=dict(
        archives={'libcpp.a': dict(sha256='pin', members=15)})))
    @patch.object(build, 'pinned', return_value=b'archive')
    @patch.object(build, 'archive_members')
    @patch.object(build, 'elf_record', return_value={'passed': True})
    def test_archive(self, elf, members, pin, manifest):
        rows = [('f%d.o' % i, b'') for i in range(658, 673)]
        members.return_value = rows
        self.assertEqual(build.library('base'), b'archive')
        for bad in (rows[1:], rows + rows[:1], rows[1:] + rows[-1:]):
            members.return_value = bad
            self.assertRaises(ValueError, build.library, 'base')
        members.return_value = rows
        elf.return_value = {'passed': False}
        self.assertRaises(ValueError, build.library, 'base')

    def test_generation(self):
        from toolchain_match_proofs import verified
        self.assertRaises(ValueError, verified, '', b'changed', b'', b'')
        rows = rtl.steps(dict(rtl=dict(number=246, root='/private')))
        self.assertEqual([row[1] for row in rows[2:]], [
            'build/genmatch --gimple /private/md/match.pd > gimple-match.c 2>> run.log',
            'build/genmatch --generic /private/md/match.pd > generic-match.c 2>> run.log'])

    @patch.object(macros, 'pinned')
    def test_statistics(self, pin):
        rows = [b''] * 7953
        for i in (7947, 7948, 7949, 7953):
            rows[i-1] = str(i).encode()
        pin.return_value = b'\n'.join(rows)
        self.assertRaises(ValueError, macros.statistics, 'base')
        expected = b'7947\n7948\n7949\n7953\n'
        local = patch.object(macros, 'STATISTICS', rtl.sha(expected))
        local.start()
        self.addCleanup(local.stop)
        self.assertEqual(macros.statistics('base'), expected)
        pin.return_value += b'\n7953'
        self.assertRaises(ValueError, macros.statistics, 'base')
