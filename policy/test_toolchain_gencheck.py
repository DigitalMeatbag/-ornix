"""Source grammar and independent negative gencheck pointer proofs."""
import os
import unittest

from toolchain_as import read_bytes, sha
from toolchain_evidence import Image
from toolchain_gencheck import DEFS, DECL, SYMBOL, definition_names, selected_definitions, table_proofs
import toolchain_proof as proof


class TreeSources(unittest.TestCase):
    def test_definitions_ignore_comments_and_literals(self):
        data = b'/* DEFTREECODE (IGNORED, 0) */\nDEFTREECODE (FIRST, "DEFTREECODE", 0, 0)\n'
        data += 'DEFTREECODE (ÞUNK, "x", 0, 0)\n'.encode()
        self.assertEqual(definition_names(data), [b'FIRST', 'ÞUNK'.encode()])
        for bad in (b'#if 0\n' + data + b'#endif\n', data + b'DEFTREECODE (123, 0)', b''):
            self.assertRaises(ValueError, definition_names, bad)

    def test_selection_is_exact(self):
        data = ('#include "' + DEFS[0] + '"\nEND_OF_BASE_TREE_CODES\n' +
                ''.join('#include "' + n + '"\n' for n in DEFS[1:])).encode()
        self.assertEqual(selected_definitions(data), list(DEFS))
        for bad in (data + b'#error unexpected\n', data.replace(b'END_OF_BASE_TREE_CODES', b''),
                    data + b'END_OF_BASE_TREE_CODES\n', data + b'#include "tree.def"\n'):
            self.assertRaises(ValueError, selected_definitions, bad)


@unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Retained native artifacts are needed')
class NativeTreeProof(unittest.TestCase):
    def setUp(self):
        root = os.environ['GLYPH_AS_FIXTURES'] + '/smallgen-139-31'
        self.data = read_bytes(root + '/guest/artifacts/gencheck')
        self.member = read_bytes(root + '/guest/artifacts/gencheck.o')
        self.names = [n for file in DEFS for n in definition_names(read_bytes(root + '/inputs/tree/gcc/' + file))]
        source = read_bytes(root + '/inputs/tree/gcc/gencheck.c')
        self.declaration = dict(archive='gcc-9.5.0.tar.xz', archive_sha256='fixture', archive_verified=True,
                                member='gcc-9.5.0/gcc/gencheck.c', member_sha256=sha(source), source_bytes=source,
                                text=DECL, declarator='tree_codes')

    def test_every_pointer_and_candidate_is_proven(self):
        records, table = table_proofs(self.data, self.member, self.names, self.declaration)
        self.assertEqual(table['entries'], 352)
        self.assertEqual(table['size'], 2824)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['status'], 'proven')
        self.assertEqual(records[0]['candidate']['file_offset'], 31008)
        self.assertEqual(records[0]['fields'][0]['index'], 180)
        self.assertEqual(table['slots'][180]['pointer'], 0x406854)

    def test_changed_source_slots_relocations_and_terminator_fail(self):
        args = (self.data, self.member, self.names, self.declaration)
        self.assertRaises(ValueError, table_proofs, self.data, self.member, self.names[:-1], self.declaration)
        names = list(self.names)
        names[0] = b'CHANGED_ENUM'
        self.assertRaises(ValueError, table_proofs, self.data, self.member, names, self.declaration)
        linked, obj = Image(self.data), Image(self.member)
        offset = linked.offset(proof.unique_object(linked, SYMBOL))
        for at in (offset, offset + 2823):
            changed = bytearray(self.data)
            changed[at] ^= 1
            self.assertRaises(ValueError, table_proofs, bytes(changed), *args[1:])
        symbol = proof.unique_object(obj, SYMBOL)
        changed = bytearray(self.member)
        changed[obj.offset(symbol)] = 1
        self.assertRaises(ValueError, table_proofs, self.data, bytes(changed), *args[2:])
        rela, = [v for v in obj.sections if v[1] == 4 and v[7] == symbol['section']]
        for delta in (8, 16):
            changed = bytearray(self.member)
            changed[rela[4] + delta] ^= 1
            self.assertRaises(ValueError, table_proofs, self.data, bytes(changed), *args[2:])
        for key, value in [('text', DECL + ' altered'), ('member_sha256', '0' * 64), ('archive_verified', False)]:
            declaration = dict(self.declaration, **{key: value})
            self.assertRaises(ValueError, table_proofs, *args[:3], declaration)


if __name__ == '__main__':
    unittest.main()
