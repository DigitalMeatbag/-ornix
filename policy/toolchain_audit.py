"""Locate unclassified data in external seeds; never rewrite binary payloads."""
import hashlib
import json
import os
import struct
import subprocess
import re
from elf import canonical_elf
from glyph import normalize
from toolchain_evidence import Image, sha


# Exact retained generations only. A rebuild needs a new semantic proof.
KNOWN = {
    'as': ('d3171bbe77ca6806addfef49ea8c4cc5c33d6b80924c66e50ab4097b10e66fa7',
           1704112, 'i386_optab', 3835),
    'ar': ('183e619acebe4fb56936560570fc1577f0b869db5d77c4e4bfc39e2891ea7993',
           1179104, 'bfd_reloc_code_real_names', 1304),
    'objdump': ('19761d39731194419e53a581a75070f8eb3231bf302985971229ba7ec3c9f754',
                2665720, 'bfd_reloc_code_real_names', 243)}


def resolve_candidate(data, name, candidate, proof):
    """Accept only exact source-backed numeric fields; never normalize bytes."""
    expected = KNOWN.get(name)
    if expected is None or sha(data) != expected[0]:
        raise ValueError('Unverified artifact generation')
    if (candidate['file_offset'] != expected[1] or candidate['objects'] != [expected[2]]
            or proof['artifact_sha256'] != expected[0] or proof['index'] != expected[3]):
        raise ValueError('Candidate evidence mismatch')
    image = Image(data)
    obj = image.symbol(expected[2])
    if obj != proof['object'] or sha(image.payload(obj)) != proof['object_sha256']:
        raise ValueError('Object extent or payload mismatch')
    pos = candidate['file_offset']
    relative = pos - image.offset(obj)
    if relative != proof['relative_offset'] or data[pos:pos + 2].hex() != candidate['bytes']:
        raise ValueError('Candidate location mismatch')
    if name == 'as':
        if (proof['layout'] != [48, 8, 20, 24, 28, 217776] or relative != 3835 * 48
                or proof['field'] != 'mnem_off' or proof['field_size'] != 4
                or proof['source_table_sha256'] != proof['object_sha256']
                or proof['object_sha256'] != '21f02476320db7218c1b3a5dfacc1573ca3692954a65f76646f8752def5a6ce0'
                or struct.unpack_from('<I', data, pos)[0] != 18516
                or proof['macro'] != 'MN_vpcmpnlew' or proof['value'] != 18516):
            raise ValueError('Instruction numeric field proof mismatch')
        mnemonics = image.symbol('i386_mnemonics')
        if image.cstring_at(mnemonics['value'] + 18516) != 'vpcmpnlew':
            raise ValueError('Actual mnemonic mismatch')
        return 'verified numeric mnemonic offset'
    payload = {'ar': 'BFD_RELOC_AVR_MS8_LDI', 'objdump': 'BFD_RELOC_MIPS_GOT_PAGE'}[name]
    pointer = struct.unpack_from('<Q', data, pos)[0]
    if (relative != proof['index'] * 8 or obj['size'] != 2533 * 8
            or pointer != proof['pointer'] or image.cstring_at(pointer) != payload
            or proof['payload'] != payload or proof['relocation']['payload'] != payload
            or proof['relocation']['type'] != 1
            or proof['input_object_sha256'] != 'b0321115f792e171b6e735d1b64e036bf57e6eb21ac3a17b70f073f62667a781'):
        raise ValueError('Pointer slot or referenced text proof mismatch')
    linked = []
    for section in image.sections:
        if section[1] != 4:
            continue
        for at in range(section[4], section[4] + section[5], 24):
            place, info, addend = struct.unpack_from('<QQq', data, at)
            if place == obj['value'] + relative:
                linked.append(dict(type=info, offset=place, addend=addend))
    if linked != [dict(type=8, offset=obj['value'] + relative, addend=pointer)] or linked[0] != proof['linked_relocation']:
        raise ValueError('Linked relocation mismatch')
    return 'verified relocated pointer to canonical text'


def data_candidates(data):
    if data[:6] != b'\177ELF' + bytes([2, 1]):
        raise ValueError('Expected ELF64 little endian')
    table = struct.unpack_from('<Q', data, 40)[0]
    span, count, index = struct.unpack_from('<HHH', data, 58)
    if span != 64 or not count or index >= count or table + count * span > len(data):
        raise ValueError('Unsupported ELF section layout')
    sections = [struct.unpack_from('<IIQQQQIIQQ', data, table + i * span) for i in range(count)]
    names = sections[index]

    def string(section, offset):
        start, size = section[4:6]
        if start + size > len(data) or offset >= size:
            raise ValueError('ELF string outside section')
        end = data.index(b'\0', start + offset, start + size)
        return data[start + offset:end].decode('utf8')

    objects = []
    for section in sections:
        if section[1] != 2:
            continue
        start, size, link, _, _, unit = section[4:]
        if unit != 24 or link >= count or start + size > len(data) or size % unit:
            raise ValueError('Unsupported ELF symbol layout')
        for offset in range(start, start + size, unit):
            name, info, _, owner, value, amount = struct.unpack_from('<IBBHQQ', data, offset)
            if info & 15 == 1 and name and amount:
                objects.append((owner, value, value + amount, string(sections[link], name)))
    candidates = []
    for i, section in enumerate(sections):
        name = string(names, section[0])
        if section[1] != 1 or section[2] & 4 or not any(
                name == v or name[:len(v) + 1] == v + '.' for v in ['.rodata', '.data']):
            continue
        address, start, size = section[3:6]
        if start + size > len(data):
            raise ValueError('ELF data outside file')
        for match in re.finditer(rb'(?=([tT][hH]))', data[start:start + size]):
            offset = start + match.start()
            pair = data[offset:offset + 2]
            if pair == normalize(pair):
                continue
            value = address + offset - start
            owners = [v[3] for v in objects if v[0] == i and v[1] <= value and value + 2 <= v[2]]
            candidates.append({'section': name, 'file_offset': offset,
                               'virtual_address': value, 'bytes': pair.hex(),
                               'objects': owners, 'classification': 'pending source evidence',
                               'context_hex': data[max(start, offset - 8):min(start + size, offset + 10)].hex()})
    return candidates


def main():
    folder = '/out/toolchain/binutils'
    records = []
    evidence_file = '/out/toolchain/evidence/candidates.json'
    evidence_data = open(evidence_file, 'rb').read()
    evidence = json.loads(evidence_data)
    proofs = {v['tool']: v for v in evidence['records']}
    for name in ['as', 'ld', 'ar', 'ranlib', 'nm', 'objcopy', 'objdump', 'readelf']:
        file = folder + '/' + name
        data = open(file, 'rb').read()
        if canonical_elf(data) != data:
            raise ValueError('Actual ELF string metadata is noncanonical: ' + name)
        if b'INTERP' in subprocess.check_output(['readelf', '-l', file]):
            raise ValueError('Unexpected dynamic loader: ' + name)
        candidates = data_candidates(data)
        for candidate in candidates:
            try:
                candidate['classification'] = resolve_candidate(data, name, candidate, proofs[name])
                candidate['evidence_sha256'] = sha(evidence_data)
            except (ValueError, KeyError, IndexError, struct.error) as error:
                candidate['failure'] = str(error)
        records.append({'name': name, 'sha256': hashlib.sha256(data).hexdigest(),
                        'actual_symbols_and_string_tables': 'canonical',
                        'data_candidates': candidates, 'accepted_guest_tool': False})
    report = {'kind': 'read-only external seed audit', 'complete': False,
              'successor_produced': False, 'outputs': records}
    open('/out/toolchain/binutils-audit.json', 'w').write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    count = sum(v['classification'] == 'pending source evidence'
                for record in records for v in record['data_candidates'])
    print('BINUTILS_UNCLASSIFIED_CANDIDATES=' + str(count) + '; NO_BYTES_REWRITTEN; NOT_ACCEPTED', flush=True)
    return 2 if count else 0


if __name__ == '__main__':
    raise SystemExit(main())
