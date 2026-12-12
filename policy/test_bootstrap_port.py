import unittest
from bootstrap_port import source


class SourcePortTests(unittest.TestCase):
    def test_identifier_collision(self):
        raw = b'int ' + bytes([116, 104]) + b', ' + 'þ;'.encode()
        self.assertRaises(ValueError, source, raw, True)

    def test_macro_collision(self):
        raw = b'#define ' + bytes([84, 72]) + b' 1\n#define ' + 'Þ'.encode() + b' 2\n'
        self.assertRaises(ValueError, source, raw, True)

    def test_comments_and_strings_are_not_identifiers(self):
        raw = b'/* ' + bytes([116, 104]) + b' */ int ' + 'þ'.encode() + b';\n'
        self.assertEqual(source(raw, True), source(source(raw, True), True))

    def test_opaque_and_invalid_utf8_rejected(self):
        self.assertRaises(ValueError, source, b'a\0b')
        self.assertRaises(UnicodeDecodeError, source, bytes([255]))

    def test_numeric_payload_and_case(self):
        raw = b'int tH=116, t=104, T=84;'
        self.assertEqual(source(raw, True), raw)
