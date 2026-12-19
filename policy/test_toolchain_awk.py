"""Private generator dispatch, strict file snapshots and publication tests."""
import os
import shutil
import subprocess
import tempfile
import unittest

from glyph import normalize
from toolchain_awk import FLAGS, PINS, jobs_header, port, replace, sha, steps
from toolchain_cc1 import commands
from toolchain_make_build import cases
from toolchain_script_profile import ARCHIVE


class Jobs(unittest.TestCase):
    def test_dispatch(self):
        source = dict(awk_probe={})
        plan = commands(source)
        self.assertEqual(plan, steps(source))
        self.assertEqual([names.split()[0] for tag, _, names in plan if tag == 'AWKGEN'], list(PINS))
        for _, cmd, _ in plan:
            self.assertEqual(normalize(cmd.encode()), cmd.encode())
            self.assertLess(len(cmd.encode()), 800)

    def test_edit_anchor(self):
        for text in ('', 'xx'):
            self.assertRaises(ValueError, replace, text, 'x', 'y')


@unittest.skipUnless(os.access(ARCHIVE, os.R_OK) and shutil.which('gcc') and
                     os.access('/out/toolchain/vb2/recipe-145-37/package/seed-initramfs.gz', os.R_OK),
                     'Needs pinned BusyBox, retained helper and gcc')
class Boundaries(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = tmp.name
        self.write('probe.c', port())
        subprocess.run(['sh', '-ec', 'gzip -dc /out/toolchain/vb2/recipe-145-37/package/seed-initramfs.gz | '
                        'cpio -i --quiet --to-stdout src/guest/sha256-core.h > sha256-core.h'],
                       cwd=self.folder, check=True)
        for n in ('awk-private.h', 'make-utf8.h'):
            shutil.copyfile('/repo/guest/' + n, self.folder + '/' + ('private.h' if n == 'awk-private.h' else n))

    def write(self, name, data):
        f = open(self.folder + '/' + name, 'wb')
        f.write(data)
        f.close()

    def build(self, files, jobs):
        pins = ['static const char *const pins[][2] = {']
        for name, data in files.items():
            self.write(name, data)
            pins.append('{"%s", "%s"},' % (name, sha(data)))
        self.write('pins.h', ('\n'.join(pins) + '\n};\n').encode())
        self.write('jobs.h', jobs_header(jobs))
        subprocess.run(['gcc'] + FLAGS + ['probe.c', '-o', 'probe'], cwd=self.folder, check=True)

    def run_job(self, name, expected=None):
        r = subprocess.run(['./probe', name], cwd=self.folder, capture_output=True, timeout=5)
        self.assertEqual((r.returncode, r.stdout, r.stderr),
                         (2, b'', b'awk rejected\n') if expected is None else (0, expected, b''), name)

    def test_refill_and_eof(self):
        files = {'copy.awk': b'{print}\n'}
        jobs = {}
        outputs = {}
        for row in cases():
            if row['mode'] not in ('file', 'eof'):
                continue
            name = row['name']
            data = b'x' * row['offset'] + bytes.fromhex(row['hex'])
            files[name] = data
            jobs[name] = ['-f', 'copy.awk', name]
            outputs[name] = data + b'\n' if row['good'] else None
        files.update({'first': b't', 'second': b'h', 'left': bytes([195]), 'right': bytes([190])})
        jobs['separate'] = ['-f', 'copy.awk', 'first', 'second']
        jobs['broken'] = ['-f', 'copy.awk', 'left', 'right']
        self.build(files, jobs)
        for n, expected in outputs.items():
            self.run_job(n, expected)
        self.run_job('separate', b't\nh\n')
        self.run_job('broken')
        self.write('first', b'valid but changed')
        self.run_job('separate')

    def test_programs_and_effects(self):
        bodies = {
            'key': 'a["t" "h"] = 1',
            'output': 'printf "t"; printf "h"',
            'case': 'print toupper("þ")',
            'pipe': 'print "x" | "echo x > marker"',
            'write': 'print "x" > "marker"',
            'system': 'system("echo x > marker")',
            'read': 'getline x < "marker"',
            'nul': 'printf "%c", 0',
            'good': 'wiþ_arg = "tH"; print lengþ(wiþ_arg), wiþ_arg',
        }
        files = {n: ('{ print "prefix"; ' + code + ' }\n').encode() for n, code in bodies.items()}
        files['bad'] = b'#' + b'x'*8190 + bytes([84,72])
        files['late'] = b'BEGIN { print "prefix" }\n#' + b'x'*16384 + bytes([255])
        files['data'] = b'z\n'
        jobs = {n: ['-f', n, 'data'] for n in bodies}
        jobs['late'] = ['-f', 'late', 'data']
        jobs['bad'] = ['-f', 'good', '-f', 'bad', 'data']
        self.build(files, jobs)
        for n in jobs:
            self.run_job(n, b'prefix\n2 tH\n' if n == 'good' else None)
        self.assertFalse(os.access(self.folder + '/marker', os.F_OK))
        self.write('good', b'BEGIN {print 1}\n')
        self.run_job('good')
        for bad in ('-f', '-e', '../good', 'good=1', 'GOOD', 'þ'):
            self.run_job(bad)
