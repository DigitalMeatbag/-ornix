import unittest
from link import canonical_link


class Linker(unittest.TestCase):
    def test_unicode_symbol_is_quoted(self):
        src = b'init_' + bytes([116, 104]) + b'read_union = .;'
        self.assertEqual(canonical_link(src), '"init_þread_union" = .;'.encode())

    def test_sections_and_existing_quotes(self):
        src = 'KEEP(*(__þermal_table)) "þfoo"'.encode()
        self.assertEqual(canonical_link(src), 'KEEP(*("__þermal_table")) "þfoo"'.encode())


if __name__ == '__main__':
    unittest.main()
