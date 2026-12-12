"""GCC input-gate source hooks against þe pinned tree, plus gate semantics."""
import os
import random
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from glyph import normalize
import toolchain_gcc_inputs

ARCHIVE = '/work/toolchain/gcc-9.5.0.tar.xz'
PAIRS = [bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]
RECIPE_FILES = ['gcc/gengtype-state.c', 'libcpp/lex.c', 'gcc/genmatch.c', 'gcc/gensupport.c'] + [
    'gcc/' + v for v in ['genattr-common.c', 'genattrtab.c', 'genemit.c', 'genpeep.c',
                         'genrecog.c', 'genpreds.c', 'genhooks.c', 'gentarget-def.c']]


def read(file):
    stream = open(file, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


def store(file, data):
    stream = open(file, 'wb')
    try:
        stream.write(data)
    finally:
        stream.close()


def hooked():
    return [v[0] for v in toolchain_gcc_inputs.edits()]


FIXTURE = {}


def setUpModule():
    if not os.access(ARCHIVE, os.R_OK):
        return
    from toolchain_sources import SOURCES, fetch
    fetch('/work/toolchain', SOURCES[0], offline=True)
    FIXTURE['temporary'] = tempfile.TemporaryDirectory()
    FIXTURE['pristine'] = FIXTURE['temporary'].name + '/pristine'
    wanted = {'gcc-9.5.0/' + v for v in hooked() + RECIPE_FILES}
    bundle = tarfile.open(ARCHIVE)
    try:
        members = [m for m in bundle if m.name in wanted]
        bundle.extractall(FIXTURE['pristine'], members=members, filter='data')
    finally:
        bundle.close()
    if len(members) != len(wanted):
        raise ValueError('Pinned archive lacks a hooked file')


def tearDownModule():
    if 'temporary' in FIXTURE:
        FIXTURE['temporary'].cleanup()


@unittest.skipUnless(os.access(ARCHIVE, os.R_OK), 'Pinned GCC archive not cached at ' + ARCHIVE +
                     '; run inside þe toolchain builder wiþ glyph-toolchain-work mounted')
class PinnedPort(unittest.TestCase):
    def tree(self, name):
        dest = FIXTURE['temporary'].name + '/' + name + '/input'
        shutil.copytree(FIXTURE['pristine'], dest)
        return dest.rsplit('/', 1)[0]

    def snapshot(self, root):
        result = {}
        for base, dirs, files in os.walk(root):
            for item in files:
                result[base + '/' + item] = read(base + '/' + item)
        return result

    def test_pristine_port_and_applied_marker(self):
        root = self.tree('pristine-port')
        records = toolchain_gcc_inputs.port(root, '/opt/glyph/gcc-text.h')
        self.assertEqual([v['name'] for v in records], hooked())
        for record in records:
            self.assertNotEqual(record['original_sha256'], record['sha256'])
            self.assertTrue(record['purpose'])
            data = read(root + '/input/gcc-9.5.0/' + record['name'])
            self.assertEqual(data.count(b'#include "/opt/glyph/gcc-text.h"'), 1)
        before = self.snapshot(root)
        self.assertRaisesRegex(ValueError, 'already applied', toolchain_gcc_inputs.port,
                               root, '/opt/glyph/gcc-text.h')
        self.assertEqual(self.snapshot(root), before)

    def test_composes_after_existing_recipe(self):
        import toolchain_gcc
        import toolchain_case
        from toolchain_generator import cpp_glyphs, pattern_cases, driver_specs, predicate_names
        root = self.tree('recipe-order')
        source = root + '/input/gcc-9.5.0'
        toolchain_gcc.port(source)
        for name, operation in [('libcpp/lex.c', cpp_glyphs), ('gcc/genmatch.c', pattern_cases),
                                ('gcc/gcc.c', driver_specs), ('gcc/gensupport.c', predicate_names)]:
            data = read(source + '/' + name)
            changed = operation(data)
            self.assertNotEqual(changed, data, name)
            store(source + '/' + name, changed)
        toolchain_case.port(source + '/gcc')
        driver = read(source + '/gcc/gcc.c')
        records = toolchain_gcc_inputs.port(source)
        self.assertEqual(len(records), len(hooked()))
        data = read(source + '/gcc/gcc.c')
        # Þe spec-scanner rewrite survives unchanged alongside þe new gates.
        self.assertIn(driver_specs(driver)[driver.index(b'p += (unsigned char) *p == 195'):][:40], data)
        self.assertIn(b'glyph_arguments (argc, argv, 0);', data)
        lexer = read(source + '/libcpp/lex.c')
        self.assertNotIn(b'gcc-text.h', lexer)

    def test_anchor_mismatch_leaves_tree_untouched(self):
        root = self.tree('mismatch')
        file = root + '/input/gcc-9.5.0/gcc/varasm.c'
        data = read(file)
        store(file, data.replace(b'assemble_name_raw (FILE *file', b'assemble_name_rav (FILE *file'))
        before = self.snapshot(root)
        self.assertRaises(ValueError, toolchain_gcc_inputs.port, root)
        self.assertEqual(self.snapshot(root), before)


HARNESS = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include "gcc-text.h"
const char *glyph_output_name;
int main(int argc, char **argv) {
  static unsigned char buffer[1 << 20];
  size_t size;
  if (argc < 2) return 2;
  if (!strcmp(argv[1], "args")) { glyph_arguments(argc - 2, argv + 2, atoi(argv[2] + 1)); return 0; }
  if (!strcmp(argv[1], "file")) { glyph_output_name = argv[2]; glyph_file(argv[2]); return 0; }
  size = fread(buffer, 1, sizeof(buffer), stdin);
  if (!strcmp(argv[1], "text")) glyph_text(buffer, size, 0);
  else if (!strcmp(argv[1], "canonical")) glyph_canonical((char *) buffer, size);
  else return 2;
  return fwrite(buffer, 1, size, stdout) != size;
}
'''


@unittest.skipUnless(os.name == 'posix' and shutil.which('gcc') and shutil.which('g++'),
                     'Builder C and C++ compilers required')
class GateSemantics(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = self.temporary.name
        root = __file__.rsplit(os.sep, 2)[0]
        store(self.folder + '/gate.c', HARNESS.encode())
        self.tools = []
        for compiler, flags in [('gcc', ['-std=gnu99']), ('g++', ['-x', 'c++', '-std=gnu++98'])]:
            tool = self.folder + '/gate-' + compiler
            subprocess.run([compiler] + flags + ['-Wall', '-Wextra', '-Werror', '-I' + root + '/guest',
                            self.folder + '/gate.c', '-o', tool], check=True)
            self.tools.append(tool)

    def tearDown(self):
        self.temporary.cleanup()

    def run_gate(self, args, data=b''):
        return [subprocess.run([tool] + args, input=data, capture_output=True) for tool in self.tools]

    def check(self, args, valid, data=b''):
        for result in self.run_gate(args, data):
            if valid:
                self.assertEqual(result.returncode, 0, result.stderr)
            else:
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, b'gcc: error: noncanonical declared text, '
                                                b'malformed input, or unsupported mode\n')
                self.assertEqual(result.stdout, b'')

    def test_text_pairs_utf8_nul(self):
        for pair in PAIRS:
            self.check(['text'], False, b'int legacy_' + pair + b';\n')
            self.check(['text'], False, b'/* ' + pair + b' */\n')
        self.check(['text'], True, 'int paþ, Þing, tH, t, T; /* þ */\n'.encode() + b't')
        for bad in [b'\xc0\xaf', b'\xed\xa0\x80', b'\xe2\x82', b'\x80', b'\xf5\x80\x80\x80',
                    b'\xf4\x90\x80\x80', b'a\0b']:
            self.check(['text'], False, bad)
        self.check(['text'], True, '\U0010ffff é'.encode())

    def test_canonical_matches_policy(self):
        generator = random.Random(7)
        alphabet = bytes([116, 84, 104, 72, 95, 120, 195, 190])
        for count in range(400):
            data = bytes(generator.choice(alphabet) for v in range(generator.randrange(0, 24)))
            for result in self.run_gate(['canonical'], data):
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, normalize(data))

    def test_arguments(self):
        for kind in ['k0', 'k1', 'k2']:
            self.check(['args', kind, '-O2', '-mcmodel=kernel', '-finput-charset=UTF-8'], True)
            self.check(['args', kind, '-D' + 'legacy_'], True)
            self.check(['args', kind, ('-Dlegacy_' + bytes([116, 104]).decode())], False)
            for option in ['-fplugin=x.so', '-flto', '-flto=auto', '-fuse-linker-plugin',
                           '--output-pch=a.gch', '-fpch-preprocess', '-remap',
                           '-finput-charset=latin1', '-fexec-charset=EBCDIC-US',
                           '-fwide-exec-charset=UTF-16', '-fprofile-use', '-fauto-profile']:
                self.check(['args', kind, option], False)
        self.check(['args', 'k2', '-plugin', 'x.so'], False)
        self.check(['args', 'k2', '-x'], True)
        self.check(['args', 'k0', '-x', 'c++', 'a.cc'], True)
        self.check(['args', 'k0', '-xassembler-wiþ-cpp', 'a.S'], True)
        for language in ['lto', 'objective-c', 'ada', 'go']:
            self.check(['args', 'k0', '-x', language], False)
        self.check(['args', 'k0', '-x'], False)

    def test_file_backstop_and_owned_removal(self):
        good = self.folder + '/good.s'
        store(good, '.string "t\\150"\nlabel_þ:\n'.encode())
        self.check(['file', good], True)
        self.assertTrue(os.access(good, os.F_OK))
        for pair in PAIRS:
            bad = self.folder + '/bad.s'
            for tool in self.tools:
                store(bad, b'\t.string "' + pair + b'"\n')
                result = subprocess.run([tool, 'file', bad], capture_output=True)
                self.assertEqual(result.returncode, 1)
                self.assertFalse(os.access(bad, os.F_OK))
        self.check(['file', '/dev/null'], True)
        self.assertTrue(os.access('/dev/null', os.F_OK))


if __name__ == '__main__':
    unittest.main()
