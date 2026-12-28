"""Bounded private machine-description generation."""
import unittest
from unittest.mock import patch

from glyph import normalize
import toolchain_md as md


class MachineBuild(unittest.TestCase):
    def test_reserved_run(self):
        self.assertRaises(ValueError, md.plan, '', 212)

    def test_dependencies(self):
        files = {'tree/gcc/read-md.c': b'', 'build/gcc/bconfig.h': b''}
        data = b'/tmp/vb/read-md.o: ../../tree/gcc/read-md.c \\\n bconfig.h /usr/include/stdio.h\n'
        self.assertEqual(md.dependencies('read-md', data, files), sorted(files))
        for bad in (data.replace(b'.o:', b'.x:'), data.replace(b'bconfig.h', b'missing.h'),
                    data.replace(b'../../tree/gcc/read-md.c', b''),
                    data.replace(b'/usr/include', b'/usr/../tmp'),
                    data.replace(b'bconfig.h', bytes([116, 104]))):
            self.assertRaises(ValueError, md.dependencies, 'read-md', bad, files)

    def test_commands(self):
        rows = md.steps(dict(machine=dict(flags=['-O2'])))
        self.assertEqual(rows[0], ['MDLOG', ': > compile.log', 'compile.log'])
        self.assertEqual([r[0] for r in rows[1:]], ['MDUNIT'] * 5 + ['MDLINK'] * 3)
        for label, command, products in rows[1:]:
            self.assertEqual(normalize(command.encode()), command.encode())
            self.assertIn('compile.log', products.split())
            if label == 'MDLINK':
                self.assertIn('read-md.o errors.o /src/repro/libiberty.a', command)
            else:
                self.assertIn('-MD -MF', command)

    def test_execution_commands(self):
        args = 'md/common.md md/config/i386/i386.md'
        rows = md.steps(dict(machine=dict(number=214, arguments=args)))
        self.assertEqual([v[0] for v in rows], ['MDLOG', 'MDLAYOUT'] + ['MDGENERATE'] * 3)
        for row, tool, output in zip(rows[2:], md.PROGRAMS, md.OUTPUTS):
            self.assertEqual(row[1], '/src/repro/' + tool + ' ' + args + ' > ' + output + ' 2>> run.log')
            self.assertEqual(row[2].split(), [output, 'run.log'])

    @patch.object(md, 'elf_record', return_value={'passed': True})
    def test_execution_gate(self, helper):
        files = {k: k.encode() for k in md.OUTPUTS}
        expected = {k: md.sha(v) for k, v in files.items()}
        files.update({'layout': b'', 'layout.log': b'', 'run.log': b''})
        guard = patch.object(md, 'OUTPUT_HASHES', expected)
        guard.start()
        self.addCleanup(guard.stop)
        self.assertTrue(md.audit_execution(files)['probe_passed'])
        for key in md.OUTPUTS + ('layout.log', 'run.log'):
            changed = {**files, key: files[key] + b'x'}
            self.assertFalse(md.audit_execution(changed)['probe_passed'])
        for bad in (bytes([84, 72]), bytes([255]), bytes([0])):
            self.assertRaises(ValueError, md.audit_execution, {**files, 'mddeps.mk': bad})
        helper.return_value = {'passed': False}
        self.assertFalse(md.audit_execution(files)['probe_passed'])
