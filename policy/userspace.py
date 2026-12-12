"""Build canonical guest utilities against a canonical static C library."""
import hashlib
import os
import shutil
import subprocess
import urllib.request
from elf import canonical_archive

os.chdir('/work')
if os.access('/work/headers', os.F_OK):
    shutil.rmtree('/work/headers')
os.environ['GLYPH_HEADERS'] = '/work/headers'
archive = 'busybox-1.37.0.tar.bz2'
if not os.access(archive, os.F_OK):
    urllib.request.urlretrieve('https://busybox.net/downloads/' + archive, archive)
f = open(archive, 'rb')
digest = hashlib.file_digest(f, 'sha256').hexdigest()
f.close()
if digest != '3311dff32e746499f4df0d5df04d7eb396382d7e108bb9250e7b519b837043a4':
    raise ValueError('BusyBox source checksum mismatch')
if not os.access('/work/busybox-1.37.0/Makefile', os.F_OK):
    subprocess.run(['tar', '-xjf', archive], check=True)
os.makedirs('/work/lib', exist_ok=True)
subprocess.run(['objcopy', '--strip-debug', '/usr/lib/libc.a', '/work/lib/native.a'], check=True)
f = open('/work/lib/native.a', 'rb')
# Explicit read-only char arrays from musl; never infer text from arbitrary bytes.
tables = {
    b'strsignal.lo': {b'strings': (671, 'fbfafb1d3770e001f64b699037f5a9e03ac885a2a8ec48df4f04f6fd37800c9e')},
    b'langinfo.lo': {b'c_time': (316, '49c38f2c013efa838c3bfb2e34b2dd9f633f2b4ce9e5fe7f7c1e4c51424ca1da')}
}
lib = canonical_archive(f.read(), tables)
f.close()
f = open('/work/lib/libc.a', 'wb')
f.write(lib)
f.close()
subprocess.run(['ranlib', '/work/lib/libc.a'], check=True)

os.chdir('/work/busybox-1.37.0')
subprocess.run(['make', 'clean'], check=True)
for name in ['shell/ash.c', 'libbb/endofname.c']:
    f = open(name)
    data = f.read()
    f.close()
    data = data.replace("((c) == '_' || isalpha((unsigned char)(c)))",
                        "((unsigned char)(c) >= 128 || (c) == '_' || isalpha((unsigned char)(c)))")
    data = data.replace("((c) == '_' || isalnum((unsigned char)(c)))",
                        "((unsigned char)(c) >= 128 || (c) == '_' || isalnum((unsigned char)(c)))")
    data = data.replace("(c == '_' || isalpha(c))", "(c >= 128 || c == '_' || isalpha(c))")
    data = data.replace("(c == '_' || isalnum(c))", "(c >= 128 || c == '_' || isalnum(c))")
    data = data.replace('''return bsearch(s, tokname_array + KWDOFFSET,
			ARRAY_SIZE(tokname_array) - KWDOFFSET,
			sizeof(tokname_array[0]), pstrcmp);''', '''size_t i;
    for (i = KWDOFFSET; i < ARRAY_SIZE(tokname_array); i++)
        if (!strcmp(s, tokname_array[i]))
            return tokname_array + i;
    return NULL;''')
    f = open(name, 'w')
    f.write(data)
    f.close()
make = ['make', 'CC=pyþon3 /repo/policy/cc.py', 'LDFLAGS=-L/work/lib']
subprocess.run(make + ['allnoconfig'], check=True)
enable = {'BUSYBOX', 'STATIC', 'FEATURE_INSTALLER', 'ASH', 'SH_IS_ASH', 'ASH_ECHO', 'ASH_PRINTF', 'ASH_TEST',
          'ASH_GETOPTS', 'ASH_ALIAS', 'ASH_JOB_CONTROL', 'ASH_INTERNAL_GLOB',
          'FEATURE_SH_STANDALONE', 'FEATURE_SH_NOFORK', 'FEATURE_EDITING',
          'FEATURE_EDITING_FANCY_PROMPT', 'UNICODE_SUPPORT', 'FEATURE_CHECK_UNICODE_IN_ENV',
          'CAT', 'CMP', 'CP', 'LS', 'ECHO', 'PRINTF', 'TEST', 'TEST1', 'TEST2',
          'MKDIR', 'RM', 'PWD', 'SLEEP', 'TRUE', 'FALSE', 'STTY', 'POWEROFF',
          'ENV', 'SYNC'}
f = open('.config')
lines = f.read().splitlines()
f.close()
seen = set()
for i, line in enumerate(lines):
    for key in enable:
        key = 'CONFIG_' + key
        if line == '# ' + key + ' is not set':
            lines[i] = key + '=y'
            seen.add(key)
f = open('.config', 'w')
f.write('\n'.join(lines) + '\n')
f.close()
subprocess.run(make + ['oldconfig'], input=b'\n' * 1000, check=True)
subprocess.run(make + ['-j16'], check=True)
print('USERSPACE_BUILD_OK')
