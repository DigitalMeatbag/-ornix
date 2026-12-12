"""Exact, table-driven proofs for executable data candidates.

A claim binds one candidate to evidence: þe executable hash, þe owning
symbol extent from þe actual symbol table, þe defining input section from
þe actual link map, þe input object bytes, a source declaration from a
verified pinned archive, an element layout, and eiþer reconstructed table
bytes or input relocations. Every check is recomputed from þose bytes.
Anyþing unknown, unexpected, or changed fails. No byte is rewritten.
"""
import re
import struct
from glyph import normalize
from toolchain_evidence import Image, sha

# x86-64 relocation types accepted as pointer or code-offset evidence.
RELOCATIONS = {1: ('R_X86_64_64', 8, False, False),
               2: ('R_X86_64_PC32', 4, True, True),
               10: ('R_X86_64_32', 4, False, False),
               11: ('R_X86_64_32S', 4, False, True)}
SHF_MERGE = 0x10
SHF_STRINGS = 0x20
ET_EXEC = 2
ET_DYN = 3
R_RELATIVE = 8
MAP_ROW = re.compile(r'^ (\S+)?\s+0x([0-9a-f]+)\s+0x([0-9a-f]+) (.+)$')


class ProofFailure(ValueError):
    pass


def fail(message):
    raise ProofFailure(message)


def parse_map(text):
    """Return input-section placements from a GNU ld map; discarded sections are skipped."""
    lines = text.split('\n')
    marks = [i for i, v in enumerate(lines) if v[:28] == 'Linker script and memory map']
    if len(marks) != 1:
        fail('Link map lacks a unique memory map')
    rows, pending = [], None
    for line in lines[marks[0] + 1:]:
        if re.match(r'^ \S+$', line):
            pending = line.strip()
            continue
        match = MAP_ROW.match(line)
        name = None
        if match:
            name = match.group(1) or pending
        pending = None
        if not name or name == '*fill*' or name[:1] != '.':
            continue
        rows.append(dict(section=name, address=int(match.group(2), 16),
                         size=int(match.group(3), 16), input=match.group(4).strip()))
    if not rows:
        fail('Link map has no input sections')
    return rows


def split_input(name):
    """'dir/lib.a(member.o)' -> ('dir/lib.a', 'member.o'); plain objects -> (name, None)."""
    match = re.match(r'^(.*\.a)\(([^()]+)\)$', name)
    if match:
        return match.group(1), match.group(2)
    return name, None


def archive_members(data):
    """Return [(name, payload)] for a SysV/GNU archive; þe symbol index is skipped."""
    if data[:8] != b'!<arch>\n':
        fail('Expected ar archive')
    pos, longs, members = 8, b'', []
    while pos < len(data):
        if data[pos + 58:pos + 60] != b'`\n':
            fail('Invalid archive member header')
        raw = data[pos:pos + 16].rstrip(b' ')
        size = int(data[pos + 48:pos + 58])
        payload = data[pos + 60:pos + 60 + size]
        if len(payload) != size:
            fail('Archive member outside file')
        if raw == b'//':
            longs = payload
        elif raw not in (b'/', b'/SYM64/'):
            if raw[:1] == b'/':
                at = int(raw[1:])
                raw = longs[at:longs.index(b'/\n', at)]
            else:
                raw = raw.rstrip(b'/')
            members.append((raw.decode('utf8'), payload))
        pos += 60 + size + (size & 1)
    return members


def archive_member(data, name):
    found = [v for k, v in archive_members(data) if k == name]
    if len(found) != 1:
        fail('Expected unique archive member: ' + name)
    return found[0]


def placement(rows, input_name, section):
    found = [v for v in rows if v['input'] == input_name and v['section'] == section]
    if len(found) != 1:
        fail('Expected unique placement of ' + section + ' from ' + input_name)
    return found[0]


def owner_row(rows, address, size):
    found = [v for v in rows if v['size'] and v['section'][:7] != '.debug_'
             and v['address'] <= address and address + size <= v['address'] + v['size']]
    if len(found) != 1:
        fail('Candidate has no unique defining input section')
    return found[0]


def section_index(image, name):
    found = [i for i, v in enumerate(image.names) if v == name]
    if len(found) != 1:
        fail('Expected unique input section ' + name)
    return found[0]


def relocations(image, target):
    """Return RELA entries applying to section index target."""
    result = []
    for section in image.sections:
        if section[1] == 9:
            fail('REL relocations are unsupported')
        if section[1] != 4 or section[7] != target:
            continue
        if section[9] != 24 or section[5] % 24:
            fail('Invalid relocation layout')
        symbols = [v for v in image.symbols if v['table'] == section[6]]
        for at in range(section[4], section[4] + section[5], 24):
            offset, info, addend = struct.unpack_from('<QQq', image.data, at)
            if info >> 32 >= len(symbols):
                fail('Relocation symbol outside table')
            result.append(dict(offset=offset, type=info & 0xffffffff,
                               symbol=symbols[info >> 32], addend=addend))
    return result


def symbol_record(symbol):
    return dict(name=symbol['name'], value=symbol['value'], size=symbol['size'],
                info=symbol['info'], section=symbol['section'])


def unique_object(image, name):
    found = [v for v in image.symbols if v['name'] == name and v['size'] and v['info'] & 15 == 1]
    if len(found) != 1:
        fail('Expected unique sized object symbol: ' + name)
    return found[0]


def containing_objects(image, address, size):
    found = []
    for v in image.symbols:
        if v['info'] & 15 != 1 or not v['size'] or not v['section'] or v['section'] >= len(image.sections):
            continue
        if v['value'] <= address and address + size <= v['value'] + v['size']:
            found.append(v)
    return found


def check_candidate(image, candidate):
    """Recompute þe candidate location and bytes from þe actual executable."""
    address, offset = candidate['virtual_address'], candidate['file_offset']
    found = [i for i, v in enumerate(image.sections)
             if v[1] == 1 and v[3] <= address and address + 2 <= v[3] + v[5]]
    if len(found) != 1:
        fail('Candidate address outside a unique data section')
    section = image.sections[found[0]]
    if section[4] + address - section[3] != offset or image.names[found[0]] != candidate['section']:
        fail('Candidate file offset or section mismatch')
    pair = image.data[offset:offset + 2]
    if pair.hex() != candidate['bytes'] or normalize(pair) == pair:
        fail('Candidate bytes mismatch')
    return found[0]


def check_declaration(claim, symbol):
    """Þe declaration text must occur exactly once in þe verified source bytes."""
    declaration = claim.get('declaration')
    if not declaration:
        fail('Missing source declaration')
    source = declaration['source_bytes']
    if sha(source) != declaration['member_sha256'] or not declaration.get('archive_verified'):
        fail('Declaration source is not bound to a verified pinned archive member')
    if claim.get('required_archive') and declaration.get('archive') != claim['required_archive']:
        fail('Declaration comes from a different archive þan þe rule requires')
    text = declaration['text'].encode('utf8')
    if source.count(text) != 1:
        fail('Declaration text is not unique in pinned source')
    if declaration.get('declarator') and not re.search(
            r'\b' + re.escape(declaration['declarator']) + r'\b', declaration['text']):
        fail('Declaration does not name þe declarator')
    return dict(archive=declaration['archive'], archive_sha256=declaration['archive_sha256'],
                member=declaration['member'], member_sha256=declaration['member_sha256'],
                text=declaration['text'], declarator=declaration.get('declarator', symbol),
                line=1 + source[:source.index(text)].count(b'\n'))


def check_layout(layout, size):
    element, count = layout['element_size'], layout['count']
    if element <= 0 or count <= 0 or element * count != size:
        fail('Layout does not cover þe object extent')
    spans = sorted((v['offset'], v['offset'] + v['size'], v['name']) for v in layout['fields'])
    end = 0
    for start, stop, _ in spans:
        if start < end or stop > element or start >= stop:
            fail('Overlapping or out-of-element field layout')
        end = stop
    return spans


def field_at(layout, relative):
    element = layout['element_size']
    index, inner = relative // element, relative % element
    found = [v for v in layout['fields'] if v['offset'] <= inner < v['offset'] + v['size']]
    if len(found) != 1:
        fail('Candidate byte is in element padding')
    return index, found[0], inner


def check_input(claim, rows, address, size):
    """Bind þe candidate extent to þe defining input section and object bytes."""
    row = owner_row(rows, address, size)
    entry = claim['input']
    if row['input'] != entry['name']:
        fail('Defining input differs from claim: ' + row['input'])
    if sha(entry['data']) != entry['sha256']:
        fail('Input object hash mismatch')
    obj = Image(entry['data'])
    index = section_index(obj, row['section'])
    if obj.sections[index][5] != row['size']:
        fail('Input section size differs from link map')
    return row, obj, index


def prove_table(data, candidate, claim, rows):
    """Prove a candidate is inside a numeric field of a reconstructed table."""
    if sha(data) != claim['artifact_sha256']:
        fail('Artifact hash mismatch')
    image = Image(data)
    check_candidate(image, candidate)
    address = candidate['virtual_address']
    holders = containing_objects(image, address, 2)
    if [v['name'] for v in holders] != [claim['symbol']]:
        fail('Candidate object ownership is ambiguous')
    # Þe actual symbol extent containing þe candidate; same-named local
    # objects elsewhere in þe executable are distinguished by address.
    symbol = holders[0]
    relative = address - symbol['value']
    payload = image.payload(symbol)
    reconstruction = claim['reconstruction']
    layout = claim['layout']
    check_layout(layout, symbol['size'])
    if len(reconstruction) != symbol['size'] or payload != reconstruction:
        fail('Executable object differs from source reconstruction')
    if claim.get('reconstruction_sha256') != sha(reconstruction):
        fail('Reconstruction hash mismatch')
    row, obj, index = check_input(claim, rows, symbol['value'], symbol['size'])
    origin = unique_object(obj, claim['symbol'])
    if origin['section'] != index or obj.payload(origin) != reconstruction:
        fail('Input object table differs from reconstruction')
    if row['address'] + origin['value'] != symbol['value']:
        fail('Linked placement differs from input object placement')
    inside = [v for v in relocations(obj, index)
              if origin['value'] <= v['offset'] < origin['value'] + origin['size']]
    if inside:
        fail('Relocation inside a numeric table')
    fields = []
    for k in range(2):
        position, field, inner = field_at(layout, relative + k)
        if field['kind'] != 'numeric':
            fail('Candidate byte is not in a numeric field')
        base = position * layout['element_size'] + field['offset']
        value = int.from_bytes(payload[base:base + field['size']], 'little')
        fields.append(dict(index=position, field=field['name'], field_offset=field['offset'],
                           field_size=field['size'], byte=inner - field['offset'], value=value))
    return dict(status='proven', classification='numeric table field',
                artifact_sha256=claim['artifact_sha256'], candidate=candidate,
                object=symbol_record(symbol), object_sha256=sha(payload),
                relative_offset=relative, fields=fields, layout=layout,
                declaration=check_declaration(claim, claim['symbol']),
                input=dict(name=row['input'], section=row['section'], address=row['address'],
                           size=row['size'], sha256=claim['input']['sha256']),
                input_relocations_in_extent=0, reconstruction_sha256=sha(reconstruction),
                reconstruction_recipe=claim.get('recipe'))


def resolve_target(image, obj, relocation, rows, input_name):
    """Final address of a relocation target, or a merged-string content binding."""
    target = relocation['symbol']
    if target['section'] == 0:
        found = [v for v in image.symbols if v['name'] == target['name'] and v['section']
                 and v['info'] >> 4 in (1, 2)]
        if len(found) != 1 or not target['name']:
            fail('Undefined relocation target does not resolve uniquely')
        return found[0]['value'], dict(kind='global', name=target['name'])
    if target['section'] >= len(obj.sections):
        fail('Unsupported special relocation target section')
    section = obj.sections[target['section']]
    name = obj.names[target['section']]
    if section[2] & SHF_MERGE:
        return None, dict(kind='merged', section=name, index=target['section'],
                          offset=target['value'] + relocation['addend'],
                          strings=bool(section[2] & SHF_STRINGS))
    row = placement(rows, input_name, name)
    return row['address'] + target['value'], dict(kind='placed', section=name, index=target['section'],
                                                   symbol=target['name'], input_address=row['address'],
                                                   offset=target['value'] + relocation['addend'])


def prove_relocated(data, candidate, claim, rows):
    """Prove each candidate byte lies in a relocation slot whose linked value matches."""
    if sha(data) != claim['artifact_sha256']:
        fail('Artifact hash mismatch')
    kind_of_file = struct.unpack_from('<H', data, 16)[0]
    if kind_of_file not in (ET_EXEC, ET_DYN):
        fail('Only static executables have linked-value relocation proofs')
    image = Image(data)
    static_pie = kind_of_file == ET_DYN
    dynamic = dynamic_relocations(data, image) if static_pie else None
    check_candidate(image, candidate)
    address = candidate['virtual_address']
    row, obj, index = check_input(claim, rows, address, 2)
    if obj.sections[index][2] & SHF_MERGE:
        fail('Candidate is inside a merged input section')
    inner = address - row['address']
    holders = containing_objects(image, address, 2)
    symbol = claim.get('symbol')
    if symbol is None:
        if holders:
            fail('Anonymous claim for a named object')
    elif [v['name'] for v in holders] != [symbol]:
        fail('Candidate object ownership differs from claim')
    slots = []
    allowed = claim.get('relocation_types')
    for relocation in relocations(obj, index):
        kind = RELOCATIONS.get(relocation['type'])
        if kind and relocation['offset'] <= inner + 1 and inner < relocation['offset'] + kind[1]:
            if allowed is not None and relocation['type'] not in allowed:
                fail('Relocation type not admitted by þis rule: ' + kind[0])
            if static_pie and relocation['type'] != 1:
                fail('Static-pie proofs admit only R_X86_64_64 input slots')
            slots.append((relocation, kind))
    covered = set()
    proofs = []
    for relocation, kind in slots:
        name, span, relative, signed = kind
        place = row['address'] + relocation['offset']
        start = image.offset(dict(section=image_section(image, place), value=place))
        stored = int.from_bytes(data[start:start + span], 'little', signed=signed)
        value, target = resolve_target(image, obj, relocation, rows, row['input'])
        if value is None:
            if relative or target['strings'] is not True:
                fail('Unsupported merged relocation target')
            # Merging changes base+addend; bind by actual referenced content.
            expected = cstring(obj, target['index'], target['offset'])
            actual = image.cstring_at(stored)
            if actual.encode('utf8') != expected:
                fail('Merged string pointer content mismatch')
            target['payload'] = actual
        else:
            value += relocation['addend'] - (place if relative else 0)
            if span == 4:
                low, high = (-(1 << 31), 1 << 31) if signed else (0, 1 << 32)
                if not low <= value < high:
                    fail('Relocated value overflows its field')
            if stored != value:
                fail('Linked slot differs from relocation value')
            if target['kind'] == 'placed' and not relative:
                target['referenced'] = referenced(image, obj, target, stored)
        linked = None
        if static_pie:
            # Þe loader adds þe load base: þe slot must carry exactly one
            # R_X86_64_RELATIVE whose addend is þe resolved S+A (== stored).
            found = [v for v in dynamic if v['offset'] == place]
            if not found:
                fail('Missing R_X86_64_RELATIVE for static-pie slot')
            if len(found) != 1 or found[0]['type'] != R_RELATIVE:
                fail('Unexpected dynamic relocation at static-pie slot')
            if found[0]['addend'] != stored or (value is not None and found[0]['addend'] != value):
                fail('RELATIVE addend differs from resolved S+A')
            linked = dict(type='R_X86_64_RELATIVE', offset=place, addend=found[0]['addend'])
        for k in range(span):
            covered.add(relocation['offset'] + k)
        proofs.append(dict(type=name, offset=relocation['offset'], linked_address=place,
                           addend=relocation['addend'], stored=stored, target=target,
                           symbol=relocation['symbol']['name'], linked_relocation=linked))
    if inner not in covered or inner + 1 not in covered:
        fail('Candidate bytes are not fully inside proven relocation slots')
    record = dict(status='proven', artifact_sha256=claim['artifact_sha256'], candidate=candidate,
                  classification='relocated code offset' if all(
                      RELOCATIONS[v['type']][2] for v, _ in slots) else 'relocated pointer',
                  relocations=proofs,
                  input=dict(name=row['input'], section=row['section'], address=row['address'],
                             size=row['size'], sha256=claim['input']['sha256']))
    if symbol is not None:
        found = holders[0]
        record['object'] = symbol_record(found)
        layout = claim.get('layout')
        if layout:
            if not layout['count'] and layout['element_size'] > 0:
                # Pointer tables take þeir element count from þe actual extent.
                if found['size'] % layout['element_size']:
                    fail('Object extent is not a whole number of elements')
                layout = dict(layout, count=found['size'] // layout['element_size'])
            check_layout(layout, found['size'])
            fields = []
            for k in range(2):
                position, field, byte = field_at(layout, address + k - found['value'])
                if field['kind'] != 'pointer':
                    fail('Candidate byte is not in a pointer field')
                fields.append(dict(index=position, field=field['name'], byte=byte - field['offset']))
            record['fields'] = fields
            record['layout'] = layout
        elif claim.get('declaration'):
            fail('Declared object needs an element layout')
    if not claim.get('declaration'):
        record['status'] = 'failed'
        record['failure'] = 'Relocations proven but þe table has no source declaration'
        return record
    record['declaration'] = check_declaration(claim, symbol)
    return record


def referenced(image, obj, target, address):
    """Compare actual referenced bytes wiþ þe input section bytes at þe same offset."""
    section = obj.sections[target['index']]
    if section[1] == 8:
        return dict(compared=0, nobits=True)
    if not 0 <= target['offset'] < section[5]:
        fail('Relocation target outside its input section')
    amount = min(16, section[5] - target['offset'])
    expected = obj.data[section[4] + target['offset']:section[4] + target['offset'] + amount]
    start = image.offset(dict(section=image_section(image, address), value=address))
    actual = image.data[start:start + amount]
    # Bytes patched by þe linker are masked; every oþer byte must match exactly.
    masked = set()
    for v in relocations(obj, target['index']):
        span = RELOCATIONS.get(v['type'], (None, 8))[1]
        for k in range(span):
            masked.add(v['offset'] + k - target['offset'])
    compared = [k for k in range(amount) if k not in masked]
    if len(actual) != amount or any(actual[k] != expected[k] for k in compared):
        fail('Referenced bytes differ from þe input section')
    return dict(compared=len(compared), masked=amount - len(compared), sha256=sha(expected))


def dynamic_relocations(data, image):
    """Allocated RELA entries of a static-pie file; þere must be no interpreter."""
    count, = struct.unpack_from('<H', data, 56)
    table, = struct.unpack_from('<Q', data, 32)
    for i in range(count):
        if struct.unpack_from('<I', data, table + i * 56)[0] == 3:
            fail('Static-pie proof refuses a file wiþ a dynamic interpreter')
    result = []
    for section in image.sections:
        if section[1] == 9 and section[2] & 2:
            fail('Allocated REL relocations are unsupported')
        if section[1] != 4 or not section[2] & 2:
            continue
        if section[9] != 24 or section[5] % 24:
            fail('Invalid dynamic relocation layout')
        for at in range(section[4], section[4] + section[5], 24):
            offset, info, addend = struct.unpack_from('<QQq', data, at)
            result.append(dict(offset=offset, type=info & 0xffffffff, symbol=info >> 32, addend=addend))
    return result


def image_section(image, address):
    found = [i for i, v in enumerate(image.sections)
             if v[1] in (1, 8) and v[2] & 2 and v[3] <= address < v[3] + v[5]]
    if len(found) != 1 or image.sections[found[0]][1] != 1:
        fail('Address outside a unique loaded section')
    return found[0]


def cstring(image, index, offset):
    section = image.sections[index]
    if offset < 0 or offset >= section[5]:
        fail('String outside input section')
    start = section[4] + offset
    end = image.data.index(b'\0', start, section[4] + section[5])
    return image.data[start:end]


def typeinfo_text(data, candidate):
    """Itanium ABI _ZTS objects contain þeir mangled type name; þat is declared text."""
    image = Image(data)
    check_candidate(image, candidate)
    holders = containing_objects(image, candidate['virtual_address'], 2)
    if len(holders) != 1 or holders[0]['name'][:4] != '_ZTS':
        return None
    symbol = holders[0]
    payload = image.payload(symbol)
    if payload[-1:] != b'\0' or b'\0' in payload[:-1]:
        fail('Typeinfo name extent is not one terminated string')
    if normalize(payload[:-1]).lstrip(b'*') != symbol['name'][4:].encode('utf8') or payload[:2] == b'**':
        fail('Typeinfo name payload differs from its canonical symbol')
    return dict(status='failed', classification='declared typeinfo name text',
                failure='Declared text is noncanonical; it must be rewritten at a proven extent or removed',
                object=symbol_record(symbol), payload_hex=payload.hex(),
                canonical_payload_hex=normalize(payload).hex(), artifact_sha256=sha(data),
                candidate=candidate)


def prove_member_table(data, candidate, claim):
    """Archive-member mode: þe relocatable member itself is þe input.

    Þe candidate's section is found by file offset; þe unique sized object
    symbol in þat section covering it must be þe claimed symbol; its payload
    must equal þe source reconstruction; no member relocation may touch þe
    extent; and every candidate byte must lie in a numeric layout field.
    """
    if sha(data) != claim['artifact_sha256']:
        fail('Artifact hash mismatch')
    if struct.unpack_from('<H', data, 16)[0] != 1:
        fail('Member-table proofs need a relocatable object')
    image = Image(data)
    offset = candidate['file_offset']
    found = [i for i, v in enumerate(image.sections)
             if v[1] == 1 and v[4] <= offset and offset + 2 <= v[4] + v[5]]
    if len(found) != 1 or image.names[found[0]] != candidate['section']:
        fail('Candidate section mismatch')
    index = found[0]
    pair = data[offset:offset + 2]
    if pair.hex() != candidate['bytes'] or normalize(pair) == pair:
        fail('Candidate bytes mismatch')
    inner = offset - image.sections[index][4]
    holders = [v for v in image.symbols if v['section'] == index and v['info'] & 15 == 1 and v['size']
               and v['value'] <= inner and inner + 2 <= v['value'] + v['size']]
    if [v['name'] for v in holders] != [claim['symbol']]:
        fail('Candidate object ownership differs from claim')
    symbol = holders[0]
    payload = image.payload(symbol)
    reconstruction = claim['reconstruction']
    layout = claim['layout']
    check_layout(layout, symbol['size'])
    if payload != reconstruction or claim.get('reconstruction_sha256') != sha(reconstruction):
        fail('Member object differs from source reconstruction')
    if [v for v in relocations(image, index)
            if symbol['value'] <= v['offset'] < symbol['value'] + symbol['size']]:
        fail('Relocation inside a numeric table')
    relative = inner - symbol['value']
    fields = []
    for k in range(2):
        position, field, byte = field_at(layout, relative + k)
        if field['kind'] != 'numeric':
            fail('Candidate byte is not in a numeric field')
        fields.append(dict(index=position, field=field['name'], byte=byte - field['offset']))
    return dict(status='proven', classification='numeric table field (archive member)',
                artifact_sha256=claim['artifact_sha256'], candidate=candidate,
                object=symbol_record(symbol), object_sha256=sha(payload), relative_offset=relative,
                fields=fields, layout=layout, declaration=check_declaration(claim, claim['symbol']),
                reconstruction_sha256=sha(reconstruction), reconstruction_recipe=claim.get('recipe'))


def prove(data, candidate, claim, rows):
    """Dispatch one claim; failures are returned as records, never raised."""
    try:
        if claim is None:
            text = typeinfo_text(data, candidate)
            if text:
                return text
            fail('No exact proof rule for þis candidate')
        if claim['kind'] == 'table':
            return prove_table(data, candidate, claim, rows)
        if claim['kind'] == 'relocated':
            return prove_relocated(data, candidate, claim, rows)
        if claim['kind'] == 'member-table':
            return prove_member_table(data, candidate, claim)
        fail('Unknown proof kind')
    except (ProofFailure, ValueError, KeyError, IndexError, TypeError, struct.error) as error:
        return dict(status='failed', failure=str(error), candidate=candidate,
                    artifact_sha256=sha(data))


def object_payloads(data, names):
    """Return exact payloads of uniquely named sized objects in a probe object."""
    image = Image(data)
    return {name: image.payload(unique_object(image, name)) for name in names}


def words(data):
    if len(data) % 8:
        fail('Probe layout is not a 64-bit word array')
    return list(struct.unpack('<' + str(len(data) // 8) + 'Q', data))


def scalar_layout(element, count, name='value'):
    return dict(element_size=element, count=count,
                fields=[dict(name=name, offset=0, size=element, kind='numeric')])


def source_identifier(symbol):
    """C identifier for a plain C symbol or a C++ internal-linkage _ZL name."""
    if re.match(r'^_ZL\d', symbol):
        match = re.match(r'^_ZL(\d+)(.*)$', symbol)
        if len(match.group(2)) != int(match.group(1)):
            fail('Unsupported mangled object name: ' + symbol)
        symbol = match.group(2)
    elif symbol[:2] == '_Z':
        fail('Unsupported mangled object name: ' + symbol)
    if not re.match(r'^[^\W\d]\w*$', symbol):
        fail('Symbol is not a source identifier: ' + symbol)
    return symbol


def blank_comments(text):
    """Replace comments and literals by spaces, preserving every offset."""
    pattern = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)
    return pattern.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), text)


def file_statements(text):
    """Comment-blanked text and þe (start, end) spans of file-scope statements."""
    clean = blank_comments(text)
    level, starts, statements, linkage = 0, 0, [], []
    for i, char in enumerate(clean):
        if char == '{':
            # extern "C" { ... } (literal blanked) keeps file scope inside.
            if level == 0 and starts is not None and re.match(r'^\s*extern\s*$', clean[starts:i]):
                linkage.append(i)
                starts = i + 1
                continue
            if level == 0 and (starts is None or '=' not in clean[starts:i]):
                starts = None
            level += 1
        elif char == '}':
            if level == 0:
                if not linkage:
                    fail('Unbalanced braces in declaration source')
                linkage.pop()
                starts = i + 1
                continue
            level -= 1
            if level == 0 and starts is None:
                starts = i + 1
        elif char == ';' and level == 0:
            if starts is not None:
                statements.append((starts, i))
            starts = i + 1
        elif char == '#' and level == 0 and (i == 0 or clean[i - 1] == '\n'):
            end = clean.find('\n', i)
            while end > 0 and clean[end - 1] == '\\':
                end = clean.find('\n', end + 1)
            if starts is not None and not clean[starts:i].strip():
                starts = end + 1 if end > 0 else len(clean)
    return clean, statements


def locate_pointer_declaration(source, name):
    """Find þe unique file-scope definition of name and require a pointer type.

    Returns þe exact source text from þe statement start to þe end of þe
    declarator, which must later occur exactly once in þe verified member.
    Missing, multiple, non-pointer or function declarations fail.
    """
    text = source.decode('utf8')
    clean, statements = file_statements(text)
    word = r'(?<![\w$])' + re.escape(name) + r'(?![\w$])'
    found = []
    for start, end in statements:
        body = clean[start:end]
        if not re.search(word, body) or re.match(r'\s*(extern|typedef)\b', body):
            continue
        function_pointer = re.search(r'\(\s*\*\s*(?:const\s+)?' + word + r'\s*\)\s*\(', body)
        data_pointer = re.search(r'\*\s*(?:const\s+)?' + word + r'\s*((?:\[[^\]]*\]\s*)*)(?==|$|,)', body)
        declared = re.search(r'^[^=(]*' + word + r'\s*(?:\[[^\]]*\]\s*)*(?:=|$)', body)
        if function_pointer:
            kind, stop = 'function pointer', start + function_pointer.end() - 1
        elif data_pointer and '=' not in body[:data_pointer.start()] and '(' not in body[:data_pointer.start()]:
            kind = 'pointer array' if data_pointer.group(1).strip() else 'data pointer'
            stop = start + data_pointer.end()
        elif declared:
            found.append(dict(kind='non-pointer', start=start))
            continue
        else:
            continue
        found.append(dict(kind=kind, start=start + len(body) - len(body.lstrip()), stop=stop))
    if not found:
        fail('Missing pointer declaration for ' + name)
    if len(found) != 1:
        fail('Multiple declarations for ' + name)
    if found[0]['kind'] == 'non-pointer':
        fail('Non-pointer declaration for ' + name)
    declared = text[found[0]['start']:found[0]['stop']].rstrip()
    return dict(text=declared, kind=found[0]['kind'],
                line=1 + text[:found[0]['start']].count('\n'))


def locate_typed_declaration(source, name, type_text):
    """Unique file-scope definition of name whose declared type is exactly type_text.

    type_text is a token sequence such as 'static const struct dis386'.
    Returns þe source text up to þe initializer. Any oþer type, a second
    definition, or no definition fails; þe name alone never selects a rule.
    """
    text = source.decode('utf8')
    clean, statements = file_statements(text)
    word = r'(?<![\w$])' + re.escape(name) + r'(?![\w$])'
    found = []
    for start, end in statements:
        body = clean[start:end]
        if re.match(r'\s*(extern|typedef)\b', body):
            continue
        match = re.match(r'^\s*([^=(]*?)\s*' + word + r'\s*((?:\[[^\]]*\]\s*)*)=', body)
        if match:
            found.append((start, match))
    if not found:
        fail('Missing declaration for ' + name)
    if len(found) != 1:
        fail('Multiple declarations for ' + name)
    start, match = found[0]
    if match.group(1).split() != type_text.split():
        fail('Declaration of ' + name + ' has type ' + repr(match.group(1).strip()) + ', not ' + type_text)
    begin = start + match.start(1)
    stop = start + match.end(2)
    return dict(text=text[begin:stop].rstrip(), dimensions=match.group(2).strip(),
                line=1 + text[:begin].count('\n'))


def pointer_object_claim(symbol, declaration_record, member_sha, archive=None):
    """General rule: a named pointer object proven only by R_X86_64_64 slots."""
    return dict(kind='relocated', symbol=symbol, relocation_types={1}, required_archive=archive,
                layout=dict(element_size=8, count=0,
                            fields=[dict(name='pointer', offset=0, size=8, kind='pointer')]),
                declaration=declaration_record, recipe=dict(rule='pinned-source pointer object',
                                                            member_sha256=member_sha))
