import os
import subprocess
import sys
from test_gate import RepoCase


class Ingestion(RepoCase):
    def ingest(self, name):
        script = self.checker.rsplit(os.sep, 1)[0] + os.sep + 'ingest.py'
        return subprocess.run([sys.executable, script, name], cwd=self.repo, capture_output=True)

    def test_text_and_filename_conversion(self):
        name = bytes([84, 104]).decode() + '.txt'
        self.put(name, bytes([116, 104, 32, 84, 72, 32, 116, 72]))
        self.assertEqual(self.ingest(name).returncode, 0)
        f = open(self.repo + os.sep + 'Þ.txt', 'rb')
        self.assertEqual(f.read(), 'þ Þ tH'.encode())
        f.close()

    def test_control_alias_refused(self):
        self.assertNotEqual(self.ingest('./control/README.md').returncode, 0)

    def test_binary_refused(self):
        self.put('data.bin', bytes([116, 104, 0]))
        self.assertNotEqual(self.ingest('data.bin').returncode, 0)
