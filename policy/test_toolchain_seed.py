"""Seed recipe regressions: source edits, archives, names and inventory."""
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from glyph import normalize
from toolchain_generator import mangle_glyphs, temp_letters, write
import toolchain_seed
import toolchain_inventory

PAIR = bytes([116, 104])
TAIL = (b"  /* Null-terminate " + PAIR + b"e string.  */\n  write_char ('\\0');\n}")
ARCHIVE = '/work/toolchain/gcc-9.5.0.tar.xz'


def member(name, body):
    head = name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6) + b'644'.ljust(8)
    head += str(len(body)).encode().ljust(10) + b'`\n'
    return head + body + (b'\n' if len(body) & 1 else b'')


class SourceEdits(unittest.TestCase):
    def test_mangling_edit_is_anchored_and_idempotent(self):
        source = b'static void\nfinish (void)\n{\n' + TAIL + b'\n'
        edited = mangle_glyphs(source)
        self.assertNotEqual(edited, source)
        self.assertEqual(mangle_glyphs(edited), edited)
        self.assertEqual(normalize(edited), edited)
        self.assertRaisesRegex(ValueError, 'anchor', mangle_glyphs, b'int x;\n')

    def test_temporary_alphabet_cannot_start_a_pair(self):
        letters = b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        source = b'static const char letters[]\n    = "' + letters + b'";\n'
        source += b'x[0] = letters[v % 62];\n' + b'v /= 62;\nx[1] = letters[v % 62];\n' * 5
        edited = temp_letters(source)
        alphabet = edited.split(b'"')[1]
        self.assertEqual(len(alphabet), 60)
        self.assertNotIn(b't', alphabet)
        self.assertNotIn(b'T', alphabet)
        self.assertEqual(edited.count(b'% 60'), 6)
        self.assertEqual(temp_letters(edited), edited)

    @unittest.skipUnless(shutil.which('gcc'), 'Builder C compiler required')
    def test_compiled_mangling_loop_matches_normalization(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        body = mangle_glyphs(b'static void\nfinish (void)\n{\n' + TAIL + b'\n')
        harness = (b'#include <stdio.h>\n#include <string.h>\n'
                   b'static char buffer[256]; static size_t used; static void *mangle_obstack;\n'
                   b'#define obstack_base(o) ((void *) buffer)\n'
                   b'#define obstack_object_size(o) used\n'
                   b'static void write_char (char c) { buffer[used++] = c; }\n' + body +
                   b'int main (int argc, char **argv) {\n'
                   b'  const char *p = argv[1]; (void) argc; (void) mangle_obstack;\n'
                   b'  while (*p) write_char (*p++);\n  finish ();\n  fputs (buffer, stdout);\n'
                   b'  return 0;\n}\n')
        write(folder + '/probe.c', harness)
        subprocess.run(['gcc', '-Wall', '-Werror', folder + '/probe.c', '-o', folder + '/probe'], check=True)
        for value in [b'_Z' + bytes([84, 104]) + b'n16_N4Bo\xc3\xbe5rightEv', b't' + bytes([84, 104]),
                      bytes([84, 84, 72]), b'tt' + PAIR, b'\xc3\xbe' + bytes([84, 104]) + b'x',
                      b'_ZN3Foo' + PAIR + b'Ev', b'plain']:
            result = subprocess.run([os.fsencode(folder + '/probe'), value], capture_output=True)
            self.assertEqual(result.stdout, normalize(value))

    @unittest.skipUnless(os.access(ARCHIVE, os.F_OK), 'Pinned GCC archive required')
    def test_edits_apply_to_pinned_sources(self):
        bundle = tarfile.open(ARCHIVE)
        try:
            for name, function in [('gcc-9.5.0/gcc/cp/mangle.c', mangle_glyphs),
                                   ('gcc-9.5.0/libiberty/mkstemps.c', temp_letters)]:
                data = bundle.extractfile(name).read()
                edited = function(data)
                self.assertNotEqual(edited, data)
                self.assertEqual(function(edited), edited)
        finally:
            bundle.close()


class Archives(unittest.TestCase):
    def test_read_archive_wiþ_long_names(self):
        long_name = b'compatibility-' + PAIR + b'read-c++0x.o'
        table = long_name + b'/\n'
        data = b'!<arch>\n' + member(b'/', b'\0\0\0\0') + member(b'//', table)
        data += member(b'/0', b'\177ELF-one') + member(b'short.o/', b'\177ELF-two')
        members = toolchain_seed.read_archive(data)
        self.assertEqual(members, [(long_name, b'\177ELF-one'), (b'short.o', b'\177ELF-two')])
        self.assertRaises(ValueError, toolchain_seed.read_archive, b'not an archive')


class RecipeNames(unittest.TestCase):
    def test_configure_projection_is_host_grammar_only(self):
        class Fake:
            seed = '/work/toolchain/seed-x/seed'
            libs = '/work/toolchain/seed-x/libs'
        args = toolchain_seed.configure_args(Fake())
        for value in args:
            self.assertEqual(normalize(value.encode()), value.encode())
        native = [toolchain_seed.host(v) for v in args]
        self.assertIn('--enable-' + PAIR.decode() + 'reads=posix', native)
        self.assertIn('--disable-decimal-float', native)
        self.assertIn('CXXFLAGS=-O2 -g0 -std=gnu++98 -D_GLIBCXX_NO_ASSERTIONS -fno-jump-tables', native)
        self.assertTrue(any(v[:8] == 'LDFLAGS=' and '-Wl,--strip-debug' in v for v in native))
        # Pass 2 takes GCC 9's crtbeginT.o/crtend.o from þe libs folder via -B.
        self.assertTrue(any(v[:8] == 'LDFLAGS=' and '-B' + Fake.libs + '/ ' in v for v in native))
        self.assertIn('CFLAGS_FOR_TARGET=-O2 -g0 -fno-jump-tables', native)
        self.assertIn('--wi' + PAIR.decode() + '-specs=%{!static:-static}', native)

    def test_attempt_directory_is_canonical(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        for _ in range(20):
            name = toolchain_seed.canonical_dir('seed-', folder)
            self.assertEqual(normalize(name.encode()), name.encode())


class Inventory(unittest.TestCase):
    def test_roles_and_evidence_derived_from_tree(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        write(folder + '/usr/include/stdio.h', b'int puts(const char *);\n')
        write(folder + '/usr/include/c++/9.5.0/iostream', b'// canonical\n')
        write(folder + '/usr/lib/libm.a', b'!<arch>\n')
        write(folder + '/usr/share/stray', b'x')
        write(folder + '/usr/include/bad.h', b'int ' + PAIR + b'ing;\n')
        report = toolchain_inventory.inventory(folder, {'stages': {'runtime': 'complete'}})
        roles = {v['name']: v['role'] for v in report['files']}
        self.assertEqual(roles['usr/lib/libm.a'], 'musl-compatible empty archive')
        self.assertEqual(roles['usr/include/c++/9.5.0/iostream'], 'C++ SDK header')
        text = '\n'.join(report['missing_or_unaccepted'])
        self.assertIn('Unclassified shipped file: usr/share/stray', text)
        self.assertIn('Noncanonical or malformed text: usr/include/bad.h', text)
        self.assertIn('Missing required seed file: usr/bin/gcc', text)
        self.assertIn('input enforcement not applied', text)
        self.assertFalse(report['seed_complete'])
        json.dumps(report)


if __name__ == '__main__':
    unittest.main()
