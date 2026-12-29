"""Require pinned assembler recipes and exact native sections."""
import shutil
import subprocess
import tempfile
import unittest
from toolchain_autohost import steps
import toolchain_host_asm as asm


class Assembly(unittest.TestCase):
    def test_snippet(self):
        lines = ["    $as_echo 'ud2' > conftest.s", '#define HAVE_AS_IX86_UD2 1']
        log = ['configure:3: /root/binutils/as --64  -o conftest.o conftest.s >&5',
               'configure:6: $? = 0', 'configure:17: result: yes']
        args = ('/root', 1, 'HAVE_AS_IX86_UD2')
        self.assertEqual(asm.snippet(lines, log, *args), b'ud2\n')
        for bad in (log[:-1], log * 2, log[:1] + ['failed'] + log[2:]):
            self.assertRaises(ValueError, asm.snippet, lines, bad, *args)
        self.assertRaises(ValueError, asm.snippet, lines[:1], log, *args)

    def test_inputs(self):
        rows = [name.encode() + b' 999' for name in asm.NAMES]
        data = b'\n'.join(rows) + b'\n\n#undef TEST\n'
        result = asm.omit(data)
        self.assertNotIn(b'999', result)
        self.assertEqual(result.count(b'?'), 11)
        self.assertRaises(ValueError, asm.omit, data.replace(rows[0], b'UNKNOWN 1'))
        commands = steps(256)
        self.assertEqual(sum(row[0] == 'ASUNIT' for row in commands), 11)
        self.assertIn('< runtime.in', next(v[1] for v in commands if v[0] == 'RUNTEST'))

    @unittest.skipUnless(shutil.which('as'), 'Assembler required')
    def test_object(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            name = tmp.name + '/unit.o'
            subprocess.run(['as', '--64', '-mx86-used-note=yes', '-o', name], input=b'ud2\n', check=True)
            fd = open(name, 'rb')
            data = fd.read()
            fd.close()
            self.assertTrue(asm.inspect('unit.o', data, asm.TESTS[-1])['passed'])
            self.assertRaises(ValueError, asm.inspect, 'unit.o', data, asm.TESTS[0])
            bad = data.replace(b'GNU\0', b'BAD\0')
            self.assertRaises(ValueError, asm.inspect, 'unit.o', bad, asm.TESTS[-1])
        finally:
            tmp.cleanup()
