"""Generator vocabulary, include projection, and native identifier regressions."""
import os
import shutil
import subprocess
import tempfile
import json
import unittest
from unittest.mock import patch
from bootstrap_port import source
from glyph import normalize
from toolchain_generator import vocabulary, host_view, write, cpp_display
from toolchain_view_cxx import projection, temporary_source


PAIR = bytes([116, 104])


class GeneratorVocabulary(unittest.TestCase):
    def test_source_name(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        bad = tempfile.mkstemp(prefix=PAIR.decode(), dir=folder)
        name = folder + os.sep + 'unit.cc'
        good = (os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY), name)
        mock = patch('tempfile.mkstemp', side_effect=[bad, good])
        mock.start()
        try:
            self.assertEqual(temporary_source(folder), name)
            self.assertFalse(os.access(bad[1], os.F_OK))
        finally:
            mock.stop()

    def test_identifier_printer(self):
        src = (b'cpp_output_token (const\n\t  if (name[i] & ~0x7F)\n\t    {\n'
               b'\t      unsigned char buffer[10];')
        edited = cpp_display(src)
        self.assertIn(b'fwrite (name + i, 1, 2, fp);', edited)
        self.assertEqual(cpp_display(edited), edited)
        self.assertRaises(ValueError, cpp_display, src + src)

    def test_projection_ignores_unpublished_generator_headers(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        build = folder + '/build/gcc'
        write(folder + '/words.json', b'[]')
        write(build + '/tm-constrs.h', b'#define CONSTRAINTS 1\n')
        # A generator can move its temporary header immediately after listdir.
        fixture = patch('toolchain_view_cxx.os.listdir', return_value=['tmp-constrs.h', 'tm-constrs.h'])
        fixture.start()
        try:
            _, overlay = projection(folder, build)
        finally:
            fixture.stop()
        self.assertEqual(os.listdir(overlay), ['tm-constrs.h'])

    def test_collision_before_view_publication(self):
        for values in [[b'int ' + PAIR + b';', 'int þ;'.encode()],
                       [b'int ' + bytes([84, 104]) + b';', b'int ' + bytes([84, 72]) + b';']]:
            self.assertRaisesRegex(ValueError, 'collision', vocabulary, values)

    def test_annotations_expressions_and_macro_fragments(self):
        native = b'int leng' + PAIR + b'; const char *x="GSS_WI' + bytes([84, 72]) + b'_OPS";'
        words = vocabulary([native])
        canonical = source(native, True)
        self.assertEqual(host_view(canonical, words),
                         b'int leng' + PAIR + b'; const char *x="GSS_WI' + 'Þ_OPS";'.encode())
        self.assertEqual(host_view('GSS_WIÞ_OPS_CHECK'.encode(), words),
                         b'GSS_WI' + bytes([84, 72]) + b'_OPS_CHECK')
        self.assertRaisesRegex(ValueError, 'Ambiguous', host_view, 'UNKNOWN_ÞOKEN'.encode(), words)

    def test_include_filenames_and_ordinary_literals(self):
        data = '#include "oþer.h"\nchar *p="paþ";\n'.encode()
        self.assertEqual(host_view(data, {}), b'#include "o' + PAIR + b'er.h"\nchar *p="pa'
                         + 'þ";\n'.encode())
        self.assertEqual(host_view(b'may_negate_wi\\U000000feout_overflow_p', {}),
                         b'may_negate_wi' + PAIR + b'out_overflow_p')


@unittest.skipUnless(os.name == 'posix' and shutil.which('g++'), 'Builder C++ compiler required')
class GeneratedCompilation(unittest.TestCase):
    def test_native_generator_case_conversion(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        from toolchain_generator import write
        root = __file__.rsplit(os.sep, 2)[0]
        code = b'''#include "toolchain-case.h"
int main(int argc, char **argv) {
  if (argc != 3) return 2;
  if (!strcmp(argv[1], "span")) glyph_upper_span(stdout, argv[2], strlen(argv[2]));
  else { glyph_upper_name(argv[2]); fputs(argv[2], stdout); }
  return 0;
}
'''
        write(folder + '/case.c', code)
        subprocess.run(['gcc', '-Wall', '-Wextra', '-Werror', '-I' + root + '/guest',
                        folder + '/case.c', '-o', folder + '/case'], check=True)
        for mode in ['span', 'copy']:
            for value in ['', 'þÞ_tH_name', 'truþ_and', 'oþer', 'boþ', 'abc_Z']:
                result = subprocess.run([folder + '/case', mode, value], capture_output=True)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, normalize(value.upper().encode()))
            for raw in [bytes([195]), bytes([195, 0]), bytes([255])]:
                if 0 in raw:
                    continue
                result = subprocess.run([os.fsencode(folder + '/case'), mode.encode(), raw], capture_output=True)
                self.assertNotEqual(result.returncode, 0)

    def test_library_configuration_scope_and_dependency_names(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        from toolchain_generator import write
        write(folder + '/words.json', b'[]')
        write(folder + '/build/gcc/config.h', b'#define CONFIG_SIZE 32\n')
        write(folder + '/build/libcpp/config.h', b'#define CONFIG_SIZE 64\n')
        write(folder + '/input/libcpp/probe.c', b'#include "config.h"\n'
              b'int main() { return CONFIG_SIZE != 64; }\n')
        os.mkdir(folder + '/build/libcpp/.deps')
        adapter = __file__.rsplit(os.sep, 1)[0] + '/toolchain_view_cxx.py'
        env = dict(os.environ, GLYPH_GCC_PROJECTION=folder)
        result = subprocess.run(['pyþon3', adapter, '-c', folder + '/input/libcpp/probe.c',
                                 '-MMD', '-MP', '-MF', '.deps/probe.d', '-o', 'probe.o'],
                                cwd=folder + '/build/libcpp', env=env, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        stream = open(folder + '/build/libcpp/.deps/probe.d', 'rb')
        deps = stream.read()
        stream.close()
        self.assertIn((folder + '/input/libcpp/probe.c').encode(), deps)
        self.assertNotIn(b'/tmp', deps.replace(folder.encode(), b'ROOT'))
        subprocess.run(['g++', folder + '/build/libcpp/probe.o', '-o', folder + '/probe'], check=True)
        subprocess.run([folder + '/probe'], check=True)

    def test_projection_before_preprocessing_and_actual_symbols(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        word = b'leng' + PAIR
        macro = b'WI' + bytes([84, 72]) + b'_FIELD'
        header = b'#define ' + macro + b'(x) ((x).' + word + b')\n'
        native = b'#include "o' + PAIR + b'er.h"\nstruct A' + PAIR + b'ena { int ' + word + b'; };\n'
        native += b'int main() { A' + PAIR + b'ena a = {7}; return ' + macro + b'(a) != 7; }\n'
        words = vocabulary([header, native])
        for name, data in [(b'o' + PAIR + b'er.h', header), (b'probe.cc', native)]:
            stream = open(folder + '/' + name.decode(), 'wb')
            stream.write(host_view(source(data, True), words))
            stream.close()
        adapter = __file__.rsplit(os.sep, 1)[0] + '/toolchain_cxx.py'
        result = subprocess.run(['pyþon3', adapter, '-c', 'probe.cc', '-o', 'probe.o'],
                                cwd=folder, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        symbols = subprocess.check_output(['nm', folder + '/probe.o'])
        self.assertEqual(normalize(symbols), symbols)
        subprocess.run(['g++', folder + '/probe.o', '-o', folder + '/probe'], check=True)
        subprocess.run([folder + '/probe'], check=True)
