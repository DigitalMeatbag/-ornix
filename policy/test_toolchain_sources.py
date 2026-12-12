"""Source pin failure cases must stop before untrusted bytes are consumed."""
import hashlib
import io
import os
import shutil
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from toolchain_sources import fetch, unpack


class SourcePins(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)

    def item(self, data):
        return ('sample.tar.gz', 'https://example.invalid/',
                hashlib.sha512(data).hexdigest(), 'fixture')

    def cache(self, data):
        stream = open(self.folder + '/sample.tar.gz', 'wb')
        stream.write(data)
        stream.close()

    def network(self, **kwargs):
        replacement = patch('urllib.request.urlretrieve', **kwargs)
        mock = replacement.start()
        self.addCleanup(replacement.stop)
        return mock

    def test_offline_corruption_is_rejected(self):
        self.cache(b'corrupted')
        network = self.network()
        self.assertRaisesRegex(ValueError, 'checksum mismatch', fetch,
                               self.folder, self.item(b'expected'), offline=True)
        network.assert_not_called()

    def test_offline_missing_is_rejected(self):
        network = self.network()
        self.assertRaisesRegex(ValueError, 'Offline archive missing', fetch,
                               self.folder, self.item(b'expected'), offline=True)
        network.assert_not_called()

    def test_failed_download_never_becomes_cache(self):
        def download(url, dest):
            stream = open(dest, 'wb')
            stream.write(b'corrupted')
            stream.close()
        self.network(side_effect=download)
        self.assertRaisesRegex(ValueError, 'checksum mismatch', fetch,
                               self.folder, self.item(b'expected'))
        self.assertEqual(os.listdir(self.folder), [])

    def test_valid_cache_hash_is_recorded(self):
        data = b'verified source'
        self.cache(data)
        record = fetch(self.folder, self.item(data), offline=True)
        self.assertEqual(record['sha256'], hashlib.sha256(data).hexdigest())

    def test_archive_cannot_escape_destination(self):
        archive = self.folder + '/sample.tar.gz'
        bundle = tarfile.open(archive, 'w:gz')
        try:
            member = tarfile.TarInfo('../escape')
            member.size = 1
            bundle.addfile(member, io.BytesIO(b'x'))
        finally:
            bundle.close()
        self.assertRaises(tarfile.FilterError, unpack, archive, self.folder + '/input')
        self.assertFalse(os.access(self.folder + '/escape', os.F_OK))
