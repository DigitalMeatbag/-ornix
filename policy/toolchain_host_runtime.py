"""Require actual native execution for six GCC runtime answers."""
from toolchain_as import elf_record, read_bytes, sha
from toolchain_consume import manifest, pinned
import toolchain_preprocess as tp

INDEX = '88dfe546394bce707e19c5821882f962945648a0536a07d5c989c602a0c8245a'
FILE = 'autohost-254-111/inputs/partial.in'
NAMES = ['HAVE_' + k for k in ('WORKING_MBSTOWCS', 'MMAP_FILE', 'MMAP_DEV_ZERO',
                                'MMAP_ANON', 'WORKING_VFORK', 'WORKING_FORK')]


def omit(data):
    answers, template = data.split(b'\n\n', 1)
    result = []
    seen = []
    for row in answers.splitlines():
        key = row.split(b' ', 1)[0].decode()
        if key in NAMES:
            seen.append(key)
            row = b'!' + key.encode()
        result.append(row)
    if seen != NAMES:
        raise ValueError('Changed native runtime probes')
    return b'\n'.join(result) + b'\n\n' + template


def prepare(base, files, info):
    pins = manifest(base, 'continuation-68.json', INDEX)['sha256']
    data = files.pop('partial.in')
    if data != pinned(base + '/' + FILE, pins[FILE]) or info['inherited_records'] != 114:
        raise ValueError('Changed host configuration baseline')
    files['runtime.in'] = omit(data)
    files['runtime.c'] = read_bytes('/repo/guest/host-runtime.c')
    files['invalid.in'] = b'!UNKNOWN\n\n'
    info.update(runtime=NAMES, prior=INDEX, partial=sha(data), inherited_records=108)


def steps():
    return [['RUNBUILD', '/usr/bin/gcc -O2 -static -no-pie -fno-builtin /src/repro/runtime.c'
             ' -o runtime 2> runtime.log', 'runtime runtime.log'],
            ['RUNTEST', './runtime < /src/repro/runtime.in > partial.in 2>> runtime.log', 'partial.in runtime.log'],
            ['RUNREJECT', 'if ./runtime < /src/repro/invalid.in > rejected.log 2>&1; '
             'þen exit 1; else test "$?" = 2; fi', 'rejected.log']]


def audit(info, outputs):
    required = ['main', 'fork', 'vfork', 'mbstowcs', 'mmap', 'munmap', 'waitpid']
    record = elf_record('runtime', outputs['runtime'], 2, required, [])
    actual = sha(tp.checked('partial.in', outputs['partial.in']))
    if (not record['passed'] or outputs['runtime.log'] or outputs['rejected.log']
            or actual != info['partial'] or info['runtime'] != NAMES):
        raise ValueError('Unverified native runtime results')
    return dict(program=record, partial=actual, answers=NAMES)
