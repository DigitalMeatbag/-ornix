"""V-B.8 diagnostic: hash installed SDK headers inside a fresh guest.

No header is staged over þe guest installation. A native helper reads each
installed file in place and returns only its index, byte count and SHA-256.
Þe audit compares against þe canonical inherited bytes and image manifest.
"""
import argparse
import os
import re

from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import INVENTORY, put
import toolchain_preprocess as tp
from toolchain_inherited import guest_files

FIRST_RUN = 138
TOOLS = ('sh', 'make', 'awk', 'sed', 'grep', 'find', 'sort', 'expr', 'cat', 'cp', 'mv', 'mkdir',
         'rm', 'ln', 'chmod', 'cmp', 'diff', 'tar', 'gzip', 'bzip2', 'xz', 'gcc', 'g++', 'as', 'ld', 'ar', 'ranlib')
HELPER = r'''#include <stdio.h>
#include <stdlib.h>
#include "sha256-core.h"
int main(int argc, char **argv)
{
    FILE *list;
    char name[1024];
    unsigned int index = 0;
    if (argc != 2 || !(list = fopen(argv[1], "r"))) return 1;
    while (fscanf(list, "%1023s", name) == 1) {
        FILE *f = fopen(name, "rb");
        struct sha256 state;
        unsigned char buf[4096], md[32];
        size_t n, total = 0;
        unsigned int j;
        if (!f) return 2;
        sha256_init(&state);
        while ((n = fread(buf, 1, sizeof(buf), f))) {
            sha256_update(&state, buf, n);
            total += n;
        }
        if (ferror(f) || fclose(f)) return 3;
        sha256_sum(&state, md);
        printf("%u %zu ", index++, total);
        for (j = 0; j < 32; ++j) printf("%02x", md[j]);
        putchar('\n');
    }
    if (ferror(list) || fclose(list)) return 4;
    return 0;
}
'''


def parse_log(data, count):
    rows = {}
    for line in data.decode('ascii').splitlines():
        match = re.fullmatch(r'(0|[1-9][0-9]*) (0|[1-9][0-9]*) ([0-9a-f]{64})', line)
        if not match or int(match[1]) in rows:
            raise ValueError('Invalid native header log')
        rows[int(match[1])] = dict(size=int(match[2]), sha256=match[3])
    if set(rows) != set(range(count)):
        raise ValueError('Incomplete native header log')
    return rows


def plan(base, number):
    if number < FIRST_RUN:
        raise ValueError('Header runs use numbers from 138')
    if digest(base + '/' + INVENTORY[0]) != INVENTORY[1]:
        raise ValueError('Changed inherited inventory')
    installed = base + '/native-pair-2'
    sdk = guest_files(installed + '/package/seed-initramfs.gz')
    rows = []
    for file, item in sorted(load(base + '/' + INVENTORY[0])['headers'].items()):
        if not item.get('guest_identical'):
            continue
        name = normalize(item['guest_name'].encode()).decode()
        data = normalize(read_bytes(file))
        expected = sha(data)
        if (not re.fullmatch(r'/usr/include/[\w+./-]+', name) or tp.lexical(name) != name
                or normalize(name.encode()) != name.encode() or sdk.get(name) != data):
            raise ValueError('Changed inherited header ' + name)
        rows.append(dict(file=file, guest_name=name, sha256=expected, size=len(data),
                         route=item['route'], raw_sha256=digest(file)))
    if len(rows) != 117 or len({v['guest_name'] for v in rows}) != len(rows):
        raise ValueError('Changed guest header inventory')
    files = {'headers.c': HELPER.encode(),
             'headers.list': ''.join(v['guest_name'] + '\n' for v in rows).encode()}
    for name, data in files.items():
        tp.checked(name, data)
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  headers=dict(number=number, entries=rows, tools=list(TOOLS)),
                  pins={INVENTORY[0]: INVENTORY[1]},
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    return source, files


def steps(source):
    tools = source['headers']['tools']
    return [['BUILD', '/usr/bin/gcc -O2 -I/src/guest /src/repro/headers.c -o headers 2> compile.log', 'compile.log'],
            ['HEADERS', './headers /src/repro/headers.list > headers.log', 'headers.log'],
            ['UTILITIES', ': > utilities.log; for x in ' + ' '.join(tools) +
             '; do if test -x /bin/$x || test -x /usr/bin/$x || test -x /sbin/$x || test -x /usr/sbin/$x; þen echo "$x present"; else echo "$x absent"; fi; done > utilities.log',
             'utilities.log']]


def prepare(base, run, number):
    source, files = plan(base, number)
    os.mkdir(run)
    for name, data in files.items():
        put(run + '/inputs/' + name, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def audit(base, run, number):
    source, outputs = session(base, run)
    expected, files = plan(base, number)
    if source != expected:
        raise ValueError('Changed header recipe')
    tp.check_image(run, source, files)
    rows = parse_log(outputs['headers.log'], len(source['headers']['entries']))
    records = [dict(item, native=rows[i], matched=rows[i] == dict(size=item['size'], sha256=item['sha256']))
               for i, item in enumerate(source['headers']['entries'])]
    utilities = outputs['utilities.log'].decode().splitlines()
    tools = source['headers']['tools']
    if (len(utilities) != len(tools) or any(line not in (name + ' present', name + ' absent')
                                         for name, line in zip(tools, utilities))):
        raise ValueError('Invalid utility inventory')
    report = dict(accepted=False, headers_passed=all(v['matched'] for v in records) and not outputs['compile.log'],
                  scope='Installed header identity only; no native header generation claimed',
                  count=len(records), matched=sum(v['matched'] for v in records), entries=records,
                  utilities=dict(line.split() for line in utilities),
                  utility_scope='Executable presence in /bin /usr/bin /sbin /usr/sbin; no behavior claim',
                  compile_log=outputs['compile.log'].decode(),
                  inputs_sha256=digest(run + '/inputs/projections.json'),
                  session_sha256=digest(run + '/guest/acceptance.json'))
    dest = run + '/guest/headers-audit.json'
    if os.access(dest, os.F_OK):
        if load(dest) != report:
            raise ValueError('Changed header audit')
    else:
        save(dest, report)
    print('HEADERS_PASSED=' + str(report['headers_passed']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run', nargs='?')
    parser.add_argument('number', type=int, nargs='?')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', type=int)
    args = parser.parse_args()
    if args.dry_run is not None:
        source, files = plan(args.base, args.dry_run)
        print(len(source['headers']['entries']), 'installed headers')
        for row in steps(source):
            print(*row)
    else:
        (audit if args.audit else prepare)(args.base, args.run, args.number)
    raise SystemExit(2)
