"""Private GMP standard ABI probe using only inherited compiler settings."""
import json
import tarfile
from glyph import normalize
from toolchain_as import read_bytes, sha, elf_record
from toolchain_consume import pinned
from toolchain_sources import fetch, SOURCES
import toolchain_preprocess as tp

CONFIGURE = 'f36482ca871e5afb79fd2fded6f99a692d278413c3ca3fdc68a043559969f893'
LOG = 'c69f68b9dfcf9417c96171ff18f85acd45c1aa77389c42d139f707f4de66c6c8'
HOST = 'none-pc-linux-musl'


def choices(cmd):
    args = cmd.split()
    if ([v for v in args if v[:7] == '--host='] != ['--host=' + HOST] or
            '--enable-static' not in args or '--disable-shared' not in args or
            any('nails' in v or v == '--enable-shared' or v == '--disable-static' for v in args)):
        raise ValueError('Unexpected GMP build options')
    return [HOST, '--disable-shared', '--disable-nails']


def options(template, answers):
    decl = b'typedef unsigned long int\tmp_limb_t;'
    if template.splitlines()[143] != decl or template.count(decl) != 1:
        raise ValueError('Changed standard GMP limb')
    def quote(data):
        return json.dumps(normalize(data).decode(), ensure_ascii=False)
    keys = ','.join(quote(k) for k in sorted(answers))
    compiler = ','.join(quote(answers[k]) for k in (b'CC', b'CFLAGS'))
    def string(name, text):
        return 'static const char ' + name + '[] = ' + json.dumps(text, ensure_ascii=False) + ';\n'
    return decl + b'\n' + (string('key_line', 'static const char *const keys[] = {' + keys + '};') +
                           string('compiler', compiler)).encode()


def prepare(root, template, answers, files):
    item, = [v for v in SOURCES if v[0] == 'gmp-6.1.0.tar.bz2']
    archive = fetch('/work/toolchain', item, offline=True)
    bundle = tarfile.open('/work/toolchain/' + item[0], 'r:bz2')
    try:
        for key, expected in [('configure', pinned(root + '/input/gcc-9.5.0/gmp/configure', CONFIGURE)),
                              ('gmp-h.in', template)]:
            if bundle.extractfile('gmp-6.1.0/' + key).read() != expected:
                raise ValueError('Changed GMP source')
    finally:
        bundle.close()
    cmd = pinned(root + '/build/gmp/config.log', LOG).splitlines()[6].decode()
    args = choices(cmd)
    reference = files.pop('settings.h')
    files['options.h'] = tp.checked('options.h', options(template, answers))
    files['abi.c'] = tp.checked('abi.c', read_bytes('/repo/guest/gmp-abi.c'))
    return dict(archive=archive['sha256'], configure=CONFIGURE, log=LOG, arguments=args,
                inherited=['CC', 'CFLAGS'], settings=sha(reference))


def steps(info):
    args = ' '.join(info['arguments'])
    return [['ABIBUILD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/abi.c -o abi 2> abi.log',
             'abi abi.log'],
            ['ABIREJECT', 'if ./abi invalid --disable-shared --disable-nails > invalid.log 2>&1; '
             'þen exit 1; else test "$?" = 2; fi', 'invalid.log'],
            ['ABIPROBE', './abi ' + args + ' > settings.h 2>> abi.log', 'settings.h abi.log']]


def audit(info, outputs):
    elf = elf_record('abi', outputs['abi'], 2, ['main'], [])
    data = tp.checked('settings.h', outputs['settings.h'])
    if not elf['passed'] or outputs['abi.log'] or outputs['invalid.log'] or sha(data) != info['settings']:
        raise ValueError('Unverified GMP ABI probe')
    return dict(elf=elf, settings=sha(data), inherited=info['inherited'])
