"""C token adapter: canonical names plus exact string escape semantics."""
import re
from glyph import normalize
from names import unique_names

LITERAL = rb'(?:u8|u|U|L)?"(?:\\.|[^"\\])*"'
MARKER = rb'^[ \t]*#[ \t]+[0-9][^\n]*(?:\n|$)'
GAP = rb'(?:\s|' + MARKER + rb')*'
UCN = rb'\\(?:u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8})'
WORD = rb'(?:[A-Za-z_\x80-\xff]|' + UCN + rb')(?:[A-Za-z_0-9\x80-\xff]|' + UCN + rb')*'
TOKENS = re.compile(rb'(?P<directive>^[ \t]*#[^\n]*(?:\n|$))|'
                    rb'(?P<strings>' + LITERAL + rb'(?:' + GAP + LITERAL + rb')*)|'
                    rb"(?P<char>'(?:\\.|[^'\\])*')|"
                    rb'(?P<word>' + WORD + rb')', re.S | re.M)
STRINGS = re.compile(rb'(?P<prefix>u8|u|U|L)?"(?P<body>(?:\\.|[^"\\])*)"', re.S)
ESCAPE = re.compile(rb'\\(?:[0-7]{1,3}|x[0-9a-fA-F]+|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)', re.S)
SIMPLE = dict(zip(b'abfnrtv', [7, 8, 12, 10, 13, 9, 11]))
NATIVE = {b'fall' + bytes([116, 104]) + b'rough',
          b'__fall' + bytes([116, 104]) + b'rough__',
          b'no_sanitize_' + bytes([116, 104]) + b'read',
          b'__no_sanitize_' + bytes([116, 104]) + b'read__',
          b'__builtin_' + bytes([116, 104]) + b'read_pointer',
          b'__' + bytes([116, 104]) + b'read',
          b'_' + bytes([84, 104]) + b'read_local',
          b'__atomic_' + bytes([116, 104]) + b'read_fence'}


def unescape(data, wide=False):
    def one(m):
        s = m.group()[1:]
        if s[:1] in (b'u', b'U'):
            return chr(int(s[1:], 16)).encode()
        if s[:1] == b'x':
            value = int(s[1:], 16)
            return chr(value).encode() if wide else bytes([value & 255])
        if s[:1] in b'01234567':
            value = int(s, 8)
            return chr(value).encode() if wide else bytes([value & 255])
        if s[0] in SIMPLE:
            return bytes([SIMPLE[s[0]]])
        if s == b'\n':
            return b''
        return s
    return ESCAPE.sub(one, data)


def quote(data):
    return b'"' + b''.join(bytes([v]) if 32 <= v < 127 and v not in (34, 92)
                           else ('\\%03o' % v).encode() for v in data) + b'"'


def quote_wide(data):
    out = []
    for c in data.decode('utf8'):
        v = ord(c)
        if 32 <= v < 127 and v not in (34, 92):
            out.append(c)
        elif v < 128:
            out.append('\\%03o' % v)
        elif v <= 65535:
            out.append('\\u%04x' % v)
        else:
            out.append('\\U%08x' % v)
    return ('"' + ''.join(out) + '"').encode()


def canonical_c(data, native=NATIVE):
    def identifier(raw):
        return re.sub(UCN, lambda m: chr(int(m.group()[2:], 16)).encode(), raw)
    unique_names((identifier(m.group()) for m in TOKENS.finditer(data)
                  if m.lastgroup == 'word' and m.group() not in native), 'C identifiers')
    def token(m):
        if m.lastgroup == 'strings':
            markers = re.findall(MARKER, m.group(), flags=re.M)
            clean = re.sub(MARKER, b'', m.group(), flags=re.M)
            parts = list(STRINGS.finditer(clean))
            prefixes = {p.group('prefix') or b'' for p in parts} - {b''}
            if len(prefixes) > 1:
                raise ValueError('Mixed string encodings')
            prefix = next(iter(prefixes), b'')
            wide = prefix in (b'L', b'u', b'U')
            value = normalize(b''.join(unescape(p.group('body'), wide=wide) for p in parts))
            value = quote_wide(value) if wide else quote(value)
            return prefix + value + (b'\n' + b''.join(markers) if markers else b'')
        if m.lastgroup == 'word':
            word = identifier(m.group())
            return word if word in native else normalize(word)
        return normalize(m.group())
    return TOKENS.sub(token, data)
