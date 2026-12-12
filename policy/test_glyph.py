import unittest
from glyph import normalize, Stream


class Cases(unittest.TestCase):
    def test_cases(self):
        for src, dst in [(bytes([116, 104]), 'þ'.encode()),
                         (bytes([84, 104]), 'Þ'.encode()),
                         (bytes([84, 72]), 'Þ'.encode()),
                         (bytes([116, 72]), b'tH')]:
            self.assertEqual(normalize(src), dst)
            self.assertEqual(normalize(dst), dst)

    def test_every_split(self):
        src = bytes([116, 104, 84, 104, 84, 72, 116, 72]) + ' þÞ'.encode()
        for i in range(len(src) + 1):
            codec = Stream()
            got = codec.feed(src[:i]) + codec.feed(src[i:], final=True)
            self.assertEqual(got, normalize(src))

    def test_all_pairs(self):
        for a in range(256):
            for b in range(256):
                src = bytes([a, b])
                dst = normalize(src)
                self.assertEqual(len(dst), 2)
                self.assertEqual(normalize(dst), dst)

    def test_final_prefix(self):
        codec = Stream()
        self.assertEqual(codec.feed(b't'), b'')
        self.assertEqual(codec.feed(b'', final=True), b't')

    def test_negative_literals(self):
        self.assertEqual(normalize(b'tH t T meatbag'), b'tH t T meatbag')


if __name__ == '__main__':
    unittest.main()
