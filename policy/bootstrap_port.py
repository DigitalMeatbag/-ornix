"""Canonical source ingestion rejects identifier mergers before conversion."""
import re
from glyph import normalize
from names import unique_names

TOKENS = re.compile(rb'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'
                    rb"'(?:\\.|[^'\\])*'|(?P<word>[A-Za-z_\x80-\xff][A-Za-z_0-9\x80-\xff]*)", re.S)


def source(data, c_source=False):
    data.decode('utf8')
    if b'\0' in data:
        raise ValueError('Opaque source input')
    if c_source:
        unique_names((v.group() for v in TOKENS.finditer(data) if v.lastgroup == 'word'),
                     'bootstrap C identifiers')
    return normalize(data)
