"""Inherited input inventory classification."""
import unittest

from toolchain_inherited import producer, route


class Inherited(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(route('source', ['a'], None, 'x.h'), 'verified archive member')
        self.assertEqual(route('source', [], None, 'x.h'), 'unclassified')
        self.assertEqual(route('edited-source', ['a'], None, 'x.c'), 'recorded project edit of verified member')
        self.assertEqual(route('edited-source', [], None, 'x.c'), 'unverified edit')
        self.assertEqual(route('seed-sdk', [], b'', 'c++config.h'), 'libstdc++ configure output')
        self.assertEqual(route('host-system', [], None, 'unwind.h'), 'Alpine GCC 15.2.0 header')
        self.assertEqual(route('host-system', [], b'', 'alltypes.h'), 'musl generated header')
        self.assertEqual(route('build', [], None, 'gmp.h'), 'configure or generator output')

    def test_producers(self):
        cases = {'/b/gmp/mpn/../fac_table.h': 'GMP gen-* table programs',
                 '/b/gmp/mpn/mp_bases.c': 'GMP gen-* table programs',
                 '/h/insn-modes-inline.h': 'genmodes', '/h/gt-cp-pt.h': 'gengtype',
                 '/h/insn-recog.c': 'machine description generators',
                 '/b/gcc/pass-instances.def': 'awk or shell generation',
                 '/h/auto-host.h': 'configure or configuration script',
                 '/s/c++config.h': 'configure or configuration script',
                 '/h/c-target-hooks-def.h': 'genhooks', '/h/unknown.h': None}
        for file, family in cases.items():
            self.assertEqual(producer(file), family, file)


if __name__ == '__main__':
    unittest.main()
