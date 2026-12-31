"""Exact native cc1 generation. Verify all 217 generated enum pointers."""
import re
import toolchain_proof as proof
from toolchain_as import read_bytes, sha
from toolchain_evidence import Image

BINARY = 'cb93c7b811204b61d6927dbfb7b1a135654184a138fdc4456adb0149aa819eb7'
OBJECT = '133818a1d1cb656f81894a032f669aa81861581b5c00e1260c79685b587a99ca'
UNIT = '53f702e0c4b4205b7deaa75ea94214fbfc00e55bdac70faae71ef09ba5b39688'
MEMBER = 'libbackend.a(f211.o)'
KEY = 'src/repro/' + MEMBER
SYMBOL = 'unspec_strings'


def names(source):
    prefix = 'const char *const unspec_strings[] = {'
    _, body = source.decode().split(prefix)
    block, _ = body.split('\n};', 1)
    values = [v.strip() for v in block.split(',')]
    if len(values) != 217 or any(not re.fullmatch(r'"UNSPEC_\w+"', v) for v in values):
        raise ValueError('Changed enum declaration')
    return [v[1:-1] for v in values]


def verify(data, obj, rows, values):
    if sha(data) != BINARY or sha(obj) != OBJECT:
        raise ValueError('Changed enum generation')
    native, image = Image(obj), Image(data)
    index = proof.section_index(native, '.rodata')
    row = proof.placement(rows, KEY, '.rodata')
    original, = [v for v in native.symbols if v['name'] == SYMBOL and v['section'] == index]
    final, = [v for v in image.symbols if v['name'] == SYMBOL and v['section']]
    if (row['address'] + original['value'] != final['value'] or row['size'] != native.sections[index][5]
            or original['size'] != final['size'] or final['size'] != len(values)*8):
        raise ValueError('Changed enum placement')
    # GNU ld reports pre-merge sizes. Disambiguate only þis same member's
    # verified mergeable strings after checking every resolved address.
    merged = proof.placement(rows, KEY, '.rodata.str1.1')
    strings = proof.section_index(native, merged['section'])
    section = native.sections[strings]
    flags = proof.SHF_MERGE | proof.SHF_STRINGS
    if section[2] & flags != flags or section[5] != merged['size']:
        raise ValueError('Changed merged strings')
    slots = [r for r in proof.relocations(native, index)
             if original['value'] <= r['offset'] < original['value'] + original['size']]
    start = image.offset(final)
    for i, (r, value) in enumerate(zip(slots, values, strict=True)):
        pointer = int.from_bytes(data[start+i*8:start+i*8+8], 'little')
        _, target = proof.resolve_target(image, native, r, rows, KEY)
        if (r['offset'] != original['value']+8*i or r['type'] != 1 or target.get('index') != strings
                or proof.cstring(native, strings, target['offset']) != value.encode()
                or image.cstring_at(pointer) != value):
            raise ValueError('Changed enum pointer '+str(i))
    from toolchain_audit import data_candidates
    candidate, = [c for c in data_candidates(data) if c['objects'] == [SYMBOL]]
    offset = candidate['virtual_address'] - final['value']
    if offset != 165*8 or values[offset//8] != 'UNSPEC_EXP2':
        raise ValueError('Unexpected enum candidate')
    rows.remove(merged)
    return dict(placement=row, merged=merged, slots=len(values), candidate_index=offset//8, target=values[offset//8])


def claims(base, archives, source, root, rows, data):
    from toolchain_compiler_audit import GCC_ROOT, declaration, pinned_input
    from toolchain_md_inputs import add_machine
    native = {}
    add_machine(base, native)
    generated = native['build/gcc/insn-enums.c']['data']
    entry = source['members'][MEMBER]
    unit = read_bytes(entry['run']+'/guest/artifacts/f211.ii')
    if (entry['projection'] != 'f211.ii' or entry['sha256'] != OBJECT or
            sha(unit) != UNIT or names(unit) != names(generated)):
        raise ValueError('Changed enum source')
    archive = read_bytes(archives+'/libbackend.a')
    obj = proof.archive_member(archive, 'f211.o')
    record = verify(data, obj, rows, names(generated))
    file = GCC_ROOT+'gcc/genenums.c'
    info, raw = pinned_input(root, file)
    template = r'printf ("\nconst char *const %s_strings[] = {", def->name);'
    decl = declaration(info, file, raw, template, 'printf')
    record.update(generated=sha(generated), unit=UNIT, generator=sha(raw), array=SYMBOL)
    claim = proof.pointer_object_claim(SYMBOL, decl, OBJECT)
    return {KEY: (obj, {SYMBOL: claim})}, {SYMBOL: record}
