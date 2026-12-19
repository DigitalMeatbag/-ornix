"""Guest version recipe, strict input parsing and source binding."""
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from toolchain_config_inventory import version_header
from toolchain_consume import BATCH
from toolchain_version import plan, steps
import toolchain_version_inputs as vi


class VersionTests(unittest.TestCase):
    def test_guest_recipe(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        exe = tmp.name + '/version'
        subprocess.run(['gcc', '-O2', '/repo/guest/version-header.c', '-o', exe], check=True)
        for raw in (b'9.5.0\n', b'12.23.45\n', b'0.01.02\n'):
            result = subprocess.run([exe], input=raw, capture_output=True, check=True)
            self.assertEqual(result.stdout, version_header(raw))
            self.assertFalse(result.stderr)
        for raw in (b'', b'9.5.0', b'9.5.0\n0', b'9.5.0\n\0', b'.5.0\n', b'9.x.0\n',
                    b'9..0\n', b'1' * 32 + b'.2.3\n'):
            result = subprocess.run([exe], input=raw, capture_output=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (2, b'', b''))

    def test_plan(self):
        self.assertRaises(ValueError, plan, '', 159)
        self.assertEqual(BATCH[161], 45)
        self.assertEqual([k for k, _, _ in steps()], ['DRIVER', 'REJECT', 'GENERATE'])
        self.assertIn('/src/repro/BASE-VER', steps()[-1][1])

    @patch.object(vi, 'pinned')
    @patch.object(vi, 'verify')
    @patch.object(vi, 'manifest')
    def test_binding(self, manifest, verify, pinned):
        report = dict(version_passed=True, expected='digest')
        manifest.return_value = report
        verify.return_value = report, b'header'
        pinned.return_value = b'header'
        native = {}
        vi.add_version('', native)
        self.assertEqual(native['host/bversion.h']['data'], b'header')
        self.assertRaises(ValueError, vi.add_version, '', native)
        pinned.return_value = b'changed'
        self.assertRaises(ValueError, vi.add_version, '', {})
        verify.return_value = {}, b'header'
        self.assertRaises(ValueError, vi.add_version, '', {})
