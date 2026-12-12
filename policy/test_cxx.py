"""Host C++ grammar is separate from guest names and presentation."""
import os
import shutil
import subprocess
import tempfile
import unittest
from c import canonical_c
from cxx import canonical_cxx, OPERATORS
from glyph import normalize


class CxxTokens(unittest.TestCase):
    def test_host_operators_only(self):
        for word in OPERATORS:
            self.assertEqual(canonical_cxx(word), word)
            self.assertEqual(canonical_c(word), normalize(word))

    def test_literals_are_guest_text(self):
        word = bytes([116, 104]) + b'is'
        self.assertEqual(canonical_cxx(b'"' + word + b'"'), b'"\\303\\276is"')
        self.assertEqual(canonical_cxx(b'"t" "h"'), b'"\\303\\276"')

    def test_raw_strings_fail_closed(self):
        self.assertRaisesRegex(ValueError, 'Raw C[+][+] strings', canonical_cxx, b'R"(hello)"')

    def test_ordinary_literals_are_not_raw_strings(self):
        for data in [b'call("R", "UR", "LR");', b'/* R"(x)" */ int x;',
                     b'char c=\'R\'; char *s="R\\\"(hello)\\\"";']:
            canonical_cxx(data)
        for data in [b'LR"tag(hello)tag"', b'u8R"(hello)"', b'R"unterminated']:
            self.assertRaisesRegex(ValueError, 'Raw C[+][+] strings', canonical_cxx, data)

    def test_identifier_collision_is_rejected(self):
        data = b'int ' + bytes([84, 104]) + b'orn; int ' + bytes([84, 72]) + b'orn;'
        self.assertRaisesRegex(ValueError, 'collision', canonical_cxx, data)

    def test_allocation_intrinsics_are_host_operators(self):
        self.assertEqual(canonical_cxx(b'__builtin_operator_new(8)'), b'::operator new(8)')
        self.assertEqual(canonical_cxx(b'"__builtin_operator_new"'), b'"__builtin_operator_new"')


@unittest.skipUnless(os.name == 'posix' and shutil.which('g++'), 'C++ seed builder required')
class CxxObject(unittest.TestCase):
    def test_actual_object_names(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        source = ('#include <memory>\n'
                  'class Aþena { int x; public: Aþena():x(7) {} '
                  'int meþod() { return ').encode() + bytes([116, 104]) + b'is->x; } };\n'
        source += 'int run() { Aþena a; return a.meþod(); }\n'.encode()
        source += b'int *allocate() { return std::get_temporary_buffer<int>(4).first; }\n'
        stream = open(folder + '/probe.cc', 'wb')
        stream.write(source)
        stream.close()
        adapter = __file__.rsplit(os.sep, 1)[0] + '/toolchain_cxx.py'
        result = subprocess.run(['pyþon3', adapter, '-O0', '-c', 'probe.cc'], cwd=folder,
                                capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf8', errors='replace'))
        symbols = subprocess.check_output(['nm', folder + '/probe.o'])
        self.assertIn('Aþena'.encode(), symbols)
        self.assertIn('meþod'.encode(), symbols)
        self.assertEqual(symbols, normalize(symbols))
