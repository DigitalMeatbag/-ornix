"""Reject distinct names converging on one canonical spelling."""
from glyph import normalize


def unique_names(names, context):
    seen = {}
    for name in names:
        dest = normalize(name)
        if dest in seen and seen[dest] != name:
            raise ValueError('Canonical name collision in ' + context + ': ' +
                             repr(seen[dest]) + ' / ' + repr(name) + ' -> ' + repr(dest))
        seen[dest] = name
    return seen
