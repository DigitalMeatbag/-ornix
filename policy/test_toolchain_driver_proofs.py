"""Exercise fresh driver proofs against an independently linked iconv fixture."""
import json
import os
import subprocess
import tempfile
import unittest

from toolchain_driver_proofs import iconv_input, placement, proof, proofs, read_bytes, sha


BASE = os.environ.get('GLYPH_AS_FIXTURES')


class Incomplete(unittest.TestCase):
    def test_missing_link(self):
        self.assertEqual(proofs(None, {'build.log': b'failure'}), {})

    @unittest.skipUnless(BASE, 'Needs native replacement artifacts')
    def test_wrong_owner(self):
        _, _, obj = iconv_input(BASE)
        result = proofs(BASE, {'d000.o': obj})['d000.o']
        self.assertEqual(len(result), 16)
        self.assertTrue(all(v['status'] == 'failed' and v['artifact_sha256'] == sha(obj) for v in result))


@unittest.skipUnless(BASE and os.name == 'posix', 'Needs offline builder and native replacement artifacts')
class Linked(unittest.TestCase):
    def test_iconv(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            file = scratch.name + '/linked'
            archive = BASE + '/native-musl-r24-1/guest/artifacts/lib/libc.a'
            subprocess.run(['ld', '-static', '-u', 'iconv', '-e', 'iconv', '-o', file, archive], check=True)
            data = read_bytes(file)
        finally:
            scratch.cleanup()
        _, archive_hash, obj = iconv_input(BASE)
        result = proofs(BASE, {'xgcc': data})['xgcc']
        json.dumps(result)
        rows = [v for v in result if v['status'] == 'proven']
        self.assertEqual(len(rows), 16, result[:1])
        self.assertTrue(all(v['artifact_sha256'] == sha(data) and v['input']['sha256'] == sha(obj)
                            and v['archive_sha256'] == archive_hash for v in rows))
        offset = rows[0]['candidate']['file_offset'] + 4
        changed = data[:offset] + bytes([data[offset] ^ 1]) + data[offset + 1:]
        self.assertRaises(proof.ProofFailure, placement, changed, obj)
        rejected = proofs(BASE, {'xgcc': changed})['xgcc']
        self.assertTrue(rejected and all(v['status'] == 'failed' for v in rejected))
