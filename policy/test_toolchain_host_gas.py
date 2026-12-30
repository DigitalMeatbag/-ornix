"""Require exact configuration provenance and native GAS behavior."""
import os
import unittest
from toolchain_as import load, read_bytes
from toolchain_autohost import steps
from toolchain_evidence import Image
import toolchain_host_gas as gas


class Gas(unittest.TestCase):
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
