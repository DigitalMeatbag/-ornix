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
  if (argc > 2 && !strcmp(argv[1], "arguments")) {
    gt_arguments(argc - 2, argv + 2, argv[2]);
    return 0;
  }
  if (argc == 3 && !strcmp(argv[1], "tempname")) return !gt_temp_name(argv[2]);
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
        subprocess.run(['gcc', '-Wall', '-Wextra', '-Werror', '-DGT_ZLIB', '-I' + root + '/guest',
                        self.folder + '/gate.c', '-o', self.tool, '-lz'], check=True)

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

    def arguments(self, program, args, valid):
        result = subprocess.run([self.tool, 'arguments', program] + args, capture_output=True)
        if valid:
            self.assertEqual(result.returncode, 0, (program, args, result.stderr))
        else:
            self.assertNotEqual(result.returncode, 0, (program, args))
            self.assertIn(b'binutils:', result.stderr)

    def test_driver_value_options(self):
        pair = bytes([116, 104])
        for program, args in [('as', ['-I', 'dir']), ('as', ['-Idir']), ('as', ['-I', 'þ-dir', 'x.s']),
                              ('ld', ['-Ldir', '-lname']), ('ld', ['-L', 'dir', '-l', 'name']),
                              ('ld', ['-L/seed/lib', '-lc', '-static']), ('ld', ['-lþ', '-Lþ']),
                              ('ld', ['-libc']), ('objcopy', ['-I', 'elf64-x86-64', 'a.o', 'b.o'])]:
            self.arguments(program, [v.encode() for v in args], True)
        for program, args in [('as', [b'-I', b'dir-' + pair]), ('as', [b'-I' + pair]),
                              ('as', [b'-Idir' + bytes([255])]), ('as', [b'-I']),
                              ('ld', [b'-L' + pair]), ('ld', [b'-lx' + pair]), ('ld', [b'-L', pair]),
                              ('ld', [b'-l', b'x' + pair]), ('ld', [b'-lib']), ('ld', [b'-librar']), ('ld', [b'-libraryz']),
                              ('ld', [b'-l=x']), ('ld', [b'-export-dynamic']), ('ld', [b'-Ttext=0']),
                              ('ld', [b'-omagic']), ('ld', [b'-Iloader']), ('nm', [b'-Ldir']),
                              ('objcopy', [b'-Obinary']), ('objcopy', [b'-I', b'binary']),
                              ('objcopy', [b'-Ibinary']), ('ar', [b'-Ldir'])]:
            self.arguments(program, args, False)

    def test_long_name_table_padding(self):
        source = self.folder + '/probe.c'
        obj = self.folder + '/probe.o'
        open(source, 'w').write('int probe(void) { return 7; }\n')
        subprocess.run(['gcc', '-c', source, '-o', obj], check=True)
        body = open(obj, 'rb').read()

        def member(name, data):
            header = (name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6)
                      + b'644'.ljust(8) + str(len(data)).encode().ljust(10) + b'`\n')
            return header + data + (b'\n' if len(data) & 1 else b'')

        def archive(table, references):
            return (b'!<arch>\n' + member(b'//', table)
                    + b''.join(member(b'/' + str(v).encode(), body) for v in references))

        first, second = b'long-member-name-alpha.o/\n', b'long-member-name-beta.o/\n'
        entries = first + second
        self.assertEqual(len(entries) & 1, 1)
        refs = [0, len(first)]
        # GNU ar counts one "\n" pad inside an odd table (as in Phase IV libc.a).
        self.check(archive(entries + b'\n', refs), 'binary', True)
        spare = b'spare-unused-name.o/\n'
        self.assertEqual(len(entries + spare) & 1, 0)
        self.check(archive(entries + spare, refs), 'binary', True)
        pair = bytes([116, 104])
        self.check(archive(entries.replace(b'alpha', b'a' + pair + b'aa') + b'\n', refs), 'binary', False)
        self.check(archive(entries + spare.replace(b'unused', b'un' + pair + b'ed'), refs), 'binary', False)
        self.check(archive(entries + b'\n' + pair, refs), 'binary', False)
        for table in [entries + b'\n\n\n', entries + spare + b'\n', entries + spare + b'\n\n',
                      entries + b'\nX', first + b'\n' + second + b'\n', entries[:-2] + b'\n',
                      b'\n\n', b'']:
            self.check(archive(table, refs), 'binary', False)
        # Member references must name an entry start, never þe padding.
        self.check(archive(entries + b'\n', [0, len(entries)]), 'binary', False)
        self.check(archive(entries + b'\n', [1]), 'binary', False)

    def test_temporary_name_screen(self):
        pair = bytes([116, 104])
        for name in [b'stAbcdef', b'/tmp/ccxyz.o', 'stþ'.encode(), b'tH']:
            self.assertEqual(subprocess.run([self.tool, 'tempname', name]).returncode, 0)
        for name in [b's' + pair + b'abcd', b'stT' + bytes([72]) + b'ab', b'stT' + bytes([104]), b'abc' + pair]:
            self.assertEqual(subprocess.run([self.tool, 'tempname', name]).returncode, 1)

    def section(self, data, wanted):
        table, count, names = (int.from_bytes(data[40:48], 'little'), int.from_bytes(data[60:62], 'little'),
                               int.from_bytes(data[62:64], 'little'))
        base = int.from_bytes(data[table + names * 64 + 24:table + names * 64 + 32], 'little')
        for i in range(count):
            row = data[table + i * 64:table + i * 64 + 64]
            start = base + int.from_bytes(row[0:4], 'little')
            if data[start:data.index(b'\0', start)] == wanted:
                return (int.from_bytes(row[8:16], 'little'), int.from_bytes(row[24:32], 'little'),
                        int.from_bytes(row[32:40], 'little'))
        raise AssertionError('Missing section')

    def test_non_alloc_declared_strings(self):
        pair = bytes([116, 104])
        source, obj, packed = self.folder + '/s.s', self.folder + '/s.o', self.folder + '/z.o'
        open(source, 'wb').write(b'.globl probe\nprobe: ret\n'
                                 b'.section .rodata.str1.1,"aMS",@progbits,1\n.asciz "\\164\\150e"\n'
                                 b'.section .debug_str,"MS",@progbits,1\n.asciz "probe-zzQQ"\n'
                                 + b'.ascii "compressible-probe-"\n' * 64 + b'.byte 0\n'
                                 b'.section .comment,"MS",@progbits,1\n.asciz "probe-yyRR"\n'
                                 b'.section .debug_line_str,"",@progbits\n.asciz "probe-xxSS"\n')
        subprocess.run(['as', '--nocompress-debug-sections', source, '-o', obj], check=True)
        data = open(obj, 'rb').read()
        for old in [b'zzQQ', b'yyRR', b'xxSS']:
            self.assertIn(old, data)
        # Allocated string literals are program data and stay opaque.
        self.assertIn(pair + b'e\0', data)
        self.check(data, 'binary', True)
        for old in [b'zzQQ', b'yyRR', b'xxSS']:
            self.check(data.replace(old, b'zz' + pair), 'binary', False)
        self.check(data.replace(b'zzQQ', b'zz' + bytes([255, 0])), 'binary', False)
        for text, valid in [(data, True), (data.replace(b'zzQQ', b'zz' + pair), False)]:
            open(obj, 'wb').write(text)
            subprocess.run(['objcopy', '--compress-debug-sections=zlib-gabi', obj, packed], check=True)
            compressed = open(packed, 'rb').read()
            flags, offset, size = self.section(compressed, b'.debug_str')
            self.assertTrue(flags & 0x800)
            self.check(compressed, 'binary', valid)
        open(obj, 'wb').write(data)
        subprocess.run(['objcopy', '--compress-debug-sections=zlib-gabi', obj, packed], check=True)
        good = open(packed, 'rb').read()
        flags, offset, size = self.section(good, b'.debug_str')
        for at, value in [(0, 2), (0, 9), (8, int.from_bytes(good[offset + 8:offset + 16], 'little') + 1),
                          (8, 0), (8, 1 << 40)]:
            bad = bytearray(good)
            bad[offset + at:offset + at + (4 if at == 0 else 8)] = value.to_bytes(4 if at == 0 else 8, 'little')
            self.check(bytes(bad), 'binary', False)
        bad = bytearray(good)
        bad[offset + 24:offset + size] = bytes(size - 24)
        self.check(bytes(bad), 'binary', False)
