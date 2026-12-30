"""Pinned GAS configure snippets and a separate behavioral witness."""
import struct
from glyph import normalize
from toolchain_as import elf_record, sha
from toolchain_consume import manifest, pinned
from toolchain_evidence import Image
from toolchain_host_maps import omit
from toolchain_proof import relocations

INDEX = '64cba249978db2cb84b1938eca211adc96277f5f996dab4f173f38b8169b2fba'
FILE = 'autohost-260-118/inputs/asm.in'
TESTS = (
    (22688, 22699, 'BALIGN_AND_P2ALIGN', '.balign and .p2align', '.balign 4\n.p2align 2'),
    (22725, 22736, 'MAX_SKIP_P2ALIGN', '.p2align wiþ maximum skip', '.p2align 4,,7'),
    (22797, 22809, 'SUBSECTION_ORDERING', 'working .subsection -1',
     'conftest_label1: .word 0\n.subsection -1\nconftest_label2: .word 0\n.previous'),
    (22845, 22856, 'WEAK', '.weak', '\t.weak foobar'),
    (22881, 22892, 'WEAKREF', '.weakref', '\t.weakref foobar, barfnot'))
NAMES = ['HAVE_GAS_' + row[2] for row in TESTS]
# Eight bytes of padding exceed maximum skip. Seven are permitted.
WITNESS = b""".data
.byte 1
.balign 4,2
.byte 3
.p2align 2,4
.p2align 4,,7
.byte 5
.p2align 4,,7
.weak foobar
.weakref alias, barfnot
.quad foobar, alias
"""


def snippet(lines, log, root, test):
    start, line, key, label, src = test
    cmd = line + src.count('\n') + 2
    result = cmd + (22 if key == 'SUBSECTION_ORDERING' else 14)
    title = 'checking assembler for ' + label
    prefix = f'configure:{start}: ' + title
    i, = [j for j, row in enumerate(log) if normalize(row.encode()).decode() == prefix]
    if (title not in normalize(lines[start-1].encode()).decode()
            or '\n'.join(lines[line-1:cmd-2]) != "    $as_echo '" + src + "' > conftest.s"
            or lines[result+3] != '$as_echo "#define HAVE_GAS_' + key + ' 1" >>confdefs.h'
            or log[i+1:i+4] != [f'configure:{cmd}: {root}/binutils/as --64  -o conftest.o conftest.s >&5',
                                f'configure:{cmd+3}: $? = 0', f'configure:{result}: result: yes']):
        raise ValueError('Changed GAS check ' + key)
    return (src + '\n').encode()


SECTION_INDEX = '8204162106dfd15ec432c16e976c3be62adb5b64172e231b6d37d8232840211a'
SECTIONS = (
    (23385, 23404, 23433, 'HAVE_AS_LEB128', 'leb128', '.sleb128 and .uleb128',
     '\t.data\n\t.uleb128 L2 - L1\nL1:\n\t.uleb128 1280\n\t.sleb128 -1010\nL2:'),
    (23777, 23791, 23805, 'HAVE_GAS_SECTION_EXCLUDE', 'section_exclude_e',
     'section exclude flag', '.section foo1,"e"\n  .byte 0,0,0,0'),
    (23858, 23872, 23886, 'HAVE_GAS_SHF_MERGE', 'shf_merge',
     'section merging support', '.section .rodata.str, "aMS", @progbits, 1'))


def count(number):
    return len(TESTS) + (len(SECTIONS) if number == 262 else 0)


def section_inputs(lines, log, root):
    if ("target='x86_64-pc-linux-musl'" not in log
            or 'as_minor -lt 11' not in ' '.join(lines[23419:23425])
            or 'if test $gcc_cv_as_section_exclude_e = no;' not in lines[23808]
            or 'if test $gcc_cv_as_shf_merge = no;' not in lines[23889]
            or any(v.split(': ', 1)[0] in ('configure:23823', 'configure:23891')
                   or v.partition('=')[0] == 'gcc_cv_as_section_exclude_hash' for v in log)):
        raise ValueError('Changed GAS version, target or fallback')
    for start, cmd, result, name, cache, title, src in SECTIONS:
        label = 'checking assembler for ' + title
        i, = [j for j, v in enumerate(log) if v == f'configure:{start}: ' + label]
        flags = '' if cache == 'leb128' else '--fatal-warnings'
        if (label not in lines[start-1]
                or '\n'.join(lines[cmd-3-src.count('\n'):cmd-2]) != "    $as_echo '" + src + "' > conftest.s"
                or log[i+1:i+4] != [f'configure:{cmd}: {root}/binutils/as --64 {flags} -o conftest.o conftest.s >&5',
                                    f'configure:{cmd+3}: $? = 0', f'configure:{result}: result: yes']
                or f"gcc_cv_as_{cache}='yes'" not in log or '#define ' + name + ' 1' not in log
                or not any('#define ' + name + ' ' in v for v in lines[result:result+50])):
            raise ValueError('Changed GAS section check ' + name)
        yield (src + '\n').encode()


def prepare(base, root, files, info, configure, log, number=261):
    pins = manifest(base, 'continuation-72.json', INDEX)['sha256']
    data = files['asm.in']
    if data != pinned(base + '/' + FILE, pins[FILE]) or info['inherited_records'] != 94:
        raise ValueError('Changed GAS baseline')
    lines, records = configure.decode().splitlines(), log.decode().splitlines()
    for i, test in enumerate(TESTS):
        files['gas%d.s' % i] = snippet(lines, records, root, test)
    files['witness.s'] = WITNESS
    files['asm.in'] = omit(data, NAMES)
    info.update(gas=NAMES, gas_index=INDEX, inherited_records=94-len(NAMES))
    if number == 262:
        pins = manifest(base, 'continuation-73.json', SECTION_INDEX)['sha256']
        key = 'autohost-261-120/inputs/asm.in'
        if files['asm.in'] != pinned(base + '/' + key, pins[key]):
            raise ValueError('Changed section baseline')
        for i, src in enumerate(section_inputs(lines, records, root), len(TESTS)):
            files[f'gas{i}.s'] = src
        added = [row[3] for row in SECTIONS]
        files['asm.in'] = omit(files['asm.in'], added)
        info.update(gas=NAMES + added, section_index=SECTION_INDEX, inherited_records=94-count(number))
    names = info['maps'] + info['gas'] + info['assembler']
    files['features-local.h'] = ('static const char *const features[] = {"' + '","'.join(names) + '"};\n').encode()


def steps(offset, number=261):
    pairs = [(f'gas{i}', f'test{i+offset}') for i in range(len(TESTS))]
    rows = [['GASUNIT', f'/usr/bin/as --64 -o {obj}.o /src/repro/{src}.s >> as.log 2>&1', obj + '.o as.log']
            for src, obj in pairs + [('witness', 'witness')]]
    if number == 262:
        rows.append(['ASVERSION', '/usr/bin/as --version > version.log 2>> as.log', 'version.log as.log'])
        for i in range(len(TESTS), count(number)):
            flags = '' if i == len(TESTS) else '--fatal-warnings '
            obj = f'test{i+offset}.o'
            rows.append(['GASUNIT', f'/usr/bin/as --64 {flags}-o {obj} /src/repro/gas{i}.s >> as.log 2>&1',
                         obj + ' as.log'])
    return rows


def inspect(name, data, key):
    record = elf_record(name, data, 1, [], [])
    image = Image(data)
    witness = key == 'witness'
    labels = key == 'SUBSECTION_ORDERING'
    align = {'BALIGN_AND_P2ALIGN': 4, 'MAX_SKIP_P2ALIGN': 16}.get(key, 1)
    payload = bytes([1, 2, 2, 2, 3, 4, 4, 4, 5]) + bytes(23) if witness else b''
    note = struct.pack('<12I', 4, 32, 5, 0x00554e47, 0xc0010002, 4, 0, 0, 0xc0010001, 4, 1, 0)
    sections = {'.text': (1, 6, align, bytes(4 if labels else 0)),
                '.data': (1, 3, 16 if witness else 1, payload),
                '.bss': (8, 3, 1, b''), '.note.gnu.property': (7, 2, 8, note)}
    names = ['', '.text', '.data'] + (['.rela.data'] if witness else []) + ['.bss', '.note.gnu.property']
    if labels or witness:
        names += ['.symtab', '.strtab']
    if key == 'leb128':
        names += ['.symtab', '.strtab']
        payload = bytes.fromhex('04 80 0a 8e 78')
        sections['.data'] = (1, 3, 1, payload)
    if key in ('section_exclude_e', 'shf_merge'):
        exclude = key == 'section_exclude_e'
        label = 'foo1' if exclude else '.rodata.str'
        names.insert(4, label)
        sections[label] = (1, 0x80000000 if exclude else 0x32, 1, bytes(4) if exclude else b'')
    if not record['passed'] or image.names != names + ['.shstrtab']:
        raise ValueError('Changed GAS object layout')
    for label, (kind, flags, boundary, content) in sections.items():
        s = image.sections[image.names.index(label)]
        if (s[9] != int(label == '.rodata.str') or
                (s[1], s[2], s[8], s[5], data[s[4]:s[4]+s[5]]) != (kind, flags, boundary, len(content), content)):
            raise ValueError('Changed GAS section ' + label)
    symbols = [(s['name'], s['info'], s['section'], s['value'], s['size']) for s in image.symbols]
    expected = [('', 0, 0, 0, 0), ('L2', 0, 2, 5, 0), ('L1', 0, 2, 1, 0)] if key == 'leb128' else []
    if labels or witness:
        expected = [('', 0, 0, 0, 0)]
        if labels:
            expected += [('conftest_label1', 0, 1, 2, 0), ('conftest_label2', 0, 1, 0, 0)]
        else:
            expected += [('foobar', 32, 0, 0, 0), ('barfnot', 32, 0, 0, 0)]
    refs = []
    if witness:
        rela = image.sections[3]
        if (rela[1], rela[5], rela[6], rela[7]) != (4, 48, image.names.index('.symtab'), 2):
            raise ValueError('Changed GAS relocation table')
        refs = [(r['offset'], r['type'], r['symbol']['name'], r['addend']) for r in relocations(image, 2)]
    wanted = [(16, 1, 'foobar', 0), (24, 1, 'barfnot', 0)] if witness else []
    if symbols != expected or refs != wanted:
        raise ValueError('Changed GAS symbols or references')
    return dict(object=record, text_alignment=align, payload=payload.hex(),
                symbols=list(map(list, symbols)), references=list(map(list, refs)))


def audit(info, outputs, offset, number=261):
    added = [row[3] for row in SECTIONS] if number == 262 else []
    if (outputs['as.log'] or info['gas'] != NAMES + added or info['gas_index'] != INDEX
            or info['inherited_records'] != 94-count(number)):
        raise ValueError('Changed GAS evidence')
    records = {}
    for i, (line, _, key, _, _) in enumerate(TESTS):
        name = f'test{i+offset}.o'
        records[NAMES[i]] = dict(line=line, **inspect(name, outputs[name], key))
    result = dict(checks=records, witness=inspect('witness.o', outputs['witness.o'], 'witness'))
    if number == 262:
        version = outputs['version.log']
        if (info['section_index'] != SECTION_INDEX or
                sha(version) != '36c7f6ed5b6b94ee118855d9a436d6929cc4e898c0cdfc3582a8dcf7bc9f455e'):
            raise ValueError('Changed GAS version or baseline')
        result.update(version=version.decode().splitlines()[0], skipped=[23823, 23891])
        for i, (line, _, _, feature, key, _, _) in enumerate(SECTIONS, offset + len(TESTS)):
            name = f'test{i}.o'
            records[feature] = dict(line=line, **inspect(name, outputs[name], key))
    return result
