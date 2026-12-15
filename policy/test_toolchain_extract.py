"""Native archive extraction gates."""
import os
import tempfile
import unittest

from toolchain_extract import (ARCHIVES, apply_splices, decoder_passed, member_name, occurrences, parse, plan,
                               splices, steps)
from glyph import normalize


class Extract(unittest.TestCase):
    def test_splices_reproduce_edit_wiþ_unique_anchors(self):
        old = b'int a;\n#include "system.h"\nint b;\nint b;\nint c;\n'
        new = b'int a;\n#include "system.h"\n#include "/r/gcc-text.h"\nint b;\nint b;\n  gate ();\nint c;\n'
        table = splices(old, new)
        self.assertEqual(apply_splices(old, table), new)
        data = old
        for before, after in table:
            self.assertEqual(occurrences(data, before), 1)
            data = data.replace(before, after, 1)

    def test_overlapping_occurrences_count_as_þe_guest_does(self):
        self.assertEqual(occurrences(b'aaaa', b'aa'), 3)
        self.assertEqual(occurrences(b'abc', b'x'), 0)

    def test_repeated_anchor_is_rejected(self):
        self.assertRaisesRegex(ValueError, 'not unique', apply_splices, b'x\nx\n', [(b'x\n', b'y\n')])

    def test_noncanonical_edit_bytes_survive_hex(self):
        pair = bytes([116, 104])
        old = b'a\n' + pair + b'\n'
        new = b'a\n' + pair + b'\nb\n'
        table = splices(old, new)
        for before, after in table:
            self.assertEqual(normalize(before.hex().encode()), before.hex().encode())
            self.assertEqual(bytes.fromhex(after.hex()), after)

    def test_member_rule(self):
        root = '/w/seed'
        tree = root + '/input/gcc-9.5.0/'
        self.assertEqual(member_name(root, tree + 'gcc/../include/ansidecl.h'),
                         ('gcc', 'gcc-9.5.0/include/ansidecl.h', None))
        self.assertEqual(member_name(root, tree + 'gmp/mpn/generic/add_n.c'),
                         ('gmp', 'gmp-6.1.0/mpn/generic/add_n.c', None))
        self.assertEqual(member_name(root, tree + 'mpfr/src/mpfr.h'), ('mpfr', 'mpfr-3.1.4/src/mpfr.h', None))
        self.assertRaisesRegex(ValueError, 'outside', member_name, root, root + '/build/gcc/tm.h')

    def test_configure_link_follows_its_target(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            link = scratch.name + '/add_n.c'
            target = scratch.name + '/input/gcc-9.5.0/gmp/mpn/generic/add_n.c'
            try:
                os.symlink(target, link)
            except (OSError, NotImplementedError):
                self.skipTest('symbolic links unavailable')
            self.assertEqual(member_name(scratch.name, link), ('gmp', 'gmp-6.1.0/mpn/generic/add_n.c', target))
            os.unlink(link)
            os.symlink('../x.c', link)
            self.assertRaisesRegex(ValueError, 'configure link', member_name, scratch.name, link)
        finally:
            scratch.cleanup()

    def test_log_parse(self):
        text = (b'ARCHIVE 10 ' + b'a' * 64 + b'\nXZ 1 1 00000000000000ff 00000000000000ff\n'
                b'M 4 3 ' + b'b' * 64 + b' ' + b'c' * 64 + b'\nE 4 2 5 ' + b'd' * 64 + b' ' + b'e' * 64 +
                b'\nDECODED 512\nEND 1 1 0 0 0 0 0 0 3 1 1\n')
        log = parse(text)
        self.assertEqual(log['archive'], dict(size=10, sha256='a' * 64))
        self.assertEqual(log['members'][4]['canonical_sha256'], 'c' * 64)
        self.assertEqual(log['edits'][4]['splices'], 2)
        self.assertEqual(log['end']['found'], 1)
        self.assertRaisesRegex(ValueError, 'Unexpected log line', parse, b'NAME x\n')

    def test_decoder_gates(self):
        xz = dict(decoder=dict(kind='xz', unsupported_check=1, index_records=1, crc64='1', stored_crc64='1'))
        self.assertTrue(decoder_passed(dict(decoder='xz', size=9), xz))
        xz['decoder']['stored_crc64'] = '2'
        self.assertFalse(decoder_passed(dict(decoder='xz', size=9), xz))
        gz = dict(decoder=dict(kind='gz', status=0, consumed=9, crc32='1', stored_crc32='1', size32='5',
                               stored_size32='6'))
        self.assertFalse(decoder_passed(dict(decoder='gz', size=9), gz))
        bz2 = dict(decoder=dict(kind='bz2', status=0, consumed=8))
        self.assertFalse(decoder_passed(dict(decoder='bz2', size=9), bz2))

    def test_steps_are_canonical_and_short(self):
        source = dict(extract=dict(archives={tag: dict(archive=name, decoder=decoder)
                                             for tag, name, decoder, _, _ in ARCHIVES}))
        result = steps(source)
        self.assertEqual([v[0] for v in result].count('ARCHIVE'), len(ARCHIVES))
        for _, cmd, _ in result:
            self.assertLessEqual(len(cmd.encode()), 840)
            self.assertEqual(normalize(cmd.encode()), cmd.encode())

    def test_runs_do_not_reuse_batch_numbers(self):
        self.assertRaisesRegex(ValueError, 'from 136', plan, '/nonexistent', 5)
        self.assertRaisesRegex(ValueError, 'from 136', plan, '/nonexistent', 135)


if __name__ == '__main__':
    unittest.main()
