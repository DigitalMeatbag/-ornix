"""Record exact external compiler dependencies and explicitly missing seed parts."""
import json
import os
import subprocess
from toolchain_sources import digest
from toolchain_generator import write
from glyph import normalize


def main():
    attempt = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    root = attempt['attempt_directory']
    files = [root + '/libs/' + v for v in ['libstdc++.a', 'libgcc.a', 'libgcc_eh.a']]
    files += [root + '/build/' + v for v in [
        'libcpp/libcpp.a', 'build-x86_64-pc-linux-musl/libcpp/libcpp.a',
        'libiberty/libiberty.a', 'build-x86_64-pc-linux-musl/libiberty/libiberty.a',
        'libdecnumber/libdecnumber.a', 'libbacktrace/.libs/libbacktrace.a',
        'zlib/libz.a', 'gmp/.libs/libgmp.a', 'mpfr/src/.libs/libmpfr.a',
        'mpc/src/.libs/libmpc.a', 'gcc/libbackend.a', 'gcc/libcommon.a', 'gcc/libcommon-target.a']]
    files += ['/seed/lib/libc.a', '/usr/lib/crt1.o', '/usr/lib/crti.o', '/usr/lib/crtn.o']
    for name in ['crtbeginT.o', 'crtend.o', 'libm.a']:
        files.append(subprocess.check_output(['g++', '-print-file-name=' + name]).decode().strip())
    dependencies = [dict(name=v, sha256=digest(v), role='external link input; data acceptance pending') for v in files]
    headers = []
    for base, dirs, names in os.walk('/seed/rootfs/usr/include'):
        for name in names:
            file = base + '/' + name
            if os.lstat(file).st_mode & 0o170000 != 0o100000:
                continue
            headers.append(dict(name=file[len('/seed/rootfs/'):], sha256=digest(file)))
    report = dict(kind='externally produced seed infrastructure inventory', seed_complete=False,
                  accepted_guest_tool=False, native_reproduction=False,
                  dependencies=dependencies, candidate_inherited_C_headers=headers,
                  missing_or_unaccepted=[
                      'GCC native input enforcement and negative tests',
                      'GCC declared debug text and actual data acceptance',
                      'Inherited library data acceptance; 155 retained candidates',
                      'Installed canonical GCC builtin and C++ target header set',
                      'GCC 9 target compiler-support and C++ runtime libraries',
                      'Complete C/C++ startup, runtime and libc linking verification',
                      'Fresh offline completed-seed reproduction',
                      'Isolated GCC guest packaging, execution, transport and shutdown proof'])
    write('/out/toolchain/seed-dependencies.json', normalize(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    print('EXTERNAL_LINK_INPUTS=' + str(len(dependencies)) + '; C_HEADER_CANDIDATES=' + str(len(headers)) + '; SEED_INCOMPLETE')


if __name__ == '__main__':
    main()
