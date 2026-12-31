import hashlib
import io
import os
import random
import subprocess
import tempfile
import unittest

from bootstrap_evidence import extract_files, extract_stream, unpack
from toolchain_fresh import bundle
from toolchain_generation import distinct
from toolchain_qualify import independent, same_recipe
from toolchain_cxxconfig import policy_output
from toolchain_reference import digest

ARCHIVE = '/out/toolchain/vb2/pack-290-152/package/seed-initramfs.gz'


class Split(io.BytesIO):
    def __init__(self, data, cut):
        super().__init__(data)
        self.cut = cut

    def readinto(self, target):
        left = self.cut-self.tell()
        return super().readinto(memoryview(target)[:left] if left > 0 else target)


def record(raw, encoded):
    header = 'FILE_PACK þ %d %s\n' % (len(raw), hashlib.sha256(raw).hexdigest())
    return header.encode() + b''.join(encoded[i:i+64].hex().encode()+b'\n'
                                      for i in range(0, len(encoded), 64)) + b'FILE_END\n'


class Transport(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'private compressor fixture')
    def test_encoder(self):
        self.assertEqual(digest(ARCHIVE), '7e9448c3acc8605aa84b5934bad1c93a524ed1611900a99aedb290906779399d')
        scratch = tempfile.TemporaryDirectory()
        try:
            root = scratch.name
            subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet '
                            'src/guest/sha256-core.h src/guest/text.h src/repro/pack.c', 'sh', ARCHIVE],
                           cwd=root, check=True)
            self.assertEqual(digest(root+'/src/repro/pack.c'), digest('/repo/guest/pack.c'))
            subprocess.run(['gcc', '-O2', '-Isrc/guest', 'src/repro/pack.c', '-o', 'pack'], cwd=root, check=True)
            data = {'empty': b'', 'all': bytes(range(256))*512, 'noise': random.Random(79).randbytes(131073),
                    'þ': b'a'*65535+'Þ'.encode()+bytes([116, 104, 84, 72])}
            for name, value in data.items():
                f = open(root+'/'+name, 'xb')
                f.write(value)
                f.close()
            result = subprocess.run(['./pack', *data], cwd=root, check=True, capture_output=True)
            self.assertFalse(result.stderr)
            self.assertEqual(extract_files(result.stdout, set(data)), data)
            for invalid in ('a b', bytes([116, 104]).decode()):
                f = open(root+'/'+invalid, 'xb')
                f.close()
                result = subprocess.run(['./pack', invalid], cwd=root, capture_output=True)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b'', b''))
        finally:
            scratch.cleanup()

    def test_vectors(self):
        opaque = bytes(range(256))
        for raw, encoded in [(b'', b''), (b'abcdabcd', b'\x03abcd\x80\x00\x04'),
                             (opaque, b'\x7f'+opaque[:128]+b'\x7f'+opaque[128:])]:
            data = record(raw, encoded)
            for i in range(len(data)):
                stream = io.BufferedReader(Split(data, i))
                try:
                    self.assertEqual(extract_stream(stream, {'þ'}), {'þ': raw})
                finally:
                    stream.close()

    def test_bad_frames(self):
        valid = record(b'a', b'\0a')
        for data in [b'', valid[:-1], valid[:-2], valid+valid, valid+b'FILE_END\n', record(b'a', b'\0b'),
                     valid.replace(b' 1 ', b' 16777217 '), valid.replace('þ'.encode(), b'x'),
                     record(b'a', b'\0a\0a'), record(b'', b'\0')]:
            self.assertRaises(ValueError, extract_files, data, {'þ'})
        for bad in (b'\x01a', b'\x80\0', b'\x80\0\0', b'\x80\0\1'):
            self.assertRaises(ValueError, unpack, bad, 8)

    def test_identity(self):
        ok = dict(session_sha256='s', source_passed=True, accepted=False)
        independent('s', set(), ok, {'o': 1}, {'o': 1})
        for existing, audit, value in [({'s'}, ok, 1), (set(), ok, 2),
                                       (set(), dict(ok, source_passed=False), 1),
                                       (set(), dict(ok, session_sha256='x'), 1)]:
            self.assertRaises(ValueError, independent, 's', existing, audit, {'o': value}, {'o': 1})
        self.assertRaises(ValueError, same_recipe, {'options': []}, {'options': ['-g']})
        self.assertRaises(ValueError, distinct, {'a', 'b'}, {'b', 'c'})

    def test_cache(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            os.mkdir(scratch.name+'/inputs')
            f = open(scratch.name+'/inputs/a', 'xb')
            f.write(b'one')
            f.close()
            rows = [dict(file='a', sha256=hashlib.sha256(b'one').hexdigest())]
            file = scratch.name+'/cache.zip'
            bundle(file, rows, scratch.name)
            self.assertEqual(bundle(file, rows), {'a': b'one'})
            self.assertRaises(ValueError, bundle, file, [])
            rows[0]['sha256'] = hashlib.sha256(b'two').hexdigest()
            self.assertRaises(ValueError, bundle, file, rows)
        finally:
            scratch.cleanup()

    def test_sdk_switches(self):
        normal = policy_output('01111')
        self.assertEqual(len(normal.splitlines()), 5)
        self.assertIn(b'EXTERN_TEMPLATE 1\\n"', normal)
        self.assertIn(b'USE_CXX11_ABI 0"', policy_output('10000'))
