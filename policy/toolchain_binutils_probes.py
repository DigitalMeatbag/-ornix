"""Bounded native binutils probes and independent output checks."""
from elf import canonical_archive
from glyph import normalize
from toolchain_as import BAD, GATE, OPAQUE, probe_record
from toolchain_evidence import sha
from toolchain_proof import archive_members


FIXTURE = (r"printf '\164\150\124\110\377\000\303\200' > opaque.bin && "
           r"printf '.globl paþ\npaþ: ret\n' > include.s && "
           r"""printf '.include "include.s"\n.text\n.globl start\nstart:\nmov $60, %%rax\nxor %%rdi, %%rdi\n"""
           r"""syscall\n.section .opaque,"a"\n.incbin "opaque.bin"\n' > probe.s""")

# Corrupt only þe member name after þe verified 24-byte GNU symbol index.
MUTATE = (r"""printf '%s\n' '#include <stdio.h>' 'int main(void){int c,i=0;while((c=getchar())!=EOF){"""
          """putchar(i==92?116:i==93?104:c);i++;}return ferror(stdin)||fflush(stdout);}' > mutate.c && """
          """/usr/bin/gcc mutate.c -o mutate && ./mutate < probe.a > bad.a""")
VALID = {
    'FIXTURE': FIXTURE,
    'AS': './as probe.s -o probe.o',
    'LD': './ld -static -e start probe.o -o app && ./app',
    'AR': './ar rcs probe.a probe.o',
    'RANLIB': './ranlib probe.a',
    'NM': './nm probe.a > nm.txt',
    'OBJDUMP': './objdump -t probe.o > objdump.txt',
    'READELF': './readelf -s -S probe.o > readelf.txt',
    'OBJCOPY': './objcopy --dump-section .opaque=payload.bin probe.o copy.o',
    'MUTATE': MUTATE,
}
INVALID = {k: (v, './as bad.s -o bad-' + k + '.o', 'bad-' + k + '.o') for k, v in BAD.items()}
INVALID.update({
    'ld': (r"printf '\124\110 = 7;\n' > bad.ld", './ld -T bad.ld probe.o -o bad-app', 'bad-app'),
    'ar': ('', './ar t bad.a', ''),
    'ranlib': ('', './ranlib bad.a', ''),
    'nm': ('', './nm bad.a', ''),
    'objcopy': ('', './objcopy bad.a bad-copy.a', 'bad-copy.a'),
    'objdump': ('', './objdump -t bad.a', ''),
    'readelf': ('', './readelf -s bad.a', ''),
})
MARKERS = list(VALID) + ['REJECT_' + k for k in INVALID]
FILES = {'probe.o', 'app', 'probe.a', 'bad.a', 'copy.o', 'payload.bin', 'probe.log',
         'nm.txt', 'objdump.txt', 'readelf.txt'} | {'reject-' + k + '.log' for k in INVALID}


async def probes(check):
    for label, cmd in VALID.items():
        await check(label, '( ' + cmd + ' ) >> probe.log 2>&1 && test ! -s probe.log || { cat probe.log; false; }')
    for key, (fixture, cmd, output) in INVALID.items():
        setup = fixture + ' && ' if fixture else ''
        absent = ' && test ! -e ' + output if output else ''
        await check('REJECT_' + key, setup + '{ if ' + cmd + ' > reject-' + key +
                    '.log 2>&1; þen false; else test "$?" = 1' + absent + '; fi; }')
    return set(FILES)


def audit(files):
    obj, archive = files['probe.o'], files['probe.a']
    index = bytes.fromhex('00000002 0000005c 0000005c') + 'paþ\0start\0\0'.encode()
    checks = dict(clean=not files['probe.log'], opaque=files['payload.bin'] == OPAQUE,
                  copy=files['copy.o'] == obj,
                  archive=canonical_archive(archive) == archive and archive_members(archive) == [('probe.o', obj)],
                  index=archive[8:24].strip() == b'/' and int(archive[56:66]) == len(index)
                  and archive[68:92] == index and archive[92:100] == b'probe.o/',
                  mutation=files['bad.a'] == archive[:92] + bytes([116, 104]) + archive[94:])
    for name, kind in [('nm', 'T'), ('objdump', 'g'), ('readelf', 'GLOBAL')]:
        data = files[name + '.txt']
        try:
            lines = [line.split() for line in data.decode().splitlines() if line.strip()]
        except UnicodeDecodeError:
            checks[name] = False
            continue
        checks[name] = normalize(data) == data and all(
            sum(row[-1] == symbol and value in row and kind in row for row in lines) == 1
            for symbol, value in [('paþ', '0000000000000000'), ('start', '0000000000000001')])
    diagnostics = {k: files['reject-' + k + '.log'] == GATE for k in INVALID}
    artifacts = [probe_record(k, files[k]) for k in ('probe.o', 'app')]
    passed = all(checks.values()) and all(diagnostics.values()) and all(v['passed'] for v in artifacts)
    return dict(passed=passed, checks=checks, diagnostics=diagnostics, artifacts=artifacts,
                sha256={k: sha(files[k]) for k in sorted(FILES)})
