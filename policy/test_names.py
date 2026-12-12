import unittest
from names import unique_names
from c import canonical_c


class Collisions(unittest.TestCase):
    def test_case_fold_collision(self):
        a = bytes([84, 104]) + b'ing'
        b = bytes([84, 72]) + b'ing'
        self.assertRaisesRegex(ValueError, 'collision', unique_names, [a, b], 'filenames')

    def test_existing_glyph_collision(self):
        self.assertRaisesRegex(ValueError, 'collision', canonical_c,
                               b'int ' + bytes([116, 104]) + b'ing; int ' + 'þing;'.encode())

    def test_repeated_name_and_negatives(self):
        self.assertEqual(len(unique_names([b'tH', b't', b'T', b'meatbag', b'tH'], 'names')), 4)

    def test_preprocessor_unicode_collision(self):
        src = b'extern int ' + bytes([116, 104]) + b'ing; extern int \\U000000feing;'
        self.assertRaisesRegex(ValueError, 'collision', canonical_c, src)


if __name__ == '__main__':
    unittest.main()
