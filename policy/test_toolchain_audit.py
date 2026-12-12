"""Audit diagnostics must preserve numerical data and executable bytes."""
import struct
import unittest
import copy
import json
import os
from toolchain_audit import data_candidates, resolve_candidate


class AuditSafety(unittest.TestCase):
    def image(self):
        data = bytearray(512)
        data[:6] = b'\177ELF' + bytes([2, 1])
        struct.pack_into('<Q', data, 40, 256)
        struct.pack_into('<HHH', data, 58, 64, 4, 1)
        names = b'\0.shstrtab\0.rodata\0.text\0'
        data[80:80 + len(names)] = names
        data[112:116] = bytes([116, 104, 0, 0])
        data[120:122] = bytes([84, 72])
        struct.pack_into('<IIQQQQIIQQ', data, 320, 1, 3, 0, 0, 80, len(names), 0, 0, 1, 0)
        struct.pack_into('<IIQQQQIIQQ', data, 384, 11, 1, 2, 0, 112, 4, 0, 0, 1, 0)
        struct.pack_into('<IIQQQQIIQQ', data, 448, 19, 1, 6, 0, 120, 2, 0, 0, 1, 0)
        return bytes(data)

    def test_diagnosis_never_rewrites_or_scans_instructions(self):
        data = self.image()
        original = bytes(data)
        candidates = data_candidates(data)
        self.assertEqual(data, original)
        self.assertEqual([v['file_offset'] for v in candidates], [112])
        self.assertEqual(candidates[0]['classification'], 'pending source evidence')

    def test_section_outside_file_is_rejected(self):
        data = bytearray(self.image())
        struct.pack_into('<Q', data, 384 + 32, 10000)
        self.assertRaisesRegex(ValueError, 'data outside file', data_candidates, bytes(data))


@unittest.skipUnless(os.access('/out/toolchain/evidence/candidates.json', os.F_OK),
                     'Retained artifacts are needed for semantic integration checks')
class RetainedEvidence(unittest.TestCase):
    def test_exact_artifacts_and_negative_evidence(self):
        report = json.load(open('/out/toolchain/evidence/candidates.json'))
        for proof in report['records']:
            name = proof['tool']
            data = open('/out/toolchain/binutils/' + name, 'rb').read()
            original = bytes(data)
            candidates = data_candidates(data)
            self.assertEqual(len(candidates), 1)
            candidate = candidates[0]
            self.assertIn('verified', resolve_candidate(data, name, candidate, proof))
            self.assertEqual(data, original)
            changed = bytearray(data)
            changed[candidate['file_offset']] ^= 1
            self.assertRaisesRegex(ValueError, 'generation', resolve_candidate,
                                   bytes(changed), name, candidate, proof)
            for key, value in [('index', proof['index'] + 1),
                               ('object_sha256', '0' * 64), ('relative_offset', -1)]:
                bad = copy.deepcopy(proof)
                bad[key] = value
                self.assertRaises(ValueError, resolve_candidate, data, name, candidate, bad)
            bad = dict(candidate, objects=['unrelated'])
            self.assertRaises(ValueError, resolve_candidate, data, name, bad, proof)
            self.assertRaises(ValueError, resolve_candidate, data, 'nm', candidate, proof)
            if name == 'as':
                bad = dict(proof, field='base_opcode')
                self.assertRaisesRegex(ValueError, 'field proof', resolve_candidate,
                                       data, name, candidate, bad)
            else:
                for key, value in [('pointer', 0), ('payload', 'wrong')]:
                    bad = dict(proof)
                    bad[key] = value
                    self.assertRaisesRegex(ValueError, 'referenced text', resolve_candidate,
                                           data, name, candidate, bad)
                bad = copy.deepcopy(proof)
                bad['linked_relocation']['addend'] += 1
                self.assertRaisesRegex(ValueError, 'relocation', resolve_candidate,
                                       data, name, candidate, bad)
