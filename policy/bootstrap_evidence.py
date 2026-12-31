"""Verify transported guest bytes; no compilation or image assembly occurs here."""
import hashlib
import io
import re
from glyph import normalize

ARTIFACTS = {'empty.bin', 'abc.bin', 'opaque.bin', 'tcc-stage1', 'tcc-stage2',
             'libtcc1.a', 'build', 'elfscan', 'evidence', 'make-native',
             'independent', 'made', 'probe.a'}
ARTIFACTS.add('musl-objects.log')
ARTIFACTS.update({'crt1.c.o', 'crti.s.o', 'crtn.s.o', 'tcc-stage3', 'reproduced-startup'})
ARTIFACTS.update({'libtcc1.o', 'va_list.o', 'alloca86_64.o', 'bt.o', 'odd.o', 'weak.o',
                  'independent.c', 'Makefile', 'included.mk', 'tail.mk', 'head.mk'})


def unpack(encoded, size):
    raw = bytearray()
    i = 0
    while i < len(encoded):
        tag = encoded[i]
        i += 1
        count = tag+1 if tag < 128 else tag-124
        if len(raw)+count > size or len(raw) % 65536 + count > 65536:
            raise ValueError('Oversized packed record')
        if tag < 128:
            if i+count > len(encoded):
                raise ValueError('Short literal')
            raw.extend(encoded[i:i+count])
            i += count
        else:
            if i+2 > len(encoded):
                raise ValueError('Short copy')
            dist = encoded[i]*256 + encoded[i+1]
            i += 2
            if not count <= dist <= len(raw) % 65536:
                raise ValueError('Invalid copy')
            pos = len(raw)-dist
            raw.extend(raw[pos:pos+count])
    return bytes(raw)


def extract_files(transcript, expected):
    return extract_stream(io.BytesIO(transcript), expected)


def extract_stream(stream, expected):
    result = {}
    for line in stream:
        packed = line[:10] == b'FILE_PACK '
        if not packed and line[:11] != b'FILE_BEGIN ':
            if line[:5] == b'FILE_':
                raise ValueError('Unexpected file marker')
            continue
        if len(line) > 1024 or line[-1:] != b'\n':
            raise ValueError('Invalid file header extent')
        fields = line.split()
        if len(fields) != 4:
            raise ValueError('Invalid artifact header')
        _, name, size, digest = fields
        name = name.decode('utf8')
        if name not in expected or name in result or normalize(fields[1]) != fields[1]:
            raise ValueError('Unexpected or duplicate artifact')
        if not re.fullmatch(b'[0-9]{1,8}', size):
            raise ValueError('Invalid size')
        size = int(size)
        prefix = '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/'
        limit = 33554432 if name in ('cc1', 'cc1plus', prefix + 'cc1', prefix + 'cc1plus') else 16777216
        if name == 'libbackend.a':
            limit = 40 * 1024 ** 2
        if not 0 <= size <= limit or not re.fullmatch(b'[0-9a-f]{64}', digest):
            raise ValueError('Invalid artifact size or hash')
        raw = bytearray()
        bound = 2*size if packed else size
        while True:
            payload = stream.readline(132)
            if payload[-1:] != b'\n':
                raise ValueError('Truncated artifact record')
            payload = payload[:-1].rstrip(b'\r')
            if payload == b'FILE_END':
                break
            if not re.fullmatch(b'[0-9a-f]{2,128}', payload) or len(payload) % 2:
                raise ValueError('Invalid artifact encoding: ' + repr(payload[:160]))
            if len(raw) + len(payload)//2 > bound:
                raise ValueError('Artifact exceeds declared size')
            raw.extend(bytes.fromhex(payload.decode()))
        data = unpack(raw, size) if packed else bytes(raw)
        if len(data) != size or hashlib.sha256(data).hexdigest().encode() != digest:
            raise ValueError('Native and external artifact hash mismatch')
        result[name] = data
    if set(result) != expected:
        raise ValueError('Missing native artifacts')
    return result


def extract(transcript):
    result = extract_files(transcript, ARTIFACTS)
    vectors = {'empty.bin': b'', 'abc.bin': b'abc',
               'opaque.bin': bytes(v % 256 for v in range(9000))}
    if any(result[k] != v for k, v in vectors.items()):
        raise ValueError('Native hash or opaque byte regression')
    return result
