"""Transport evidence must fail closed, including byte-preserving vectors."""
import hashlib
import unittest
import bootstrap_evidence as evidence


def record(name, data):
    return ('FILE_BEGIN ' + name + ' ' + str(len(data)) + ' ' +
            hashlib.sha256(data).hexdigest() + '\n' + data.hex() + '\nFILE_END\n').encode()


class BootstrapEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = {k: b'x' for k in evidence.ARTIFACTS}
        self.data.update({'empty.bin': b'', 'abc.bin': b'abc',
                          'opaque.bin': bytes(v % 256 for v in range(9000))})

    def transcript(self):
        # Real transport emits 64-byte lines and no line for an empty file.
        result = bytearray()
        for name, data in self.data.items():
            head, payload = record(name, data).split(b'\n', 1)
            result.extend(head + b'\n')
            for start in range(0, len(data), 64):
                result.extend(data[start:start + 64].hex().encode() + b'\n')
            result.extend(b'FILE_END\n')
        return bytes(result)

    def test_vectors_and_opaque_bytes(self):
        self.assertEqual(evidence.extract(self.transcript()), self.data)

    def test_tampered_payload(self):
        raw = self.transcript().replace(b'\n78\n', b'\n79\n', 1)
        self.assertRaises(ValueError, evidence.extract, raw)

    def test_missing_artifact(self):
        del self.data['made']
        self.assertRaises(ValueError, evidence.extract, self.transcript())

    def test_duplicate_artifact(self):
        self.assertRaises(ValueError, evidence.extract, self.transcript() + record('made', b'x'))

    def test_unexpected_destination(self):
        self.assertRaises(ValueError, evidence.extract, record('../outside', b'x'))

    def test_truncated_record(self):
        self.assertRaises(ValueError, evidence.extract, self.transcript().rsplit(b'FILE_END', 1)[0])

    def test_oversize_record(self):
        self.assertRaises(ValueError, evidence.extract, b'FILE_BEGIN made 16777217 ' + b'0' * 64 + b'\n')

    def test_missing_end_marker(self):
        self.assertRaises(ValueError, evidence.extract, record('made', b'x').replace(b'FILE_END\n', b''))


if __name__ == '__main__':
    unittest.main()
