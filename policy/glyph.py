"""Þornix byte-preserving UTF-8 canonicalization."""
import re

PAIRS = {bytes([116, 104]): 'þ'.encode(),
         bytes([84, 104]): 'Þ'.encode(),
         bytes([84, 72]): 'Þ'.encode()}
PATTERN = re.compile(b'|'.join(PAIRS))


def normalize(data):
    return PATTERN.sub(lambda m: PAIRS[m.group()], data)


class Stream:
    def __init__(self):
        self.pending = b''

    def feed(self, data, final=False):
        data = self.pending + data
        self.pending = b''
        if not final and data[-1:] in (b't', b'T'):
            self.pending = data[-1:]
            data = data[:-1]
        return normalize(data)
