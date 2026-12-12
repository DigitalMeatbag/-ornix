import struct
import hashlib
import unittest
from elf import canonical_elf, canonical_archive


class BinarySafety(unittest.TestCase):
    def declared_object(self):
        raw = bytes([116, 104, 0, 116, 72, 0])
        src = bytearray(512)
        src[:6] = b'\177ELF' + bytes([2, 1])
        struct.pack_into('<Q', src, 40, 256)
        struct.pack_into('<HH', src, 58, 64, 4)
        src[64:70] = raw
        src[80:82] = bytes([116, 104])
        src[120:127] = b'\0label\0'
        struct.pack_into('<IBBHQQ', src, 144, 1, 1, 0, 1, 0, len(raw))
        struct.pack_into('<IIQQQQIIQQ', src, 320, 0, 1, 2, 0, 64, len(raw), 0, 0, 1, 0)
        struct.pack_into('<IIQQQQIIQQ', src, 384, 0, 2, 0, 0, 144, 24, 3, 0, 8, 24)
        struct.pack_into('<IIQQQQIIQQ', src, 448, 0, 3, 0, 0, 120, 7, 0, 0, 1, 0)
        return bytes(src), {b'label': (len(raw), hashlib.sha256(raw).hexdigest())}

    def test_declared_object_only(self):
        src, tables = self.declared_object()
        dst = canonical_elf(src, tables)
        self.assertEqual(dst[64:70], 'þ\0tH\0'.encode())
        self.assertEqual(src[:64] + src[70:], dst[:64] + dst[70:])

    def test_declared_object_requires_exact_digest(self):
        src, tables = self.declared_object()
        tables[b'label'] = (6, '0' * 64)
        self.assertRaisesRegex(ValueError, 'mismatch', canonical_elf, src, tables)

    def test_executable_object_is_refused(self):
        src, tables = self.declared_object()
        data = bytearray(src)
        struct.pack_into('<Q', data, 328, 6)
        self.assertRaisesRegex(ValueError, 'mismatch', canonical_elf, bytes(data), tables)

    def image(self, flags=32, kind=1, unit=1):
        raw = bytes([116, 104])
        src = bytearray(256)
        src[:6] = b'\177ELF' + bytes([2, 1])
        struct.pack_into('<Q', src, 40, 128)
        struct.pack_into('<HH', src, 58, 64, 2)
        src[64:66] = raw
        src[80:82] = raw
        struct.pack_into('<I', src, 196, kind)
        struct.pack_into('<Q', src, 200, flags)
        struct.pack_into('<QQ', src, 216, 80, 2)
        struct.pack_into('<Q', src, 248, unit)
        return bytes(src)

    def test_only_declared_strings_change(self):
        src = self.image()
        dst = canonical_elf(src)
        self.assertEqual(dst[64:66], bytes([116, 104]))
        self.assertEqual(dst[80:82], 'þ'.encode())
        self.assertEqual(src[:80] + src[82:], dst[:80] + dst[82:])

    def test_compressed_strings_are_opaque(self):
        src = self.image(flags=32 | 2048)
        self.assertEqual(canonical_elf(src), src)

    def test_numeric_constants_are_opaque(self):
        src = self.image(flags=16, unit=2)
        self.assertEqual(canonical_elf(src), src)

    def test_archive_index_offsets_are_preserved(self):
        index = struct.pack('>II', 1, 0x7468) + bytes([116, 104, 0])
        head = b'/'.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6)
        head += b'0'.ljust(8) + str(len(index)).encode().ljust(10) + b'`\n'
        src = b'!<arch>\n' + head + index + b'\n'
        dst = canonical_archive(src)
        self.assertEqual(dst[68:76], index[:8])
        self.assertEqual(dst[76:79], 'þ'.encode() + b'\0')

    def test_archive_symbol_collision_fails(self):
        names = bytes([84, 104, 0, 84, 72, 0])
        index = struct.pack('>III', 2, 100, 200) + names
        head = b'/'.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6)
        head += b'0'.ljust(8) + str(len(index)).encode().ljust(10) + b'`\n'
        self.assertRaisesRegex(ValueError, 'collision', canonical_archive,
                               b'!<arch>\n' + head + index)


if __name__ == '__main__':
    unittest.main()
