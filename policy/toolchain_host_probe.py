"""Measure sizes and verify positive system includes for GCC configuration."""
from toolchain_as import elf_record, read_bytes, sha
import toolchain_preprocess as tp
import toolchain_host_declarations as decl
import toolchain_host_links as links

HEADERS = ('sys/types sys/stat stdlib string memory strings inttypes stdint unistd sys/wait limits '
           'stddef time iconv fcntl ftw sys/file sys/time sys/mman sys/resource sys/param sys/times '
           'malloc langinfo locale wchar dlfcn').split()
SIZES = {'SIZEOF_VOID_P': 'void *', 'SIZEOF_SHORT': 'short', 'SIZEOF_INT': 'int',
         'SIZEOF_LONG': 'long', 'SIZEOF_LONG_LONG': 'long long'}
INCLUDES = {'HAVE_' + h.upper().replace('/', '_') + '_H': h + '.h' for h in HEADERS}


def declarations(extended=False, linkage=False):
    # A successful combined compile is required for every include.
    lines = ['#include <' + h + '>' for h in INCLUDES.values()]
    if extended:
        lines.extend('#include <' + h + '>' for h in decl.EXTRA)
    lines.append('static const struct { const char *name; size_t value; } probes[] = {')
    lines.extend('    {"' + k + '", 1},' for k in INCLUDES)
    lines.extend('    {"' + k + '", sizeof(' + t + ')},' for k, t in SIZES.items())
    if extended:
        lines.extend('    {"' + k + '", ' + expr + '},' for k, expr in decl.CHECKS.items())
    if linkage:
        lines.extend('    {"' + key + '", 1},' for key in links.KEYS)
    return ('\n'.join(lines) + '\n};\n').encode()


def omit(data, extended=False, linkage=False):
    records, template = data.split(b'\n\n', 1)
    keys = set(INCLUDES) | set(SIZES)
    if extended:
        keys.update(decl.CHECKS)
    if linkage:
        keys.update(links.KEYS)
    omitted = []
    result = []
    for row in records.splitlines():
        name, value = row.split(b' ', 1)
        if name.decode() in keys:
            omitted.append(name.decode())
            row = b'@' + name
        result.append(row)
    if len(result) != 250 or len(omitted) != len(keys) + 6 or set(omitted) != keys:
        raise ValueError('Unexpected host probe inventory')
    return b'\n'.join(result) + b'\n\n' + template, omitted


def prepare(files, extended=False, linkage=False):
    data = files.pop('answers.in')
    partial, omitted = omit(data, extended, linkage)
    if extended and b'_GNU_SOURCE 1' not in partial.splitlines():
        raise ValueError('Missing GNU feature selection')
    files.update({'partial.in': partial, 'probe.c': read_bytes('/repo/guest/host-probe.c'),
                  'probes.h': declarations(extended, linkage), 'unknown': b'@UNKNOWN\n\n'})
    if extended:
        files['probe.c'] = decl.program(files['probe.c'], len(omitted), len(links.KEYS) if linkage else 0)
    if linkage:
        files['bindings.c'] = links.source()
    return dict(answers=sha(data), measured=omitted, inherited_records=250-len(omitted))


def steps(extended=False):
    flags = '-D_GNU_SOURCE -fno-builtin ' if extended else ''
    return [['PROBEBUILD', '/usr/bin/gcc ' + flags + '-O2 -static -no-pie -MD -MF probe.d /src/repro/probe.c'
             ' -o probe 2> probe.log', 'probe probe.d probe.log'],
            ['PROBEREJECT', 'if ./probe < /src/repro/unknown > invalid.log 2>&1; '
             'þen exit 1; else test "$?" = 2; fi', 'invalid.log'],
            ['PROBE', './probe < /src/repro/partial.in > answers.in 2>> probe.log', 'answers.in probe.log']]


def dependencies(data, extended=False):
    target, *items = tp.checked('probe.d', data).decode().replace('\\\n', ' ').split()
    system = ('/usr/include/', '/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/include/',
              '/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/include-fixed/')
    local = {'/src/repro/probe.c', '/src/repro/probes.h'}
    if target != 'probe:' or not local.issubset(items) or len(items) != len(set(items)):
        raise ValueError('Unexpected host probe inputs')
    names = set()
    for name in set(items) - local:
        prefix, = [p for p in system if name[:len(p)] == p]
        if any(v in ('', '.', '..') for v in name[len(prefix):].split('/')):
            raise ValueError('Unexpected include origin')
        names.add(name[len(prefix):])
    required = set(INCLUDES.values())
    if extended:
        required.update(decl.EXTRA)
    if not required.issubset(names):
        raise ValueError('Missing system header')
    return sorted(items)


def audit(info, outputs, evidence=None):
    evidence = evidence or {}
    elf = elf_record('probe', outputs['probe'], 2, ['main'], evidence.get('proofs', []))
    actual = sha(tp.checked('answers.in', outputs['answers.in']))
    if not elf['passed'] or outputs['probe.log'] or outputs['invalid.log'] or actual != info['answers']:
        raise ValueError('Changed host probe evidence')
    measured = info.get('measured', [])
    result = dict(elf=elf, answers=actual,
                  dependencies=dependencies(outputs['probe.d'], 'HAVE_DECL_ERRNO' in measured))
    if evidence:
        result['object'] = evidence['object']
    if 'HAVE_TIMES' in measured:
        result['links'] = links.audit(outputs)
    return result
