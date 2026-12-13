"""Verify transported guest bytes; no compilation or image assembly occurs here."""
import hashlib
import re

ARTIFACTS = {'empty.bin', 'abc.bin', 'opaque.bin', 'tcc-stage1', 'tcc-stage2',
             'libtcc1.a', 'build', 'elfscan', 'evidence', 'make-native',
             'independent', 'made', 'probe.a'}
ARTIFACTS.add('musl-objects.log')
ARTIFACTS.update({'crt1.c.o', 'crti.s.o', 'crtn.s.o', 'tcc-stage3', 'reproduced-startup'})
ARTIFACTS.update({'libtcc1.o', 'va_list.o', 'alloca86_64.o', 'bt.o', 'odd.o', 'weak.o',
                  'independent.c', 'Makefile', 'included.mk', 'tail.mk', 'head.mk'})


def extract_files(transcript, expected):
    result = {}
    lines = iter(transcript.replace(b'\r', b'').splitlines())
    for line in lines:
        if line[:11] != b'FILE_BEGIN ':
            continue
        fields = line.split()
        if len(fields) != 4:
            raise ValueError('Invalid artifact header')
        _, name, size, digest = fields
        name = name.decode('utf8')
        if name not in expected or name in result:
            raise ValueError('Unexpected or duplicate artifact')
        size = int(size)
        prefix = '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/'
        limit = 33554432 if name in ('cc1', 'cc1plus', prefix + 'cc1', prefix + 'cc1plus') else 16777216
        if name == 'libbackend.a':
            limit = 40 * 1024 ** 2
        if not 0 <= size <= limit or not re.fullmatch(b'[0-9a-f]{64}', digest):
            raise ValueError('Invalid artifact size or hash')
        raw = bytearray()
        for payload in lines:
            if payload == b'FILE_END':
                break
            if not re.fullmatch(b'[0-9a-f]{2,128}', payload) or len(payload) % 2:
                raise ValueError('Invalid artifact encoding: ' + repr(payload[:160]))
            raw.extend(bytes.fromhex(payload.decode()))
            if len(raw) > size:
                raise ValueError('Artifact exceeds declared size')
        else:
            raise ValueError('Truncated artifact record')
        data = bytes(raw)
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
