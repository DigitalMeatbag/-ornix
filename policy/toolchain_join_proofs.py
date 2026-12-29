"""Exact object and source evidence for private generator pointers."""
import re
import tarfile

from toolchain_as import elf_record, sha
from toolchain_audit import data_candidates
from toolchain_compiler_audit import strip_record
from toolchain_evidence import Image
import toolchain_proof as proof
from toolchain_smallgen import ARCHIVE, TOP
from toolchain_sources import fetch, SOURCES

TABLES = {
    'genoutput': ('8768501f4481a04342ae13df500d668b4e013be09f631e588592a246fe12681a',
                  'e006599a6ac71d0c95c2320f0fe0b61791e06566ac4dd098c85317872d06cd1d',
                  'rtl.o', 'reg_note_name', 'gcc/rtl.c', 'const char * const reg_note_name[REG_NOTE_MAX] =',
                  8, 41, ('name',), 41, 21, 0, 'REG_CFA_REGISTER'),
    'genflags': ('e052c5d02988d33aad7564ed2a9c3791ae228917f2500aa7abb3704a5dcc015e',
                 'df4b7dfa654970ce251d3b4774cdb5a7490283d6e550ca404dceb1f5a338d525',
                 'gensupport.o', 'optabs', 'gcc/gensupport.c', 'optab_def optabs[] = {',
                 56, 345, ('name', 'pattern', 'base', 'suffix', 'libcall'), 1663, 213, 8, 'atanh$a2'),
    'genopinit': ('f5a529aeca8c8a151380bdaf3282d3be4ac889f9f8443e84adfd89f558a7ee9d',
                  '34252fcc6e92467d2ea0e4d10816e96b22b59cc0d96b1aa47ffb03a873d41944',
                  'libiberty.a(f680.o)', 'cplus_demangle_operators', 'libiberty/cp-demangle.c',
                  'const struct demangle_operator_info cplus_demangle_operators[] =',
                  24, 68, ('code', 'name'), 134, 42, 0, 'ng')}


def sources(selection=None):
    item, = [v for v in SOURCES if v[0] == ARCHIVE]
    archive = fetch('/work/toolchain', item, offline=True)
    wanted = {'gcc/gensupport.c', 'gcc/gensupport.h', 'gcc/optabs.def',
              'libiberty/cp-demangle.c', 'libiberty/cp-demangle.h'}
    if selection is not None:
        wanted = selection
    files = {}
    bundle = tarfile.open('/work/toolchain/' + ARCHIVE, 'r|xz')
    try:
        for info in bundle:
            name = info.name[len(TOP):]
            if info.name[:len(TOP)] != TOP or name not in wanted:
                continue
            if not info.isfile() or name in files:
                raise ValueError('Unexpected generator table source')
            files[name] = bundle.extractfile(info).read()
    finally:
        bundle.close()
    if set(files) != wanted:
        raise ValueError('Incomplete generator sources')
    if selection is not None:
        return files, archive['sha256']
    if (b'const char *pattern;' not in files['gcc/gensupport.h'] or
            b'OPTAB_D (atanh_optab, "atanh$a2")' not in files['gcc/optabs.def'] or
            b'const char *code;' not in files['libiberty/cp-demangle.h'] or
            b'{ "ng", NL ("-"),' not in files['libiberty/cp-demangle.c']):
        raise ValueError('Missing pointer source')
    return files, archive['sha256']


def table(name, data, member, files, archive):
    candidate, = data_candidates(data)
    return pointer(TABLES[name], data, member, files, archive, candidate)


def pointer(spec, data, member, files, archive, candidate, start=0, declarator=None,
            archive_name=ARCHIVE, prefix=TOP):
    (pin, obj_pin, unit, symbol, src, decl, stride, count, fields, total, index, field, text) = spec
    if sha(data) != pin or sha(member) != obj_pin:
        raise ValueError('Unproved generator generation')
    linked, obj = Image(data), Image(member)
    actual = proof.unique_object(linked, symbol)
    original = proof.unique_object(obj, symbol)
    section = original['section']
    size = stride * count
    if (actual['size'] != size or original['size'] != size or
            proof.relocations(linked, actual['section'])):
        raise ValueError('Unexpected pointer table extent')
    payload = linked.payload(actual)
    rebuilt = bytearray(obj.payload(original))
    seen = set()
    for row in proof.relocations(obj, section):
        offset = row['offset'] - original['value']
        if not 0 <= offset < size:
            continue
        target = row['symbol']
        pos = target['section']
        if (row['type'] != 1 or offset in seen or offset % stride not in range(start, start + len(fields) * 8, 8)
                or rebuilt[offset:offset+8] != bytes(8) or obj.sections[pos][1:3] != (1, 50)):
            raise ValueError('Unexpected pointer relocation')
        expected = proof.cstring(obj, pos, target['value'] + row['addend'])
        address = int.from_bytes(payload[offset:offset+8], 'little')
        if (linked.sections[proof.image_section(linked, address)][2] != 2 or
                linked.cstring_at(address).encode() != expected):
            raise ValueError('Unexpected pointer target')
        seen.add(offset)
        rebuilt[offset:offset+8] = payload[offset:offset+8]
    if symbol == 'reg_note_name':
        defs = files['gcc/reg-notes.def']
        entries = re.findall(rb'(?m)^REG_(?:CFA_)?NOTE \(([A-Z_0-9]+)\)$', defs)
        if (len(entries) != count or b'#define REG_NOTE(NAME) DEF_REG_NOTE (REG_##NAME)' not in defs or
                b'# define REG_CFA_NOTE(NAME) REG_NOTE (NAME)' not in defs or
                b'#define DEF_REG_NOTE(NAME) #NAME,\n#include "reg-notes.def"' not in files[src]):
            raise ValueError('Changed register note source')
        for i, suffix in enumerate(entries):
            address = int.from_bytes(payload[i*8:i*8+8], 'little')
            if linked.cstring_at(address).encode() != b'REG_' + suffix:
                raise ValueError('Changed register note name')
    slot = stride * index + field
    pointer = int.from_bytes(payload[slot:slot+8], 'little')
    if (len(seen) != total or payload != rebuilt or slot not in seen or
            candidate['virtual_address'] != actual['value'] + slot or linked.cstring_at(pointer) != text):
        raise ValueError('Unexpected reconstructed table')
    placement = dict(input=unit, section=obj.names[section], size=obj.sections[section][5],
                     address=actual['value'] - original['value'])
    declaration = dict(archive=archive_name, archive_sha256=archive, archive_verified=True,
                       member=prefix + src, member_sha256=sha(files[src]), source_bytes=files[src],
                       text=decl, declarator=declarator or symbol)
    layout = dict(element_size=stride, count=count,
                  fields=[dict(name=k, offset=start + i*8, size=8, kind='pointer') for i, k in enumerate(fields)])
    claim = dict(kind='relocated', artifact_sha256=pin, symbol=symbol, input=dict(name=unit, data=member,
                 sha256=obj_pin), relocation_types=[1], layout=layout, declaration=declaration,
                 required_archive=archive_name)
    record = proof.prove(data, candidate, claim, [placement])
    if record['status'] != 'proven':
        raise ValueError('Generator pointer proof failed ' + record.get('failure', ''))
    record.update(table_sha256=sha(payload), slots=total, sources={k: sha(v) for k, v in files.items()})
    return strip_record(record)


def verified(outputs, inputs):
    files, archive = sources()
    objects = {'genflags': inputs['gensupport.o'],
               'genopinit': proof.archive_member(inputs['libiberty.a'], 'f680.o')}
    records = []
    for n in ('genflags', 'gencodes', 'genopinit'):
        proofs = [table(n, outputs[n], objects[n], files, archive)] if n in objects else []
        records.append(elf_record(n, outputs[n], 2, ['main'], proofs))
    if not all(v['passed'] for v in records):
        raise ValueError('Unresolved generator ELF')
    return records
