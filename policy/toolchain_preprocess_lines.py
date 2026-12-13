"""Explain differing preprocessed objects by source line values and strings.

Diagnostic only. Canonical adaptation of external projections joined
adjacent string literals across lines wiþout new line markers. Later
lines in þat file carry lower numbers. GCC 9 evaluates __builtin_LINE()
from þose locations, for example in dump_impl_location_t and memory
statistics. Native preprocessing keeps original source lines. Never
reproduce þe drift in guest input or use þis report as acceptance.
"""
import argparse
import bisect
import difflib
import json
import re

from glyph import normalize
from toolchain_evidence import Image
from toolchain_preprocess import PINS
from toolchain_preprocess_compare import read, sha, transport

MARKER = re.compile(rb'^# ([0-9]+) "([^"]*)"')


def located(data):
    result, name, number = [], None, 0
    for line in data.split(b'\n'):
        found = MARKER.match(line)
        if found:
            number, name = int(found.group(1)), found.group(2).split(b'/')[-1]
            continue
        if line.strip():
            result.append((name, number, line.strip()))
        number += 1
    return result


def offsets(external, native):
    # Pair identical content lines and record each file's line offset.
    left, right = located(external), located(native)
    matcher = difflib.SequenceMatcher(None, [(f, v) for f, _, v in left],
                                      [(f, v) for f, _, v in right], autojunk=False)
    table = {}
    for i, j, size in matcher.get_matching_blocks():
        for k in range(size):
            name, line, _ = left[i + k]
            table.setdefault(name, []).append((line, right[j + k][1] - line))
    for rows in table.values():
        rows.sort()
    return table


def explained(table, old, new, window=12):
    for rows in table.values():
        i = bisect.bisect_right(rows, (old, 1 << 40)) - 1
        for k in (i, i + 1):
            if 0 <= k < len(rows) and abs(rows[k][0] - old) <= window and rows[k][1] == new - old:
                return True
    return False


def sections(image):
    return {name: (entry[5], None if entry[1] == 8 else image.data[entry[4]:entry[4] + entry[5]])
            for name, entry in zip(image.names, image.sections)}


def strings(image, name):
    entry = image.sections[image.names.index(name)]
    return set(image.data[entry[4]:entry[4] + entry[5]].split(b'\0'))


def diagnose(base, runs):
    name = 'frontend-sources-2/projections.json'
    if sha(read(base + '/' + name)) != PINS[name]:
        raise ValueError('Changed projection index')
    cycle = read(base + '/cycle-2.json')
    if sha(cycle) != PINS['cycle-2.json']:
        raise ValueError('Changed cycle index')
    refs = json.loads(cycle)['objects']
    results, cache = {}, {}
    for run in runs:
        report, files, session = transport(base, run, 'source-audit')
        for key, item in report['objects'].items():
            if item['identical']:
                continue
            native = files[key.split('.')[0] + '.o']
            ref = refs[key]
            prior = ref['run'].split('/')[-1]
            if prior not in cache:
                cache[prior] = transport(base, prior, 'frontend-audit', ref['audit_sha256'])[1]
            original = cache[prior][ref['file'].split('/')[-1]]
            if sha(original) != ref['sha256'] or sha(native) != item['sha256']:
                raise ValueError('Changed object ' + key)
            mine, old = Image(native), Image(original)
            ours, prior = sections(mine), sections(old)
            changed = sorted(k for k in set(ours) | set(prior) if ours.get(k) != prior.get(k))
            entry = dict(run=run, session=session, native_sha256=sha(native),
                         reference_sha256=sha(original), sections=changed)
            if len(native) != len(original) or set(changed) - {'.text'}:
                entry['kind'] = 'strings'
                for table in [k for k in changed if k[:11] == '.rodata.str']:
                    entry[table] = dict(
                        native=sorted(v.decode() for v in strings(mine, table) - strings(old, table)),
                        reference=sorted(v.decode() for v in strings(old, table) - strings(mine, table)))
            else:
                spots = []
                for i in range(len(native)):
                    if native[i] != original[i] and not (spots and i - spots[-1] < 4):
                        spots.append(i)
                pairs = sorted({(int.from_bytes(original[i:i + 4], 'little'),
                                 int.from_bytes(native[i:i + 4], 'little')) for i in spots})
                table = offsets(read(base + '/frontend-sources-2/' + key), normalize(files[key]))
                missing = [v for v in pairs if not explained(table, *v)]
                entry.update(kind='line-values', differing_bytes=sum(a != b for a, b in zip(native, original)),
                             immediates=len(pairs), increased=all(b > a for a, b in pairs),
                             unexplained=missing)
            results[key] = entry
            print(run, key, entry['kind'], entry.get('immediates'), entry.get('unexplained'))
    return dict(accepted=False, units=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output')
    parser.add_argument('runs', nargs='+')
    args = parser.parse_args()
    report = diagnose(args.base, args.runs)
    stream = open(args.output, 'x', encoding='utf8')
    try:
        json.dump(report, stream, indent=2)
    finally:
        stream.close()
    raise SystemExit(2)
