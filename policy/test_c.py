import unittest
from c import canonical_c, unescape


class Tokens(unittest.TestCase):
    def test_escapes(self):
        self.assertEqual(unescape(b'\\011hello'), b'\011hello')
        self.assertEqual(unescape(b'\\x74\\150'), bytes([116, 104]))

    def test_escape_boundary(self):
        self.assertEqual(canonical_c(b'"\\' + bytes([116, 104]) + b'e"'), b'"\\011he"')

    def test_adjacent_literals(self):
        self.assertEqual(canonical_c(b'"t" "h"'), b'"\\303\\276"')

    def test_encoded_pair(self):
        self.assertEqual(canonical_c(b'"\\164\\150"'), b'"\\303\\276"')

    def test_wide_glyph_is_one_codepoint(self):
        self.assertEqual(canonical_c(b'L"' + bytes([116, 104]) + b'"'), b'L"\\u00fe"')
        self.assertEqual(canonical_c('u"Þ"'.encode()), b'u"\\u00de"')

    def test_wide_numeric_escapes_retain_codepoints(self):
        self.assertEqual(canonical_c(b'L"\\303\\276"'), b'L"\\u00c3\\u00be"')

    def test_identifiers(self):
        name = b'k' + bytes([116, 104]) + b'read'
        self.assertEqual(canonical_c(name), 'kþread'.encode())

    def test_line_marker_is_not_a_literal(self):
        src = b'# 42 "x.h"\n"hello",\n'
        self.assertEqual(canonical_c(src), src)

    def test_host_tls_grammar_preserves_guest_names_and_literals(self):
        keyword = b'__' + bytes([116, 104]) + b'read'
        word = b'_' + bytes([84, 104]) + b'read_local'
        name = b'a' + bytes([116, 104]) + b'ena'
        for native in [keyword, word]:
            self.assertEqual(canonical_c(native + b' int ' + name + b';'),
                             native + ' int aþena;'.encode())
        self.assertEqual(canonical_c(b'"' + keyword + b'"'), b'"__\\303\\276read"')

    def test_pair_across_line_marker(self):
        src = b'"t"\n# 42 "x.h"\n"h",'
        self.assertEqual(canonical_c(src), b'"\\303\\276"\n# 42 "x.h"\n,')


if __name__ == '__main__':
    unittest.main()
