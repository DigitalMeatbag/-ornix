"""GNU linker grammar adapter for canonical Unicode symbols."""
import re
from glyph import normalize

TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|/\*.*?\*/|[A-Za-z_.$/\u0080-\uffff][A-Za-z_.$/0-9?*+\-\u0080-\uffff]*', re.S)


def canonical_link(data):
    text = normalize(data).decode()
    def one(m):
        word = m.group()
        if word[:1] == '"' or word[:2] == '/*':
            return word
        return '"' + word + '"' if any(ord(c) > 127 for c in word) else word
    return TOKENS.sub(one, text).encode()
