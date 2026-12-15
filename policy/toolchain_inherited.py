"""V-B.8 diagnostic inventory of inherited preprocessing inputs.

Classifies þe headers and unit sources staged for covered units by
provenance. Pinned archive members are matched by SHA-256 against þe
verified archives. Seed SDK and system headers are compared wiþ þe
canonical files in þe audited native-pair-2 guest image. Þe result
plans regeneration order. It changes no inherited list and accepts noþing.
"""
import argparse
import hashlib
import re
import subprocess
import sys
import tarfile
import tempfile

from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_sources import SOURCES
import toolchain_preprocess as tp

ARCHIVES = '/work/toolchain'
MUSL = ('musl-1.2.5.tar.gz', '/work/toolchain/vb2-audits-musl-XXMPpCgK/musl-1.2.5.tar.gz')
SDK_GUEST = '/usr/include/c++/9.5.0/'


def members(file):
    """Map SHA-256 to archive member names for regular members."""
    found = {}
    bundle = tarfile.open(file)
    try:
        for info in bundle:
            if info.isfile():
                data = bundle.extractfile(info).read()
                found.setdefault(hashlib.sha256(data).hexdigest(), []).append(info.name)
    finally:
        bundle.close()
    return found


def guest_files(archive):
    scratch = tempfile.TemporaryDirectory()
    try:
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', archive], cwd=scratch.name, check=True)
        result = {}
        for folder in ('/usr/include', '/usr/lib/gcc'):
            listing = subprocess.run(['find', '.' + folder, '-type', 'f'], cwd=scratch.name, check=True,
                                     capture_output=True).stdout.decode().split('\n')
            for name in filter(None, listing):
                result[name[1:]] = read_bytes(scratch.name + '/' + name)
        return result
    finally:
        scratch.cleanup()


def route(kind, matched, guest, name):
    """Plan þe first native replacement for one inherited file."""
    if kind in ('source', 'pinned-source') and matched:
        return 'verified archive member'
    if kind == 'edited-source':
        return 'recorded project edit of verified member' if matched else 'unverified edit'
    if kind == 'seed-sdk':
        return 'libstdc++ source member' if matched else 'libstdc++ configure output'
    if kind == 'host-system':
        if matched:
            return 'musl source member'
        return 'musl generated header' if guest is not None else 'Alpine GCC 15.2.0 header'
    if kind == 'seed-recipe':
        return 'project recipe'
    if kind in ('generated', 'generated-view', 'build'):
        return 'configure or generator output'
    return 'unclassified'


# Producer families by generated file name, from gcc/Makefile.in and þe
# prerequisite build rules. Each family is a planned native replacement.
PRODUCERS = [
    (r'(fac_table|fib_table|mp_bases)\.h|mp_bases\.c|perfsqr\.h', 'GMP gen-* table programs'),
    (r'insn-modes(-inline)?\.h|insn-modes\.c', 'genmodes'),
    (r'tree-check\.h', 'gencheck'),
    (r'genrtl\.h', 'gengenrtl'),
    (r'(c-|common-)?target-hooks-def\.h', 'genhooks'),
    (r'case-cfn-macros\.h', 'gencfn-macros'),
    (r'gt-[\w-]+\.h|gtype-[\w-]+\.[ch]', 'gengtype'),
    (r'(generic|gimple)-match\.c', 'genmatch'),
    (r'insn-[\w-]+\.[ch]|tm-preds\.h|tm-constrs\.h', 'machine description generators'),
    (r'options(-save)?\.[ch]|params\.list|pass-instances\.def|i386-builtin-types\.inc|all-tree\.def',
     'awk or shell generation'),
    (r'gcov-iov\.h', 'gcov-iov program'),
    (r'(auto-host|config|bconfig|tm|tm_p|gstdint|backtrace-supported|localedir|bversion|'
     r'gmp|gmp-mparam|mparam|c\+\+config)\.h', 'configure or configuration script'),
]


def producer(file):
    name = file.rsplit('/', 1)[1]
    for pattern, family in PRODUCERS:
        if re.fullmatch(pattern, name):
            return family
    return None


def inventory(base):
    pins = {f: digest(base + '/' + f) for f in tp.PINS}
    if pins != tp.PINS:
        raise ValueError('Changed pinned evidence')
    views = load(base + '/frontend-sources-2/projections.json')
    compare = load(base + '/preprocess-compare-6.json')
    covered = set(compare['products'])
    archives = {}
    for name, *_ in SOURCES:
        if name[:8] != 'binutils':
            archives[name] = members(ARCHIVES + '/' + name)
    archives[MUSL[0]] = members(MUSL[1])
    guest = guest_files(base + '/native-pair-2/package/seed-initramfs.gz')
    used, sources = {}, {}
    resolution = load(base + '/frontend-inputs-1/resolution.json')
    pinned = {u['recipe']['source']: u['provenance'].get('pinned_sha256') for u in resolution['units']}
    for item in views['projections']:
        if item['file'] not in covered:
            continue
        sources[item['source']] = dict(unit=item['file'], kind=item['provenance'], sha256=item['source_sha256'],
                                       pinned_member=pinned.get(item['source']))
        for file in item['dependencies']:
            used.setdefault(file, set()).add(item['file'])
    records = {}
    for file, units in sorted(used.items()):
        info = views['headers'][file]
        raw = read_bytes(file)
        found = sorted(f'{a}:{m}' for a, index in archives.items() for m in index.get(sha(raw), []))
        if info['kind'] == 'seed-sdk':
            logical = SDK_GUEST + file.split('/stage/usr/include/c++/9.5.0/', 1)[1]
        elif info['kind'] == 'host-system':
            logical = file
        else:
            logical = None
        image = guest.get(normalize(logical.encode()).decode()) if logical else None
        records[file] = dict(kind=info['kind'], units=len(units), pinned=sha(raw) == info['sha256'],
                             archive_members=found[:4], guest_name=logical,
                             guest_identical=image is not None and image == normalize(raw),
                             guest_present=image is not None,
                             route=route(info['kind'], found, image, file))
        if records[file]['route'] in ('configure or generator output', 'libstdc++ configure output'):
            records[file]['producer'] = producer(file)
        if file[-9:] == '/unwind.h':
            native = [k for k in guest if k[-9:] == '/unwind.h']
            records[file]['guest_candidates'] = {k: sha(guest[k]) for k in native}
    unit_records = {}
    for file, item in sorted(sources.items()):
        raw = read_bytes(file)
        value = item['pinned_member'] if item['kind'] == 'edited-source' else sha(raw)
        found = sorted(f'{a}:{m}' for a, index in archives.items() for m in index.get(value, []))
        unit_records[file] = dict(item, pinned=sha(raw) == item['sha256'], archive_members=found[:4],
                                  route=route(item['kind'], found, None, file))
    for file, row in unit_records.items():
        if row['route'] == 'configure or generator output':
            row['producer'] = producer(file)
    families = {}
    for file, row in list(records.items()) + list(unit_records.items()):
        if 'producer' in row:
            families.setdefault(row['producer'] or 'unclassified', []).append(file)
    summary = dict(producers={k: len(v) for k, v in sorted(families.items())})
    for group, rows in (('headers', records), ('sources', unit_records)):
        counts = {}
        for row in rows.values():
            key = row['kind'] + ' / ' + row['route'] + (' / guest identical' if row.get('guest_identical') else '')
            counts[key] = counts.get(key, 0) + 1
        summary[group] = dict(sorted(counts.items()))
    return dict(accepted=False, scope='V-B.8 inherited preprocessing inputs for covered units',
                covered_units=len(covered), pins=pins,
                archives={k: len(v) for k, v in archives.items()},
                guest_headers=len(guest), summary=summary, headers=records, sources=unit_records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output')
    args = parser.parse_args()
    result = inventory(args.base)
    save(args.output, result)
    print(result['summary'])
    sys.exit(2)
