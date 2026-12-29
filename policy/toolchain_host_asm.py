"""Native x86 configure snippets and exact relocatable object checks."""
import re
import struct
from toolchain_as import elf_record, read_bytes, sha
from toolchain_consume import manifest, pinned
from toolchain_evidence import Image
from toolchain_proof import relocations
import toolchain_preprocess as tp

INDEX = 'febbf636dfa7b658d97d773c048ea3e4f69a9c072b509a05cd6c0fabe136d4b1'
FILE = 'autohost-255-113/inputs/runtime.in'
TESTS = (
    ('FILDS', 26083, '67df450067df5500'), ('FILDQ', 26115, '67df6d0067df7d00'),
    ('FFREEP', 26179, 'dfc1'), ('QUAD', 26211, '0000000000000000'),
    ('SAHF', 26243, '9e'), ('INTERUNIT_MOVQ', 26276, '480f7ec066480f6ec0'),
    ('HLE', 26311, '67f2f00fb131'), ('SWAP', 26343, '8bec'),
    ('DIFF_SECT_DELTA', 26375, '9090'),
    ('REP_LOCK_PREFIX', 26413, 'f3a5f3c3f390f30fbcc1f30fbdc167f0013c3067f0830c2400'),
    ('UD2', 26451, '0f0b'))
NAMES = ['HAVE_AS_IX86_' + k for k, _, _ in TESTS]


def snippet(lines, log, root, line, key):
    block = '\n'.join(lines[line-1:line+30])
    m = re.match(r"    \$as_echo '([^']+)' > conftest.s\n", block)
    if not m or '#define ' + key + ' ' not in block:
        raise ValueError('Unexpected assembler test')
    src = m[1] + '\n'
    pos = line + src.count('\n') + 1
    cmd = 'configure:%d: ' % pos + root + '/binutils/as --64  -o conftest.o conftest.s >&5'
    i, = [i for i, v in enumerate(log) if v == cmd]
    if log[i+1:i+3] != ['configure:%d: $? = 0' % (pos+3), 'configure:%d: result: yes' % (pos+14)]:
        raise ValueError('Missing assembler success')
    return src.encode()


def omit(data):
    rows, template = data.split(b'\n\n', 1)
    result, names = [], []
    for row in rows.splitlines():
        key = row.split(b' ', 1)[0].decode()
        if key in NAMES:
            names.append(key)
            row = b'?' + key.encode()
        result.append(row)
    if names != NAMES:
        raise ValueError('Unexpected assembler answers')
    return b'\n'.join(result) + b'\n\n' + template


def prepare(base, root, files, info, configure, log):
    pins = manifest(base, 'continuation-69.json', INDEX)['sha256']
    data = files.pop('runtime.in')
    if data != pinned(base + '/' + FILE, pins[FILE]) or info['inherited_records'] != 108:
        raise ValueError('Unexpected assembler baseline')
    lines = configure.decode().splitlines()
    log = log.decode().splitlines()
    for i, (_, line, _) in enumerate(TESTS):
        files['test%d.s' % i] = snippet(lines, log, root, line, NAMES[i])
    files['objects.c'] = read_bytes('/repo/guest/host-objects.c')
    files['features-local.h'] = ('static const char *const features[] = {"' + '","'.join(NAMES) + '"};\n').encode()
    files['asm.in'] = omit(data)
    files['bad.in'] = b'?UNKNOWN\n\n'
    info.update(assembler=NAMES, runtime_input=sha(data), assembler_index=INDEX, inherited_records=97)


def steps(offset=0):
    rows = [['ASBUILD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/objects.c -o objects 2> as.log',
             'objects as.log']]
    for i in range(offset, offset + len(TESTS)):
        rows.append(['ASUNIT', '/usr/bin/as --64 -o test%d.o /src/repro/test%d.s >> as.log 2>&1' % (i, i - offset),
                     'test%d.o as.log' % i])
    return rows + [['ASREJECT', 'if ./objects < /src/repro/bad.in > bad.log 2>&1; '
                    'þen exit 1; else test "$?" = 2; fi', 'bad.log'],
                   ['ASRESULT', './objects < /src/repro/asm.in > runtime.in 2>> as.log', 'runtime.in as.log']]


def inspect(name, data, test):
    key, _, text = test
    record = elf_record(name, data, 1, [], [])
    image = Image(data)
    expected = {'.text': bytes.fromhex(text)}
    if key == 'DIFF_SECT_DELTA':
        expected['.rodata'] = bytes(8)
    isa, features = {'FFREEP': (1, 3), 'QUAD': (0, 1), 'SAHF': (3, 1),
                     'INTERUNIT_MOVQ': (1, 13)}.get(key, (1, 1))
    expected['.note.gnu.property'] = struct.pack('<12I', 4, 32, 5, 0x00554e47,
                                                 0xc0010002, 4, isa, 0, 0xc0010001, 4, features, 0)
    actual = {}
    for i, s in enumerate(image.sections):
        if s[2] & 2 and s[5]:
            label = image.names[i]
            note = label == '.note.gnu.property'
            if (label in actual or label not in expected or s[1] != (7 if note else 1)
                    or s[2] != (6 if label == '.text' else 2) or (note and s[8] != 8)):
                raise ValueError('Unexpected assembler section')
            actual[label] = data[s[4]:s[4]+s[5]]
            rows = relocations(image, i)
            refs = [(v['offset'], v['type'], image.names[v['symbol']['section']], v['addend']) for v in rows]
            wanted = [(0, 2, '.text', 1), (4, 2, '.text', 4)] if label == '.rodata' else []
            if refs != wanted or any(v['symbol']['value'] or v['symbol']['info'] != 3 for v in rows):
                raise ValueError('Changed assembler relocation')
    if actual != expected or not record['passed']:
        raise ValueError('Changed assembler object')
    return record


def audit(info, outputs, offset=0):
    helper = elf_record('objects', outputs['objects'], 2, ['main'], [])
    if (not helper['passed'] or outputs['as.log'] or outputs['bad.log'] or info['assembler'] != NAMES
            or sha(tp.checked('runtime.in', outputs['runtime.in'])) != info['runtime_input']):
        raise ValueError('Changed assembler evidence')
    records = {}
    for i, test in enumerate(TESTS):
        name = 'test%d.o' % (i + offset)
        records[NAMES[i]] = inspect(name, outputs[name], test)
    return dict(helper=helper, objects=records)
