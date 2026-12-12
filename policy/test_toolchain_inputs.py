"""Exercise native declared-text gates, stream splits, and opaque payloads."""
import os
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.name == 'posix' and shutil.which('gcc'), 'Builder C compiler required')
class InputGates(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = self.temporary.name
        self.tool = self.folder + '/gate'
        root = __file__.rsplit(os.sep, 2)[0]
        source = r'''
#include "binutils-text.h"
int main(int argc, char **argv) {
  unsigned char buffer[65536];
  size_t size;
  if (argc != 2) return 2;
  if (!strcmp(argv[1], "source")) {
    FILE *copy = gt_source(stdin);
    while ((size = fread(buffer, 1, sizeof(buffer), copy)))
      if (fwrite(buffer, 1, size, stdout) != size) return 3;
    return fclose(copy) != 0;
  }
  size = fread(buffer, 1, sizeof(buffer), stdin);
  if (!strcmp(argv[1], "text")) gt_text(buffer, size, 0);
  else if (!strcmp(argv[1], "binary")) gt_binary(buffer, size, 1);
  else return 2;
  return fwrite(buffer, 1, size, stdout) != size;
}
'''
        stream = open(self.folder + '/gate.c', 'w')
        stream.write(source)
        stream.close()
        subprocess.run(['gcc', '-Wall', '-Wextra', '-Werror', '-I' + root + '/guest',
                        self.folder + '/gate.c', '-o', self.tool], check=True)

    def tearDown(self):
        self.temporary.cleanup()

    def check(self, data, mode, valid):
        result = subprocess.run([self.tool, mode], input=data, capture_output=True)
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, data)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'binutils:', result.stderr)
            self.assertEqual(result.stdout, b'')

    def test_source_splits_and_utf8(self):
        for offset in [0, 4094, 4095, 4096, 8191]:
            for pair in [bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]:
                self.check(b' ' * offset + pair + b'\n', 'source', False)
            self.check(b' ' * offset + 'þÞtH\n'.encode(), 'source', True)

    def test_malformed_and_nul_text(self):
        for data in [b'a\0b', bytes([255]), bytes([192, 175]), bytes([237, 160, 128]),
                     bytes([244, 144, 128, 128]), bytes([195])]:
            self.check(data, 'text', False)
            self.check(data, 'source', False)

    def test_elf_names_and_opaque_payload(self):
        source = self.folder + '/probe.s'
        obj = self.folder + '/probe.o'
        payload = bytes([116, 104, 84, 72, 255, 0, 195])
        open(source, 'w').write('.globl probe\nprobe: ret\n.data\n.byte '
                               + ','.join(map(str, payload)) + '\n')
        subprocess.run(['as', source, '-o', obj], check=True)
        data = open(obj, 'rb').read()
        self.check(data, 'binary', True)
        bad = data.replace(b'probe\0', bytes([116, 104, 111, 98, 101, 0]))
        self.assertNotEqual(bad, data)
        self.check(bad, 'binary', False)
        self.check(data.replace(b'probe\0', bytes([255, 114, 111, 98, 101, 0])), 'binary', False)
        self.check(data.replace(b'.data\0', bytes([46, 116, 104, 116, 97, 0])), 'binary', False)
        self.check(data[:40], 'binary', False)

    def test_archive_member_and_index_names(self):
        source = self.folder + '/probe.c'
        obj = self.folder + '/probe.o'
        archive = self.folder + '/probe.a'
        open(source, 'w').write('int probe(void) { return 7; }\n')
        subprocess.run(['gcc', '-c', source, '-o', obj], check=True)
        subprocess.run(['ar', 'rcs', archive, obj], check=True)
        data = open(archive, 'rb').read()
        self.check(data, 'binary', True)
        self.check(data.replace(b'probe.o/', bytes([116, 104, 111, 98, 101, 46, 111, 47])), 'binary', False)
        self.check(data.replace(b'probe\0', bytes([116, 104, 111, 98, 101, 0])), 'binary', False)
        self.check(b'!<' + bytes([116, 104]) + b'in>\n', 'binary', False)
