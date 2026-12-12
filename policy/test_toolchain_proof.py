"""Exact proof engine: positive proofs and independent negative regressions."""
import copy
import os
import shutil
import struct
import subprocess
import tempfile
import unittest
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
import toolchain_proof as proof

PAIR = bytes([116, 104])
CAP = bytes([84, 104])
TABLE = b'''const unsigned short glyph_table[4] = {1, 0x6854, 2, 3};
const char glyph_target[] __attribute__((section(".glyphtarget"))) = "abc";
const char *const glyph_pointers[2] = {glyph_target + 1, glyph_target};
extern const char glyph_weak[] __attribute__((weak));
struct glyph_pair { const char *p; unsigned short v; };
const struct glyph_pair glyph_mixed[1] = {{glyph_weak, 0x6854}};
struct glyph_operand { const char *predicate; const char *constraint; unsigned mode : 16; char strict_low; };
static const struct glyph_operand glyph_operands[2] = {{glyph_target, glyph_target + 1, 1, 0},
                                                       {glyph_target, glyph_target, 0x6854, 1}};
const void *const glyph_keep_operands = glyph_operands;
const char *glyph_single = glyph_target + 1;
void (*glyph_handler) (void) = (void (*) (void)) (glyph_target + 1);
struct glyph_dis { const char *name; struct { void (*rtn) (void); int bytemode; } op[2]; unsigned int req; };
static const struct glyph_dis glyph_dis_table[][2] = {
  {{0, {{(void (*) (void)) (glyph_target + 1), 1}, {0, 0x6854}}, 0}, {0, {{0, 0}, {0, 0}}, 0}}};
const void *const glyph_keep_dis = glyph_dis_table;
void glyph_start(void) { for (;;) { } }
'''


def build(folder, source, extra=(), pie=False):
    stream = open(folder + '/glyph.c', 'wb')
    stream.write(source)
    stream.close()
    subprocess.run(['gcc', '-c', '-O0', '-fPIE' if pie else '-fno-PIE', '-fno-asynchronous-unwind-tables',
                    'glyph.c', '-o', 'glyph.o'], cwd=folder, check=True)
    subprocess.run(['gcc', '-nostdlib'] + (['-static-pie'] if pie else ['-static', '-no-pie']) +
                   ['-Wl,-e,glyph_start',
                    '-Wl,--section-start=.glyphtarget=0x406873', '-Wl,-Map=glyph.map']
                   + list(extra) + ['glyph.o', '-o', 'glyph'], cwd=folder, check=True)
    return (read(folder + '/glyph'), read(folder + '/glyph.o'),
            proof.parse_map(read(folder + '/glyph.map').decode()))


def read(file):
    stream = open(file, 'rb')
    data = stream.read()
    stream.close()
    return data


def declaration(source, text, declarator):
    return dict(archive='synþetic', archive_sha256='0' * 64, archive_verified=True,
                member='glyph.c', member_sha256=sha(source), source_bytes=source,
                text=text, declarator=declarator)


@unittest.skipUnless(shutil.which('gcc'), 'A host C compiler is needed to build exact fixtures')
class ExactProofs(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='glyph-proof-')
        self.data, self.obj, self.rows = build(self.folder, TABLE)

    def tearDown(self):
        shutil.rmtree(self.folder)

    def candidate(self, symbol):
        found = [v for v in data_candidates(self.data) if v['objects'] == [symbol]]
        self.assertTrue(found)
        return found[0]

    def table_claim(self):
        reconstruction = struct.pack('<4H', 1, 0x6854, 2, 3)
        return dict(kind='table', symbol='glyph_table', artifact_sha256=sha(self.data),
                    reconstruction=reconstruction, reconstruction_sha256=sha(reconstruction),
                    layout=proof.scalar_layout(2, 4, 'unsigned short'),
                    input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)),
                    declaration=declaration(TABLE, 'const unsigned short glyph_table[4] = {1, 0x6854, 2, 3};',
                                            'glyph_table'))

    def pointer_claim(self):
        return dict(kind='relocated', symbol='glyph_pointers', artifact_sha256=sha(self.data),
                    layout=dict(element_size=8, count=0, fields=[
                        dict(name='pointer', offset=0, size=8, kind='pointer')]),
                    input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)),
                    declaration=declaration(TABLE, 'const char *const glyph_pointers[2]', 'glyph_pointers'))

    def assertFails(self, data, candidate, claim, rows=None):
        result = proof.prove(data, candidate, claim, self.rows if rows is None else rows)
        self.assertEqual(result['status'], 'failed', result)
        return result

    def patched(self, offset, value):
        data = bytearray(self.data)
        data[offset:offset + len(value)] = value
        return bytes(data)

    def test_table_candidate_is_proven_as_numeric_field(self):
        candidate = self.candidate('glyph_table')
        result = proof.prove(self.data, candidate, self.table_claim(), self.rows)
        self.assertEqual(result['status'], 'proven', result)
        self.assertEqual(result['classification'], 'numeric table field')
        self.assertEqual([v['index'] for v in result['fields']], [1, 1])
        self.assertEqual(result['fields'][0]['value'], 0x6854)
        self.assertEqual(result['input']['name'], 'glyph.o')

    def test_pointer_candidates_are_proven_by_relocations(self):
        found = [v for v in data_candidates(self.data) if v['objects'] == ['glyph_pointers']]
        # Only þe glyph_target + 1 slot (0x406874) holds a candidate pair.
        self.assertEqual(len(found), 1)
        for candidate in found:
            result = proof.prove(self.data, candidate, self.pointer_claim(), self.rows)
            self.assertEqual(result['status'], 'proven', result)
            self.assertEqual(result['classification'], 'relocated pointer')
            self.assertEqual(result['relocations'][0]['type'], 'R_X86_64_64')
            self.assertEqual(result['relocations'][0]['target']['kind'], 'placed')
            self.assertEqual(result['relocations'][0]['addend'], 1)
            self.assertEqual(result['relocations'][0]['stored'], 0x406874)

    def test_changed_artifact_hash_fails(self):
        claim = self.table_claim()
        claim['artifact_sha256'] = '0' * 64
        self.assertFails(self.data, self.candidate('glyph_table'), claim)
        claim = self.pointer_claim()
        claim['artifact_sha256'] = '0' * 64
        self.assertFails(self.data, self.candidate('glyph_pointers'), claim)

    def test_changed_candidate_offset_fails(self):
        for symbol, claim in [('glyph_table', self.table_claim()), ('glyph_pointers', self.pointer_claim())]:
            candidate = dict(self.candidate(symbol))
            candidate['file_offset'] += 1
            self.assertFails(self.data, candidate, claim)
            candidate = dict(self.candidate(symbol))
            candidate['virtual_address'] += 2
            candidate['file_offset'] += 2
            self.assertFails(self.data, candidate, claim)

    def test_changed_extent_fails(self):
        image = Image(self.data)
        symbol = proof.unique_object(image, 'glyph_table')
        tables = [s for s in image.sections if s[1] == 2]
        for at in range(tables[0][4], tables[0][4] + tables[0][5], 24):
            if struct.unpack_from('<Q', self.data, at + 8)[0] == symbol['value'] and \
                    struct.unpack_from('<Q', self.data, at + 16)[0] == symbol['size']:
                data = self.patched(at + 16, struct.pack('<Q', 6))
        claim = self.table_claim()
        claim['artifact_sha256'] = sha(data)
        candidate = dict(self.candidate('glyph_table'))
        self.assertFails(data, candidate, claim)
        claim = self.table_claim()
        claim['layout'] = proof.scalar_layout(2, 3)
        self.assertFails(self.data, self.candidate('glyph_table'), claim)

    def test_changed_field_or_index_layout_fails(self):
        claim = self.table_claim()
        claim['layout'] = dict(element_size=4, count=2, fields=[dict(name='low', offset=0, size=2, kind='numeric')])
        self.assertFails(self.data, self.candidate('glyph_table'), claim)
        claim = self.table_claim()
        claim['layout'] = dict(element_size=2, count=4, fields=[dict(name='value', offset=0, size=2, kind='pointer')])
        self.assertFails(self.data, self.candidate('glyph_table'), claim)
        claim = self.pointer_claim()
        claim['layout'] = dict(element_size=8, count=0, fields=[dict(name='value', offset=0, size=8, kind='numeric')])
        self.assertFails(self.data, self.candidate('glyph_pointers'), claim)
        claim = self.pointer_claim()
        claim['layout'] = dict(element_size=16, count=0, fields=[dict(name='p', offset=8, size=8, kind='pointer')])
        self.assertFails(self.data, self.candidate('glyph_pointers'), claim)

    def test_changed_payload_bytes_fail(self):
        claim = self.table_claim()
        claim['reconstruction'] = struct.pack('<4H', 1, 0x6854, 2, 4)
        claim['reconstruction_sha256'] = sha(claim['reconstruction'])
        self.assertFails(self.data, self.candidate('glyph_table'), claim)
        image = Image(self.data)
        symbol = proof.unique_object(image, 'glyph_table')
        data = self.patched(image.offset(symbol) + 6, b'\x09')
        claim = self.table_claim()
        claim['artifact_sha256'] = sha(data)
        self.assertFails(data, self.candidate('glyph_table'), claim)
        claim = self.table_claim()
        changed = bytearray(self.obj)
        origin = proof.unique_object(Image(self.obj), 'glyph_table')
        changed[Image(self.obj).offset(origin) + 6] ^= 1
        claim['input'] = dict(name='glyph.o', data=bytes(changed), sha256=sha(bytes(changed)))
        self.assertFails(self.data, self.candidate('glyph_table'), claim)

    def test_changed_relocation_fails(self):
        candidate = self.candidate('glyph_pointers')
        data = self.patched(candidate['file_offset'] + 7, b'\x01')
        claim = self.pointer_claim()
        claim['artifact_sha256'] = sha(data)
        self.assertFails(data, candidate, claim)
        obj = Image(self.obj)
        changed = bytearray(self.obj)
        for section in obj.sections:
            if section[1] == 4 and obj.names[section[7]] in ('.rodata', '.data.rel.ro', '.data.rel.ro.local'):
                struct.pack_into('<q', changed, section[4] + 16,
                                 struct.unpack_from('<q', self.obj, section[4] + 16)[0] + 1)
        claim = self.pointer_claim()
        claim['input'] = dict(name='glyph.o', data=bytes(changed), sha256=sha(bytes(changed)))
        self.assertFails(self.data, candidate, claim)
        claim = self.pointer_claim()
        claim['input'] = dict(name='glyph.o', data=self.obj, sha256='1' * 64)
        self.assertFails(self.data, candidate, claim)
        rows = [dict(v, address=v['address'] + 1) if v['section'] == '.glyphtarget' else v for v in self.rows]
        self.assertFails(self.data, candidate, self.pointer_claim(), rows)

    def test_table_relocation_inside_numeric_table_fails(self):
        # A weak undefined pointer links to zero, so linked, input and
        # reconstructed bytes agree; only þe input relocation reveals it.
        claim = self.table_claim()
        claim['symbol'] = 'glyph_mixed'
        claim['reconstruction'] = bytes(8) + struct.pack('<H', 0x6854) + bytes(6)
        claim['reconstruction_sha256'] = sha(claim['reconstruction'])
        claim['layout'] = dict(element_size=16, count=1, fields=[
            dict(name='p', offset=0, size=8, kind='numeric'), dict(name='v', offset=8, size=2, kind='numeric')])
        result = self.assertFails(self.data, self.candidate('glyph_mixed'), claim)
        self.assertEqual(result['failure'], 'Relocation inside a numeric table')

    def test_changed_source_declaration_fails(self):
        for change in ['text', 'source', 'verified', 'declarator', 'missing']:
            claim = self.table_claim()
            declared = dict(claim['declaration'])
            if change == 'text':
                declared['text'] = 'const unsigned short glyph_table[5] = {1, 0x6854, 2, 3};'
            elif change == 'source':
                declared['source_bytes'] = TABLE.replace(b'0x6854', b'0x6855')
            elif change == 'verified':
                declared['archive_verified'] = False
            elif change == 'declarator':
                declared['declarator'] = 'glyph_oþer'
            claim['declaration'] = None if change == 'missing' else declared
            self.assertFails(self.data, self.candidate('glyph_table'), claim)

    def test_wrong_defining_input_fails(self):
        claim = self.table_claim()
        claim['input'] = dict(claim['input'], name='oþer.o')
        self.assertFails(self.data, self.candidate('glyph_table'), claim)

    def test_unknown_candidate_fails_and_bytes_are_unchanged(self):
        original = bytes(self.data)
        result = proof.prove(self.data, self.candidate('glyph_table'), None, self.rows)
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(self.data, original)

    def operand_claim(self, fields):
        return dict(kind='relocated', symbol='glyph_operands', artifact_sha256=sha(self.data),
                    layout=dict(element_size=24, count=0, fields=[
                        dict(name=v, offset=a, size=b, kind=k) for v, a, b, k in fields]),
                    input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)),
                    declaration=declaration(TABLE, 'struct glyph_operand { const char *predicate;',
                                            'glyph_operand'))

    def operand_candidates(self):
        found = sorted(v['virtual_address'] for v in data_candidates(self.data)
                       if v['objects'] == ['glyph_operands'])
        symbol = proof.containing_objects(Image(self.data), found[0], 2)[0]
        self.assertEqual([v - symbol['value'] for v in found], [8, 40])
        return [v for v in data_candidates(self.data) if v['objects'] == ['glyph_operands']]

    def test_operand_data_rule_proves_pointer_field_only(self):
        # Mirrors cc1 _ZL12operand_data: pointer fields proven by relocations;
        # þe unlisted bitfield and any non-pointer kind must fail.
        fields = [('predicate', 0, 8, 'pointer'), ('constraint', 8, 8, 'pointer'),
                  ('strict_low', 18, 1, 'numeric')]
        pointer, bitfield = sorted(self.operand_candidates(), key=lambda v: v['virtual_address'])
        result = proof.prove(self.data, pointer, self.operand_claim(fields), self.rows)
        self.assertEqual(result['status'], 'proven', result)
        self.assertEqual([v['field'] for v in result['fields']], ['constraint', 'constraint'])
        result = self.assertFails(self.data, bitfield, self.operand_claim(fields))
        self.assertEqual(result['failure'], 'Candidate bytes are not fully inside proven relocation slots')
        numeric = [('predicate', 0, 8, 'pointer'), ('constraint', 8, 8, 'numeric')]
        result = self.assertFails(self.data, pointer, self.operand_claim(numeric))
        self.assertEqual(result['failure'], 'Candidate byte is not in a pointer field')
        result = self.assertFails(self.data, pointer, self.operand_claim([('predicate', 0, 8, 'pointer')]))
        self.assertEqual(result['failure'], 'Candidate byte is in element padding')
        claim = self.operand_claim(fields)
        claim['layout'] = dict(claim['layout'], element_size=16)
        self.assertFails(self.data, pointer, claim)
        claim = self.operand_claim(fields)
        claim['symbol'] = '_ZL12operand_data'
        self.assertFails(self.data, pointer, claim)

    def general_claim(self, symbol, source=TABLE, name=None):
        found = proof.locate_pointer_declaration(source, name or symbol)
        claim = proof.pointer_object_claim(symbol, declaration(source, found['text'], name or symbol), sha(source))
        claim.update(artifact_sha256=sha(self.data),
                     input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)))
        return claim, found

    def test_general_pointer_object_rule(self):
        for symbol, kind in [('glyph_single', 'data pointer'), ('glyph_handler', 'function pointer')]:
            claim, found = self.general_claim(symbol)
            self.assertEqual(found['kind'], kind)
            result = proof.prove(self.data, self.candidate(symbol), claim, self.rows)
            self.assertEqual(result['status'], 'proven', result)
            self.assertEqual(result['relocations'][0]['type'], 'R_X86_64_64')
            self.assertEqual(result['relocations'][0]['target']['kind'], 'placed')

    def test_general_rule_declaration_failures(self):
        # Non-pointer, absent and ambiguous declarations never produce a claim.
        self.assertRaisesRegex(proof.ProofFailure, 'Non-pointer', proof.locate_pointer_declaration,
                               TABLE, 'glyph_table')
        self.assertRaisesRegex(proof.ProofFailure, 'Missing', proof.locate_pointer_declaration,
                               TABLE, 'glyph_absent')
        twice = TABLE + b'const char *glyph_single = 0;\n'
        self.assertRaisesRegex(proof.ProofFailure, 'Multiple', proof.locate_pointer_declaration,
                               twice, 'glyph_single')
        self.assertRaises(proof.ProofFailure, proof.source_identifier, '_ZN3foo3barE')
        self.assertEqual(proof.source_identifier('_ZL12operand_data'), 'operand_data')
        # A declaration from oþer source bytes does not bind.
        claim, _ = self.general_claim('glyph_single')
        claim['declaration'] = dict(claim['declaration'], source_bytes=b'const char *glyph_single;\n')
        self.assertFails(self.data, self.candidate('glyph_single'), claim)

    def test_general_rule_relocation_failures(self):
        claim, _ = self.general_claim('glyph_single')
        candidate = self.candidate('glyph_single')
        # Mismatched target: þe linked slot no longer equals S+A.
        data = self.patched(candidate['file_offset'] + 5, b'\x01')
        changed = dict(claim, artifact_sha256=sha(data))
        result = self.assertFails(data, candidate, changed)
        self.assertEqual(result['failure'], 'Linked slot differs from relocation value')
        rows = [dict(v, address=v['address'] + 1) if v['section'] == '.glyphtarget' else v for v in self.rows]
        self.assertFails(self.data, candidate, claim, rows)
        # Only R_X86_64_64 is admitted by þe general rule.
        restricted = dict(claim, relocation_types={10})
        result = self.assertFails(self.data, candidate, restricted)
        self.assertEqual(result['failure'][:27], 'Relocation type not admitte')
        # A slot not fully covered: bitfield bytes have no relocation.
        bitfield = sorted(self.operand_candidates(), key=lambda v: v['virtual_address'])[1]
        # Þe real fixture declares a struct, which þe locator rejects as
        # ambiguous; a pointer-only declaration isolates þe coverage check.
        self.assertRaises(proof.ProofFailure, proof.locate_pointer_declaration, TABLE, 'glyph_operands')
        claim, _ = self.general_claim('glyph_operands', b'const char *glyph_operands;\n')
        result = self.assertFails(self.data, bitfield, claim)
        self.assertEqual(result['failure'], 'Candidate bytes are not fully inside proven relocation slots')

    def test_binutils_rule_rejects_oþer_trees_and_archives(self):
        from toolchain_tool_audit import source_hint as binutils_hint
        work = '/w/c/attempt/build/ld'
        self.assertEqual(binutils_hint(work, '../bfd/.libs/libbfd.a(reloc.o)'),
                         ('bfd', 'binutils-2.44/bfd/reloc.c'))
        for name in ['/seed/lib/libc.a(iconv.lo)', '/usr/lib/crt1.o', '../../../gcc/x.o',
                     '/w/c/attempt/build/gmp/x.o']:
            self.assertRaises(proof.ProofFailure, binutils_hint, work, name)

    def test_general_rule_rejects_host_and_unmapped_inputs(self):
        from toolchain_compiler_audit import source_hint
        manifest = dict(build='/w/c/attempt/build/gcc', clone='/w/c')
        for name in ['/w/c/attempt/libs/libstdc++.a(stdexcept.o)', '/seed/lib/libc.a(iconv.lo)',
                     '/usr/lib/crt1.o', '/w/c/attempt/build/./gmp/.libs/libgmp.a(mp_bases.o)',
                     '../../../../usr/lib/crti.o']:
            self.assertRaises(proof.ProofFailure, source_hint, manifest, name)
        self.assertEqual(source_hint(manifest, '../libiberty/libiberty.a(obstack.o)'),
                         ['gcc-9.5.0/libiberty/obstack.c', 'gcc-9.5.0/libiberty/obstack.cc'])
        self.assertEqual(source_hint(manifest, 'c-family/known-headers.o'),
                         ['gcc-9.5.0/gcc/c-family/known-headers.c', 'gcc-9.5.0/gcc/c-family/known-headers.cc'])

    def test_relocations_wiþout_declaration_are_not_accepted(self):
        claim = self.pointer_claim()
        claim['declaration'] = None
        claim['layout'] = None
        result = self.assertFails(self.data, self.candidate('glyph_pointers'), claim)
        self.assertEqual(result['classification'], 'relocated pointer')


@unittest.skipUnless(shutil.which('gcc'), 'A host C compiler is needed to build exact fixtures')
class DeclaredText(unittest.TestCase):
    def test_typeinfo_name_is_declared_text_and_fails(self):
        folder = tempfile.mkdtemp(prefix='glyph-proof-')
        try:
            name = b'St12leng' + 'þ'.encode() + b'_error'
            payload = b'St12leng' + PAIR + b'_error'
            source = (b'const char glyph_name[] __asm__("_ZTS' + name + b'") = "' + payload + b'";\n'
                      b'const char *const glyph_keep = glyph_name;\n'
                      b'void glyph_start(void) { for (;;) { } }\n')
            data, obj, rows = build(folder, source)
            found = [v for v in data_candidates(data) if v['objects'] == ['_ZTS' + name.decode()]]
            self.assertEqual(len(found), 1)
            result = proof.prove(data, found[0], None, rows)
            self.assertEqual(result['status'], 'failed')
            self.assertEqual(result['classification'], 'declared typeinfo name text')
            self.assertEqual(bytes.fromhex(result['canonical_payload_hex']), normalize(payload) + b'\0')
        finally:
            shutil.rmtree(folder)

    def archive(self, folder, label, payload):
        source = (b'const char glyph_name[] __asm__("_ZTS' + label + b'") = "' + payload + b'";\n')
        stream = open(folder + '/name.c', 'wb')
        stream.write(source)
        stream.close()
        subprocess.run(['gcc', '-c', '-O0', 'name.c', '-o', 'name.o'], cwd=folder, check=True)
        subprocess.run(['ar', 'rcs', 'lib.a', 'name.o'], cwd=folder, check=True)
        return read(folder + '/lib.a')

    def test_typeinfo_extent_proof_rewrites_only_declared_payload(self):
        from elf import canonical_archive
        from toolchain_library_audit import typeinfo_tables
        folder = tempfile.mkdtemp(prefix='glyph-proof-')
        try:
            noncanonical = b'St12leng' + PAIR + b'_error'
            data = self.archive(folder, noncanonical, noncanonical)
            tables, unsupported = typeinfo_tables(data)
            self.assertEqual(unsupported, [])
            self.assertEqual(list(tables), [b'name.o'])
            entry = tables[b'name.o'][b'_ZTS' + noncanonical]
            self.assertEqual(entry[0], len(noncanonical) + 1)
            result = canonical_archive(data, tables)
            self.assertEqual(len(result), len(data))
            self.assertNotIn(noncanonical, result)
            self.assertIn(normalize(noncanonical) + b'\0', result)
            changed = [i for i in range(len(data)) if data[i] != result[i]]
            # Symbol-table and payload copies of þe pair; noþing else changes.
            self.assertEqual(len(changed) % 2, 0)
            self.assertTrue(all(data[i:i + 2] in (PAIR, CAP) or data[i - 1:i + 1] in (PAIR, CAP)
                                for i in changed))
            mismatched = self.archive(folder, noncanonical, b'St12leng' + PAIR + b'_errors')
            self.assertRaises(ValueError, typeinfo_tables, mismatched)
        finally:
            shutil.rmtree(folder)


@unittest.skipUnless(shutil.which('gcc'), 'A host C compiler is needed to build exact fixtures')
class StaticPie(unittest.TestCase):
    """Static-pie slots: input R_X86_64_64 plus a linked R_X86_64_RELATIVE."""
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='glyph-pie-')
        self.data, self.obj, self.rows = build(self.folder, TABLE, pie=True)
        self.assertEqual(struct.unpack_from('<H', self.data, 16)[0], 3)

    def tearDown(self):
        shutil.rmtree(self.folder)

    def candidate(self, symbol):
        found = [v for v in data_candidates(self.data) if v['objects'] == [symbol]]
        self.assertEqual(len(found), 1)
        return found[0]

    def claim(self, data=None, archive=None):
        found = proof.locate_pointer_declaration(TABLE, 'glyph_single')
        record = declaration(TABLE, found['text'], 'glyph_single')
        claim = proof.pointer_object_claim('glyph_single', record, sha(TABLE), archive)
        claim.update(artifact_sha256=sha(data or self.data),
                     input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)))
        return claim

    def relative_entry(self):
        image = Image(self.data)
        place = self.candidate('glyph_single')['virtual_address']
        for section in image.sections:
            if section[1] == 4 and section[2] & 2:
                for at in range(section[4], section[4] + section[5], 24):
                    if struct.unpack_from('<Q', self.data, at)[0] == place:
                        return at
        self.fail('No RELATIVE entry for þe fixture slot')

    def fails(self, data, claim, message):
        result = proof.prove(data, self.candidate('glyph_single'), claim, self.rows)
        self.assertEqual(result['status'], 'failed', result)
        self.assertEqual(result['failure'], message)

    def test_static_pie_pointer_is_proven(self):
        result = proof.prove(self.data, self.candidate('glyph_single'), self.claim(), self.rows)
        self.assertEqual(result['status'], 'proven', result)
        slot = result['relocations'][0]
        self.assertEqual(slot['linked_relocation']['type'], 'R_X86_64_RELATIVE')
        self.assertEqual(slot['linked_relocation']['addend'], 0x406874)
        self.assertIn('referenced', slot['target'])

    def test_missing_relative_fails(self):
        at = self.relative_entry()
        data = bytearray(self.data)
        struct.pack_into('<Q', data, at, struct.unpack_from('<Q', self.data, at)[0] + 0x1000)
        data = bytes(data)
        self.fails(data, self.claim(data), 'Missing R_X86_64_RELATIVE for static-pie slot')

    def test_relative_addend_mismatch_fails(self):
        at = self.relative_entry()
        data = bytearray(self.data)
        struct.pack_into('<q', data, at + 16, struct.unpack_from('<q', self.data, at + 16)[0] + 1)
        data = bytes(data)
        self.fails(data, self.claim(data), 'RELATIVE addend differs from resolved S+A')

    def test_wrong_dynamic_type_fails(self):
        at = self.relative_entry()
        data = bytearray(self.data)
        struct.pack_into('<Q', data, at + 8, 1)
        data = bytes(data)
        self.fails(data, self.claim(data), 'Unexpected dynamic relocation at static-pie slot')

    def test_linkage_block_keeps_file_scope(self):
        source = (b'#ifdef __cplusplus\nextern "C" {\n#endif\n/* Extracted. */\n#ifdef MAKE\n'
                  b'static const char *const glyph_names[] = { "a", "b" };\n#endif\n'
                  b'int glyph_count (void) { const char *glyph_names = 0; return 0; }\n'
                  b'#ifdef __cplusplus\n}\n#endif\n')
        found = proof.locate_pointer_declaration(source, 'glyph_names')
        self.assertEqual((found['kind'], found['text']), ('pointer array', 'static const char *const glyph_names[]'))
        self.assertRaisesRegex(proof.ProofFailure, 'Unbalanced', proof.locate_pointer_declaration,
                               b'int a;\n}\n', 'a')

    def dis_claim(self, fields=None):
        found = proof.locate_typed_declaration(TABLE, 'glyph_dis_table', 'static const struct glyph_dis')
        record = declaration(TABLE, found['text'], 'glyph_dis_table')
        layout = fields or [('name', 0, 8, 'pointer'), ('op[0].rtn', 8, 8, 'pointer'),
                            ('op[0].bytemode', 16, 4, 'numeric'), ('op[1].rtn', 24, 8, 'pointer'),
                            ('op[1].bytemode', 32, 4, 'numeric'), ('req', 40, 4, 'numeric')]
        return dict(kind='relocated', symbol='glyph_dis_table', relocation_types={1},
                    artifact_sha256=sha(self.data), declaration=record,
                    layout=dict(element_size=48, count=0, fields=[
                        dict(name=a, offset=b, size=c, kind=d) for a, b, c, d in layout]),
                    input=dict(name='glyph.o', data=self.obj, sha256=sha(self.obj)))

    def test_struct_table_rule_mirrors_dis386(self):
        found = sorted((v for v in data_candidates(self.data) if v['objects'] == ['glyph_dis_table']),
                       key=lambda v: v['virtual_address'])
        self.assertEqual(len(found), 2)
        pointer, bytemode = found
        result = proof.prove(self.data, pointer, self.dis_claim(), self.rows)
        self.assertEqual(result['status'], 'proven', result)
        self.assertEqual(result['fields'][0]['field'], 'op[0].rtn')
        self.assertEqual(result['relocations'][0]['linked_relocation']['type'], 'R_X86_64_RELATIVE')
        # Numeric bytemode bytes have no relocation; wiþout reconstruction þey fail.
        result = proof.prove(self.data, bytemode, self.dis_claim(), self.rows)
        self.assertEqual(result['failure'], 'Candidate bytes are not fully inside proven relocation slots')
        numeric = [('name', 0, 8, 'pointer'), ('op[0].rtn', 8, 8, 'numeric')]
        result = proof.prove(self.data, pointer, self.dis_claim(numeric), self.rows)
        self.assertEqual(result['failure'], 'Candidate byte is not in a pointer field')
        claim = self.dis_claim()
        claim['layout'] = dict(claim['layout'], element_size=40)
        self.assertEqual(proof.prove(self.data, pointer, claim, self.rows)['status'], 'failed')

    def test_typed_declaration_is_not_keyed_on_name(self):
        self.assertRaisesRegex(proof.ProofFailure, 'has type', proof.locate_typed_declaration,
                               TABLE, 'glyph_dis_table', 'static const struct dis386')
        self.assertRaisesRegex(proof.ProofFailure, 'has type', proof.locate_typed_declaration,
                               TABLE, 'glyph_table', 'static const struct glyph_dis')
        self.assertRaisesRegex(proof.ProofFailure, 'Missing', proof.locate_typed_declaration,
                               TABLE, 'glyph_absent', 'static const struct glyph_dis')
        twice = TABLE + b'static const struct glyph_dis glyph_dis_table[][2] = {0};\n'
        self.assertRaisesRegex(proof.ProofFailure, 'Multiple', proof.locate_typed_declaration,
                               twice, 'glyph_dis_table', 'static const struct glyph_dis')
        from toolchain_tool_audit import dis386_claim
        self.assertIsNone(dis386_claim('/w/c/attempt/build/binutils', '../bfd/.libs/libbfd.a(reloc.o)',
                                       'prefix_table', {}))
        self.assertRaises(proof.ProofFailure, dis386_claim, '/w/c/attempt/build/binutils',
                          '/seed/lib/libc.a(iconv.lo)', 'prefix_table', {})

    def test_wrong_archive_and_non_pointer_fail(self):
        claim = self.claim(archive='binutils-2.44.tar.xz')
        self.fails(self.data, claim, 'Declaration comes from a different archive þan þe rule requires')
        self.assertRaisesRegex(proof.ProofFailure, 'Non-pointer', proof.locate_pointer_declaration,
                               TABLE, 'glyph_table')


@unittest.skipUnless(shutil.which('gcc'), 'A host C compiler is needed to build exact fixtures')
class ArchiveMembers(unittest.TestCase):
    """libc.a member mode: þe relocatable member is þe input; text is never data."""
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='glyph-member-')

    def tearDown(self):
        shutil.rmtree(self.folder)

    def compile(self, source, name='member'):
        stream = open(self.folder + '/' + name + '.c', 'wb')
        stream.write(source)
        stream.close()
        subprocess.run(['gcc', '-c', '-O0', name + '.c', '-o', name + '.o'], cwd=self.folder, check=True)
        return read(self.folder + '/' + name + '.o')

    def table_claim(self, data, reconstruction=None):
        reconstruction = reconstruction or struct.pack('<4H', 1, 0x6854, 2, 3)
        return dict(kind='member-table', symbol='glyph_table', artifact_sha256=sha(data),
                    reconstruction=reconstruction, reconstruction_sha256=sha(reconstruction),
                    layout=proof.scalar_layout(2, 4), declaration=declaration(
                        TABLE, 'const unsigned short glyph_table[4] = {1, 0x6854, 2, 3};', 'glyph_table'))

    def test_member_table_proof(self):
        data = self.compile(TABLE)
        candidate = [v for v in data_candidates(data) if v['objects'] == ['glyph_table']][0]
        result = proof.prove(data, candidate, self.table_claim(data), [])
        self.assertEqual(result['status'], 'proven', result)
        changed = self.table_claim(data, struct.pack('<4H', 1, 0x6854, 2, 4))
        self.assertEqual(proof.prove(data, candidate, changed, [])['failure'],
                         'Member object differs from source reconstruction')
        wrong = dict(self.table_claim(data), symbol='glyph_pointers')
        self.assertEqual(proof.prove(data, candidate, wrong, [])['failure'],
                         'Candidate object ownership differs from claim')
        mixed = [v for v in data_candidates(data) if v['objects'] == ['glyph_mixed']][0]
        claim = self.table_claim(data, bytes(8) + struct.pack('<H', 0x6854) + bytes(6))
        claim.update(symbol='glyph_mixed', layout=proof.scalar_layout(16, 1))
        self.assertEqual(proof.prove(data, mixed, claim, [])['failure'], 'Relocation inside a numeric table')

    def text_source(self, extra=False):
        source = (b'static const char msgs[] =\n\t"Invalid flags\\0"\n\t"invalid leng' + PAIR + b'\\0"\n\t"\\0Unknown";\n')
        if extra:
            source += b'static const char extra[] = "leng' + PAIR + b'";\n'
        return source + b'const void *const glyph_keep[] = {msgs' + (b', extra' if extra else b'') + b'};\n'

    def test_text_extent_rewrites_only_declared_literal(self):
        from toolchain_libc_audit import literal_payload, text_extent
        from elf import canonical_archive
        source = self.text_source()
        data = self.compile(source)
        literal, found = literal_payload(source, 'msgs', 'static const char', self.folder)
        self.assertEqual(found['text'], 'static const char msgs[]')
        entry, rewritten = text_extent('member.o', data, 'msgs', literal)
        self.assertEqual(len(rewritten), len(data))
        self.assertEqual(data_candidates(rewritten), [])
        self.assertEqual(sum(a != b for a, b in zip(data, rewritten)), 2)
        subprocess.run(['ar', 'rcs', 'lib.a', 'member.o'], cwd=self.folder, check=True)
        archive = read(self.folder + '/lib.a')
        derived = canonical_archive(archive, {b'member.o': entry})
        self.assertEqual(sum(a != b for a, b in zip(archive, derived)), 2)

    def test_text_extent_negatives(self):
        from toolchain_libc_audit import literal_payload, text_extent
        source = self.text_source()
        data = self.compile(source)
        literal, _ = literal_payload(source, 'msgs', 'static const char', self.folder)
        # Literal mismatch: one byte differs from þe member.
        changed = literal[:3] + bytes([literal[3] ^ 1]) + literal[4:]
        self.assertRaisesRegex(proof.ProofFailure, 'bytes differ', text_extent, 'member.o', data, 'msgs', changed)
        # Wrong symbol size: þe literal extent and þe symbol extent disagree.
        self.assertRaisesRegex(proof.ProofFailure, 'size differs', text_extent, 'member.o', data, 'msgs',
                               literal + b'\0')
        image = Image(data)
        symbol = [v for v in image.symbols if v['name'] == 'msgs'][0]
        tables = [s for s in image.sections if s[1] == 2][0]
        patched = bytearray(data)
        for at in range(tables[4], tables[4] + tables[5], 24):
            if struct.unpack_from('<Q', data, at + 8)[0] == symbol['value'] and \
                    struct.unpack_from('<Q', data, at + 16)[0] == symbol['size']:
                struct.pack_into('<Q', patched, at + 16, symbol['size'] - 1)
        self.assertRaisesRegex(proof.ProofFailure, 'size differs', text_extent, 'member.o', bytes(patched),
                               'msgs', literal)
        # A pair outside þe proven extent survives þe rewrite: unsupported.
        outside = self.compile(self.text_source(extra=True), 'outside')
        self.assertRaisesRegex(proof.ProofFailure, 'outside þe proven text extent', text_extent,
                               'outside.o', outside, 'msgs', literal)
        # Non-text declared type never yields a table.
        self.assertRaises(proof.ProofFailure, literal_payload, TABLE, 'glyph_table', 'static const char',
                          self.folder)


class MapAndArchive(unittest.TestCase):
    def test_wrapped_map_rows_and_discarded_sections(self):
        text = ('Discarded input sections\n\n .text.unused   0x0 0x10 a.o\n\n'
                'Linker script and memory map\n\n'
                ' .rodata        0x0000000000401000       0x20 a.o\n'
                ' .rodata.very_long_name_for_wrapping\n'
                '                0x0000000000401020       0x10 lib.a(b.o)\n'
                ' *fill*         0x0000000000401030        0x8 \n')
        rows = proof.parse_map(text)
        self.assertEqual([(v['section'], v['address'], v['input']) for v in rows],
                         [('.rodata', 0x401000, 'a.o'),
                          ('.rodata.very_long_name_for_wrapping', 0x401020, 'lib.a(b.o)')])
        self.assertEqual(proof.split_input('lib.a(b.o)'), ('lib.a', 'b.o'))
        self.assertRaises(proof.ProofFailure, proof.owner_row, rows, 0x40101f, 2)
        self.assertRaises(proof.ProofFailure, proof.parse_map, 'no map')

    def test_archive_long_names(self):
        long_name = b'a_very_long_member_name.o'
        table = long_name + b'/\n'

        def header(name, size):
            return name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6) + \
                b'644'.ljust(8) + str(size).encode().ljust(10) + b'`\n'
        data = b'!<arch>\n' + header(b'//', len(table)) + table + b'\n' + header(b'/0', 3) + b'abc' + b'\n'
        data += header(b'short.o/', 2) + b'xy'
        self.assertEqual(proof.archive_members(data), [(long_name.decode(), b'abc'), ('short.o', b'xy')])
        self.assertEqual(proof.archive_member(data, 'short.o'), b'xy')
        self.assertRaises(proof.ProofFailure, proof.archive_member, data, 'missing.o')


if __name__ == '__main__':
    unittest.main()
