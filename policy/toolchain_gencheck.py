"""Exact source and relocation proof for þe retained native gencheck table.

Reconstruct every enum name from verified archive definitions. Bind þe
complete native object table, all 352 pointer relocations and þe linked
strings before applying þe existing typed-pointer proof to any candidate.
No executable or inherited evidence is changed.
"""
import argparse
import os
import re
import tarfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_audit import data_candidates
from toolchain_cc1 import session
from toolchain_compiler_audit import strip_record
from toolchain_evidence import Image
from toolchain_sources import SOURCES, fetch
import toolchain_proof as proof
import toolchain_smallgen as small
import toolchain_preprocess as tp

PRIOR = '33d1b7f4d794f7b7b9fa7eb175ca7e238af5a0e35eeceeca242199b1ede34438'
RUN = 'smallgen-139-31'
DEFS = ('tree.def', 'c-family/c-common.def', 'ada/gcc-interface/ada-tree.def',
        'cp/cp-tree.def', 'd/d-tree.def', 'objc/objc-tree.def')
SYMBOL = '_ZL10tree_codes'
DECL = 'static const char *const tree_codes[] = {\n#include "all-tree.def"\n(char*) 0\n};'


def definition_names(data):
    clean = proof.blank_comments(normalize(data).decode())
    if '#' in clean:
        raise ValueError('Unsupported conditional definition input')
    matches = list(re.finditer(r'\bDEFTREECODE\s*\(\s*([^\W\d]\w*)\s*,', clean))
    if not matches or len(matches) != len(re.findall(r'\bDEFTREECODE\b', clean)):
        raise ValueError('Unsupported tree definition grammar')
    return [m[1].encode() for m in matches]


def selected_definitions(data):
    names = []
    markers = 0
    for line in data.decode().splitlines():
        line = line.strip()
        if not line:
            continue
        match = re.fullmatch(r'#include "([\w/.-]+)"', line)
        if match:
            names.append(match[1])
        elif line == 'END_OF_BASE_TREE_CODES' and not markers:
            markers += 1
        else:
            raise ValueError('Unsupported tree definition selection')
    if tuple(names) != DEFS or markers != 1:
        raise ValueError('Changed tree definition selection')
    return names


def table_proofs(data, member, names, declaration):
    linked, obj = Image(data), Image(member)
    if data[16:20] != bytes([2, 0, 62, 0]) or member[16:20] != bytes([1, 0, 62, 0]):
        raise ValueError('Expected x86-64 static executable and native object')
    actual, original = proof.unique_object(linked, SYMBOL), proof.unique_object(obj, SYMBOL)
    size = 8 * (len(names) + 1)
    section = obj.sections[original['section']]
    target = linked.sections[actual['section']]
    if (actual['size'] != size or original['size'] != size or original['value'] != 0
            or section[5] != size or section[1:3] != (1, 2) or target[1:3] != (1, 2)
            or obj.payload(original) != bytes(size) or proof.relocations(linked, actual['section'])):
        raise ValueError('Changed tree table extent, storage or initializers')
    payload = linked.payload(actual)
    if payload[-8:] != bytes(8):
        raise ValueError('Changed tree table terminator')
    relocations = proof.relocations(obj, original['section'])
    if (len(relocations) != len(names) or {v['offset'] for v in relocations} != set(range(0, size - 8, 8))
            or any(v['type'] != 1 for v in relocations)):
        raise ValueError('Changed tree table relocation slots')
    rows = []
    for entry in sorted(relocations, key=lambda v: v['offset']):
        index = entry['offset'] // 8
        symbol = entry['symbol']
        if not 0 < symbol['section'] < len(obj.sections):
            raise ValueError('Unsupported tree string target')
        strings = obj.sections[symbol['section']]
        if strings[1] != 1 or strings[2] != 2 | proof.SHF_MERGE | proof.SHF_STRINGS:
            raise ValueError('Expected immutable merged string input')
        expected = proof.cstring(obj, symbol['section'], symbol['value'] + entry['addend'])
        pointer = int.from_bytes(payload[entry['offset']:entry['offset'] + 8], 'little')
        output_section = proof.image_section(linked, pointer)
        if linked.sections[output_section][2] != 2:
            raise ValueError('Tree pointer leaves immutable data')
        if expected != names[index] or linked.cstring_at(pointer).encode() != names[index]:
            raise ValueError('Tree pointer differs from verified source enum')
        rows.append(dict(index=index, name=names[index].decode(), pointer=pointer,
                         object_offset=entry['offset'], addend=entry['addend']))
    placement = dict(input='gencheck.o', section=obj.names[original['section']],
                     address=actual['value'], size=size)
    claim = dict(kind='relocated', artifact_sha256=sha(data), symbol=SYMBOL,
                 input=dict(name='gencheck.o', data=member, sha256=sha(member)),
                 relocation_types=[1], declaration=declaration,
                 required_archive='gcc-9.5.0.tar.xz',
                 layout=dict(element_size=8, count=len(names) + 1,
                             fields=[dict(name='enum_name', offset=0, size=8, kind='pointer')]))
    records = []
    for candidate in data_candidates(data):
        if candidate['objects'] != [SYMBOL]:
            raise ValueError('Unexpected executable data candidate owner')
        result = proof.prove(data, candidate, claim, [placement])
        if result['status'] != 'proven':
            raise ValueError('Typed tree pointer proof failed: ' + result.get('failure', 'unknown'))
        result.update(placement_evidence='complete source-enum table, every native relocation and linked string',
                      table_sha256=sha(payload), enum_names_sha256=sha(b'\0'.join(names)),
                      entries=len(names), terminal_null=True)
        records.append(strip_record(result))
    return records, dict(object_sha256=sha(member), linked_table_sha256=sha(payload),
                         entries=len(names), size=size, slots=rows, terminal_null=True)


def archive_inputs(base, run, source):
    item = [v for v in SOURCES if v[0] == small.ARCHIVE][0]
    archive = fetch('/work/toolchain', item, offline=True)
    wanted = {'gcc/gencheck.c'} | {'gcc/' + n for n in DEFS}
    members = {}
    bundle = tarfile.open('/work/toolchain/' + small.ARCHIVE)
    try:
        for info in bundle:
            if info.name[:len(small.TOP)] != small.TOP or not info.isfile():
                continue
            name = info.name[len(small.TOP):]
            if name in wanted:
                if name in members:
                    raise ValueError('Duplicate tree source member')
                members[name] = bundle.extractfile(info).read()
    finally:
        bundle.close()
    if set(members) != wanted:
        raise ValueError('Missing tree source member')
    projections = {v['file']: v for v in source['projections']}
    names, records = [], []
    selected_definitions(read_bytes(run + '/inputs/build/gcc/all-tree.def'))
    for name in ['gcc/gencheck.c'] + ['gcc/' + n for n in DEFS]:
        raw = members[name]
        key = 'tree/' + name
        if (normalize(raw) != read_bytes(run + '/inputs/' + key)
                or sha(normalize(raw)) != projections[key]['sha256']):
            raise ValueError('Native source differs from verified member')
        entries = definition_names(raw) if name != 'gcc/gencheck.c' else []
        names += entries
        records.append(dict(member=small.TOP + name, raw_sha256=sha(raw), canonical_sha256=sha(normalize(raw)), entries=len(entries)))
    raw = members['gcc/gencheck.c']
    declaration = dict(archive=small.ARCHIVE, archive_sha256=archive['sha256'], archive_verified=True,
                       member=small.TOP + 'gcc/gencheck.c', member_sha256=sha(raw), source_bytes=raw,
                       text=DECL, declarator='tree_codes')
    if raw.count(DECL.encode()) != 1 or len(names) != 352:
        raise ValueError('Changed tree source declaration or enum count')
    return names, declaration, records, archive


def audit(base, dest, dry=False):
    if digest(base + '/continuation-21.json') != PRIOR:
        raise ValueError('Changed prior evidence index')
    run = base + '/' + RUN
    source, files = session(base, run)
    expected, inputs = small.plan(base, source['smallgen']['number'])
    if source != expected:
        raise ValueError('Changed retained generator recipe')
    tp.check_image(run, source, inputs)
    names, declaration, members, archive = archive_inputs(base, run, source)
    proofs, table = table_proofs(files['gencheck'], files['gencheck.o'], names, declaration)
    record = elf_record('gencheck', files['gencheck'], 2, ['main'], proofs)
    report = dict(accepted=False, gencheck_passed=record['passed'], scope='Exact retained native gencheck executable only',
                  archive=archive, source_members=members, table=table, artifact=record,
                  session_sha256=digest(run + '/guest/acceptance.json'), inputs_sha256=digest(run + '/inputs/projections.json'),
                  prior_audit_sha256=digest(run + '/guest/smallgen-audit.json'), prior_index_sha256=PRIOR)
    if not dry:
        if os.access(dest, os.F_OK):
            raise ValueError('Retained proof report')
        save(dest, report)
    print('GENCHECK_PASSED=' + str(record['passed']) + ' ENUMS=' + str(len(names)) + ' PROOFS=' + str(len(proofs)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('dest', nargs='?')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    audit(args.base, args.dest, args.dry_run)
    raise SystemExit(2)
