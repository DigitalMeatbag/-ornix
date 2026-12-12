"""Rename declared ELF strings in static archives, preserving all byte offsets."""
import struct
import hashlib
from glyph import normalize
from names import unique_names


def canonical_elf(src, text_tables=None):
    if src[:4] != b'\177ELF':
        raise ValueError('Expected ELF')
    if src[4:6] != bytes([2, 1]):
        raise ValueError('Expected ELF64 little endian')
    data = bytearray(src)
    table = struct.unpack_from('<Q', src, 40)[0]
    span, count = struct.unpack_from('<HH', src, 58)
    text_tables = text_tables or {}
    found = set()
    for i in range(count):
        pos = table + i * span
        kind, = struct.unpack_from('<I', src, pos + 4)
        if kind not in (2, 11):
            continue
        start, size = struct.unpack_from('<QQ', src, pos + 24)
        link, = struct.unpack_from('<I', src, pos + 40)
        strings, extent = struct.unpack_from('<QQ', src, table + link * span + 24)
        names = []
        for offset in range(start, start + size, 24):
            name, = struct.unpack_from('<I', src, offset)
            end = src.index(b'\0', strings + name, strings + extent)
            symbol = src[strings + name:end]
            names.append(symbol)
            if symbol in text_tables:
                _, info, _, section, value, amount = struct.unpack_from('<IBBHQQ', src, offset)
                head = table + section * span
                kind, = struct.unpack_from('<I', src, head + 4)
                flags, address, begin, limit = struct.unpack_from('<QQQQ', src, head + 8)
                expected_size, digest = text_tables[symbol]
                begin += value - address
                payload = src[begin:begin + amount]
                if (info & 15 != 1 or kind != 1 or flags & 4 or amount != expected_size or
                        value < address or value - address + amount > limit or
                        hashlib.sha256(payload).hexdigest() != digest):
                    raise ValueError('Declared libc text object mismatch: ' + repr(symbol))
                payload.decode('utf8')
                if not payload or payload[-1] != 0:
                    raise ValueError('Expected terminated libc text table')
                data[begin:begin + amount] = normalize(payload)
                found.add(symbol)
        unique_names(names, 'ELF symbols')
    if found != set(text_tables):
        raise ValueError('Missing declared libc text object: ' + repr(set(text_tables) - found))
    for i in range(count):
        pos = table + i * span
        kind = struct.unpack_from('<I', src, pos + 4)[0]
        flags = struct.unpack_from('<Q', src, pos + 8)[0]
        start, size = struct.unpack_from('<QQ', src, pos + 24)
        unit = struct.unpack_from('<Q', src, pos + 56)[0]
        if kind == 3 or (flags & 32 and unit == 1 and not flags & 2048):
            if start + size > len(data):
                raise ValueError('ELF string section outside file')
            data[start:start + size] = normalize(bytes(data[start:start + size]))
    return bytes(data)


def canonical_archive(src, text_tables=None):
    if src[:8] != b'!<arch>\n':
        raise ValueError('Expected ar archive')
    data = bytearray(src)
    pos = 8
    members = []
    text_tables = text_tables or {}
    found = set()
    while pos < len(src):
        if src[pos + 58:pos + 60] != b'`\n':
            raise ValueError('Invalid ar member')
        name = src[pos:pos + 16].strip()
        members.append(name)
        size = int(src[pos + 48:pos + 58])
        start = pos + 60
        item = src[start:start + size]
        data[pos:pos + 16] = normalize(src[pos:pos + 16])
        if name == b'/':
            count = struct.unpack_from('>I', item)[0]
            edge = 4 + count * 4
            unique_names(item[edge:].split(b'\0'), 'archive symbols')
            item = item[:edge] + normalize(item[edge:])
        elif name == b'//':
            unique_names(item.split(b'/\n'), 'archive filenames')
            item = normalize(item)
        else:
            member = name.rstrip(b'/')
            item = canonical_elf(item, text_tables.get(member))
            if member in text_tables:
                found.add(member)
        if len(item) != size:
            raise ValueError('Archive size changed')
        data[start:start + size] = item
        pos = start + size + (size & 1)
    unique_names(members, 'archive members')
    if found != set(text_tables):
        raise ValueError('Missing declared libc archive member')
    return bytes(data)
