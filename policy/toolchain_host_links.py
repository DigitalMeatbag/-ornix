"""Check static libc function resolution separately from execution."""
from toolchain_as import elf_record
from toolchain_evidence import Image
from toolchain_proof import unique_object, relocations

FUNCTIONS = (
    'times clock kill getrlimit setrlimit popen sysconf strsignal getrusage nl_langinfo '
    'gettimeofday mbstowcs mmap setlocale clearerr_unlocked feof_unlocked ferror_unlocked '
    'fflush_unlocked fgetc_unlocked fgets_unlocked fileno_unlocked fputc_unlocked fputs_unlocked '
    'fread_unlocked fwrite_unlocked getchar_unlocked getc_unlocked putchar_unlocked putc_unlocked '
    'madvise fork vfork').split()
KEYS = ['HAVE_' + name.upper() for name in FUNCTIONS]


def source():
    rows = ['#include <stdio.h>', '#include "probes.h"', 'typedef void (*fn)(void);',
            'fn const bindings[] = {']
    rows.extend('    (fn)&' + name + ',' for name in FUNCTIONS)
    return ('\n'.join(rows) + '\n};\nint main(void) { return 0; }\n').encode()


def steps():
    return [['LINKUNIT', '/usr/bin/gcc -O2 -D_GNU_SOURCE -fno-builtin -fno-pie -c /src/repro/bindings.c'
             ' -o bindings.o 2> links.log', 'bindings.o links.log'],
            ['LINKPROBE', '/usr/bin/gcc -static -no-pie bindings.o -o bindings 2>> links.log',
             'bindings links.log']]


def slots(obj, table):
    size = 8 * len(FUNCTIONS)
    rows = {}
    if table['size'] != size or obj.payload(table) != bytes(size):
        raise ValueError('Changed binding table')
    for row in relocations(obj, table['section']):
        pos = row['offset'] - table['value']
        if not 0 <= pos < size:
            continue
        sym = row['symbol']
        if (pos % 8 or pos in rows or row['type'] != 1 or row['addend'] or sym['section']
                or sym['name'] != FUNCTIONS[pos // 8]):
            raise ValueError('Changed function reference')
        rows[pos] = sym['name']
    if len(rows) != len(FUNCTIONS):
        raise ValueError('Incomplete function reference table')
    return rows


def audit(outputs):
    obj = Image(outputs['bindings.o'])
    linked = Image(outputs['bindings'])
    rows = slots(obj, unique_object(obj, 'bindings'))
    table = unique_object(linked, 'bindings')
    payload = linked.payload(table)
    if (len(payload) != 8 * len(rows) or relocations(linked, table['section']) or
            linked.sections[table['section']][2] != 2 or outputs['links.log']):
        raise ValueError('Unexpected linked function table')
    addresses = {}
    for pos, name in rows.items():
        sym, = [v for v in linked.symbols if v['name'] == name and v['section'] and v['info'] & 15 == 2]
        address = int.from_bytes(payload[pos:pos+8], 'little')
        if (not address or address != sym['value'] or not linked.sections[sym['section']][2] & 4):
            raise ValueError('Mismatched linked function')
        addresses[name] = address
    records = [elf_record(k, outputs[k], kind, required, []) for k, kind, required in
               [('bindings.o', 1, ['bindings']), ('bindings', 2, ['bindings', 'main'] + FUNCTIONS)]]
    if not all(v['passed'] for v in records):
        raise ValueError('Unverified link probe ELF')
    return dict(artifacts=records, addresses=addresses)


def retain_object():
    return [['PROBEUNIT', '/usr/bin/gcc -D_GNU_SOURCE -fno-builtin -O2 -static -no-pie -MD -MT probe'
             ' -MF probe.d -c /src/repro/probe.c -o probe.o 2> probe.log', 'probe.o probe.d probe.log'],
            ['PROBEBUILD', '/usr/bin/gcc -static -no-pie probe.o -o probe 2>> probe.log', 'probe probe.log']]


def pointer_proof(outputs, header, image):
    from toolchain_as import sha
    from toolchain_audit import data_candidates
    from toolchain_join_proofs import pointer
    data, obj = outputs['probe'], outputs['probe.o']
    record = elf_record('probe.o', obj, 1, ['probes', 'main'], [])
    if not record['passed'] or sha(header) != '05a704386a28427de6d4e970cdf133eedb358e058c3a0f351db2926957504a39':
        raise ValueError('Changed probe declaration or object')
    candidate, = data_candidates(data)
    if candidate['file_offset'] != 28880 or candidate['objects'] != ['probes']:
        raise ValueError('Unexpected configuration pointer')
    spec = ('4d09d45fb1c2da6cd1c74fc71e08f92941fdb756a5a31d29d0bb89db696da18a',
            '5a6dc5f5177847c229e52a3c65ffadc88e64416cd84c90fb3d5372417dbca900', 'probe.o', 'probes', 'probes.h',
            'static const struct { const char *name; size_t value; } probes[] = {',
            16, 130, ('name',), 130, 121, 0, 'HAVE_FREAD_UNLOCKED')
    proof = pointer(spec, data, obj, {'probes.h': header}, image, candidate,
                    archive_name='seed-initramfs.gz', prefix='src/repro/')
    return dict(object=record, proofs=[proof])
