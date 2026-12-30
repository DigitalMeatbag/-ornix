"""Reconstruct extraction splices from owned hooks and pristine sources."""
import json
import sys
from toolchain_as import digest, sha
from toolchain_consume import manifest, pinned
from toolchain_extract import archive_members, splices
from toolchain_gcc_inputs import edits, replace
from toolchain_generator import cpp_identifier_gates
from toolchain_preprocess import PINS


def transform(name, raw, header):
    if name == 'libcpp/lex.c':
        # Extraction predates þe separate display projection.
        return cpp_identifier_gates(raw)
    (anchor, operation), = [(a, op) for file, a, op, _ in edits() if file == name]
    source = raw.decode('utf8', 'surrogateescape')
    if 'gcc-text.h"' in source:
        raise ValueError('Duplicate input gate')
    result = replace(operation(source), anchor, anchor + '\n#include "' + header + '"')
    if result.count('GTY') != source.count('GTY'):
        raise ValueError('Changed generator annotations')
    return result.encode('utf8', 'surrogateescape')


def derive(root, archive, names):
    pristine = archive_members(archive, names)
    header = root + '/recipe/guest/gcc-text.h'
    return {name: (raw, transform(name.split('/', 1)[1], raw, header)) for name, raw in pristine.items()}


def replay(base):
    run = 'extract-136-24/'
    source = manifest(base, run+'inputs/projections.json',
                      '5683719bc6e626b4682ab5b01a3554b300af9594f6c6183142e342734988c1c2')['extract']
    audit = manifest(base, run+'guest/extract-audit.json',
                     '71fbd0ec64a92394c5ed137bf9b0b6ea463b219559906ace54b78a8f97acc380')
    key = 'frontend-sources-2/projections.json'
    root = manifest(base, key, PINS[key])['root']
    spec = source['archives']['gcc']
    archive = base + '/' + run + 'inputs/' + spec['archive']
    if not audit['extract_passed'] or digest(archive) != spec['sha256']:
        raise ValueError('Changed extraction')
    rows = [v for v in source['members'] if 'edited_sha256' in v]
    originals = derive(root, archive, {v['member'] for v in rows})
    records, table = {}, []
    for row in rows:
        name = row['member']
        raw, data = originals[name]
        if sha(raw) != row['member_sha256'] or sha(data) != row['edited_sha256']:
            raise ValueError('Changed transformation ' + name)
        pieces = splices(raw, data)
        if len(pieces) != row['splices']:
            raise ValueError('Changed splice count')
        table.extend('%d %s %s' % (row['index'], a.hex(), b.hex()) for a, b in pieces)
        records[name] = dict(original=sha(raw), edited=sha(data), splices=len(pieces))
    expected = pinned(base+'/'+run+'inputs/splices.txt',
                      'cd0515b83e3afd3b201a2c79bc3393668fcdb0ed7a70c6b34ec30c876dd0a7ef')
    if len(records) != 10 or ('\n'.join(table)+'\n').encode() != expected:
        raise ValueError('Changed guest splice table')
    return dict(accepted=False, native=False, files=records, splices=len(table), table=sha(expected))


if __name__ == '__main__':
    print(json.dumps(replay(sys.argv[1]), sort_keys=True))
    raise SystemExit(2)
