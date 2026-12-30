"""Require exact configuration provenance and native GAS behavior."""
import os
import struct
import unittest
from toolchain_as import load, read_bytes
from toolchain_autohost import steps
from toolchain_evidence import Image
import toolchain_host_gas as gas


class Gas(unittest.TestCase):
    def test_sections(self):
        rows = steps(262)
        units = [v[1] for v in rows if v[0] == 'GASUNIT'][-3:]
        self.assertEqual([v.split()[1:3] for v in units],
                         [['--64', '-o'], ['--64', '--fatal-warnings'], ['--64', '--fatal-warnings']])
        self.assertEqual([v[2].split()[0] for v in rows if v[0] in ('MAPOBJ', 'ASUNIT', 'GASUNIT')
                          and v[2][:4] == 'test'], [f'test{i}.o' for i in range(22)])
        self.assertEqual(sum(v[0] == 'ASVERSION' for v in rows), 1)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained section objects')
    def test_section_evidence(self):
        run = os.environ['GLYPH_AS_FIXTURES'] + '/autohost-262-121'
        info = load(run + '/inputs/projections.json')['autohost']['probe']
        files = {n: read_bytes(run + '/guest/artifacts/' + n)
                 for _, _, products in gas.steps(3, 262) for n in products.split()}
        report = gas.audit(info, files, 3, 262)
        self.assertEqual(report['skipped'], [23823, 23891])
        self.assertEqual(report['checks']['HAVE_AS_LEB128']['payload'], '04800a8e78')
        for name, label, field in [('test8.o', '.data', None), ('test9.o', 'foo1', 11),
                                   ('test10.o', '.rodata.str', 8), ('test10.o', '.rodata.str', 56)]:
            data = bytearray(files[name])
            image = Image(data)
            i = image.names.index(label)
            table, = struct.unpack_from('<Q', data, 40)
            pos = image.sections[i][4] if field is None else table + 64*i + field
            data[pos] ^= 1
            self.assertRaises(ValueError, gas.audit, info, dict(files, **{name: bytes(data)}), 3, 262)
        for name in ('version.log', 'as.log'):
            self.assertRaises(ValueError, gas.audit, info, dict(files, **{name: b'warning'}), 3, 262)

    def test_trace(self):
        test = (1, 2, 'WEAK', '.weak', '.weak foobar')
        lines = ['checking assembler for .weak', "    $as_echo '.weak foobar' > conftest.s"]
        lines += [''] * 19 + ['$as_echo "#define HAVE_GAS_WEAK 1" >>confdefs.h']
        log = ['configure:1: checking assembler for .weak',
               'configure:4: /root/binutils/as --64  -o conftest.o conftest.s >&5',
               'configure:7: $? = 0', 'configure:18: result: yes']
        self.assertEqual(gas.snippet(lines, log, '/root', test), b'.weak foobar\n')
        for bad in (log * 2, log[:-1], log[:2] + ['warning'] + log[2:]):
            self.assertRaises(ValueError, gas.snippet, lines, bad, '/root', test)
        self.assertRaises(ValueError, gas.snippet, lines, log, '/foreign', test)

    def test_order(self):
        rows = steps(261)
        objects = [v[2].split()[0] for v in rows if v[0] in ('MAPOBJ', 'ASUNIT', 'GASUNIT')]
        self.assertEqual(objects, [f'test{i}.o' for i in range(8)] + ['witness.o'] +
                         [f'test{i}.o' for i in range(8, 19)])
        self.assertFalse(any(v[0] == 'GASUNIT' for v in steps(260)))

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs retained GAS objects')
    def test_retained(self):
        run = os.environ['GLYPH_AS_FIXTURES'] + '/autohost-261-119'
        info = load(run + '/inputs/projections.json')['autohost']['probe']
        files = {n: read_bytes(run + '/guest/artifacts/' + n)
                 for _, _, products in gas.steps(3) for n in products.split()}
        self.assertEqual(list(gas.audit(info, files, 3)['checks']), gas.NAMES)
        for name, section, offset in [('test5.o', '.symtab', 32), ('witness.o', '.data', 8),
                                      ('witness.o', '.symtab', 28), ('witness.o', '.rela.data', 8)]:
            data = bytearray(files[name])
            image = Image(data)
            data[image.sections[image.names.index(section)][4] + offset] ^= 1
            self.assertRaises(ValueError, gas.audit, info, dict(files, **{name: bytes(data)}), 3)
        for name, bad in [('as.log', b'warning'), ('test3.o', files['test4.o'])]:
            self.assertRaises(ValueError, gas.audit, info, dict(files, **{name: bad}), 3)
