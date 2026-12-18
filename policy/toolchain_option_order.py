"""Independent collation experiment on pinned option sources, never an awk pass."""
import os
import re
import sys
from glyph import normalize
from toolchain_as import load, save, sha
from toolchain_recipe import inputs, pinned, projected
from toolchain_script_scope import REPLAY
from toolchain_awk_replay import PINS


def records(streams):
    # Model opt-gaþer.awk before sorting. Only LF ends a source line.
    rows = []
    active = False
    for stream in streams:
        lines = stream.split(b'\n')
        if lines[-1] == b'':
            lines.pop()
        for line in lines:
            if re.match(rb'^[ \t]*(;|$)', line):
                active = False
            elif line[:1] not in (b' ', b'\t'):
                if active:
                    rows[-1] += bytes([28]) + line
                else:
                    rows.append(line)
                    active = True
    return rows


def weights(row, upper):
    # Numeric C-locale collation weights only. Payloads never change.
    result = []
    for c in row.decode():
        if c == 'þ':
            result.extend((116, 104))
        elif c == 'Þ':
            result.extend((84, upper))
        else:
            result.extend(c.encode())
    return tuple(result)


def generate(rows, key):
    unique = {}
    for row in rows:
        if unique.setdefault(key(row), row) != row:
            raise ValueError('Ambiguous collation')
    return b''.join(row + b'\n' for row in sorted(rows, key=key))


def experiment(base, dest):
    root, spec, plan = inputs(base)
    names = spec['option_inputs']
    streams = [projected(root, plan, n) for n in names]
    rows = records(streams)
    reference = normalize(pinned(root + '/build/gcc/optionlist', PINS['optionlist']))
    replay = base + '/awk-25/report.json'
    pinned(replay, REPLAY)
    actual = pinned(base + '/awk-25/canonical-optionlist', load(replay)['results']['canonical-optionlist']['actual'])
    if generate(rows, lambda row: row) != actual or actual == reference:
        raise ValueError('Unexplained baseline')
    candidates = {}
    for upper in (72, 104):
        data = generate(rows, lambda row: weights(row, upper))
        candidates[str(upper)] = dict(sha256=sha(data), identical=data == reference)
    if os.access(dest, os.F_OK):
        raise ValueError('Retained experiment')
    save(dest, dict(accepted=False, native=False, awk_passed=False, inputs=names, records=len(rows),
                    reference=sha(reference), byte_order=sha(actual), candidates=candidates))
    print(len(rows), candidates)


if __name__ == '__main__':
    experiment(*sys.argv[1:])
    raise SystemExit(2)
