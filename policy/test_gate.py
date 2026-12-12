import os
import subprocess
import sys
import tempfile
import unittest


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.space = tempfile.TemporaryDirectory()
        self.repo = self.space.name + os.sep + 'repo'
        source = __file__.rsplit(os.sep, 2)[0]
        self.checker = source + os.sep + 'policy' + os.sep + 'check.py'
        subprocess.run(['git', '-c', 'safe.directory=' + source, 'clone', '--quiet',
                        '--no-hardlinks', source, self.repo], check=True, capture_output=True)

    def tearDown(self):
        # Object files can be read-only on Windows.
        for base, dirs, names in os.walk(self.repo):
            for name in names:
                os.chmod(base + os.sep + name, 0o666)
        self.space.cleanup()

    def put(self, name, data):
        f = open(self.repo + os.sep + name, 'wb')
        f.write(data)
        f.close()

    def stage(self, name):
        subprocess.run(['git', 'add', '--', name], cwd=self.repo, check=True, capture_output=True)

    def audit(self, staged=True):
        return subprocess.run([sys.executable, self.checker] + (['--staged'] if staged else []),
                              cwd=self.repo, capture_output=True)


class Gate(RepoCase):
    def test_index_is_checked(self):
        self.put('sample.txt', 'þ'.encode())
        self.stage('sample.txt')
        self.put('sample.txt', bytes([116, 104]))
        self.assertEqual(self.audit().returncode, 0)
        self.stage('sample.txt')
        self.put('sample.txt', 'þ'.encode())
        self.assertNotEqual(self.audit().returncode, 0)

    def test_names_are_checked(self):
        name = bytes([116, 104]).decode() + '.txt'
        self.put(name, b'ok')
        self.stage(name)
        self.assertNotEqual(self.audit().returncode, 0)

    def test_control_is_frozen(self):
        name = 'control' + os.sep + 'README.md'
        self.put(name, b'changed')
        self.stage(name)
        result = self.audit()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'baseline', result.stdout)


if __name__ == '__main__':
    unittest.main()
