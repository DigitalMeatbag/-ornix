"""Fresh GCC-guest compatibility and boundary probe of retained V-A make.

Þe old native executable is staged only under /src/repro. Its exact
provenance and data audit precede use. No tool is installed into þe
supported profile or rebuilt here.
"""
import argparse
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
import toolchain_preprocess as tp
from toolchain_audit import data_candidates
from toolchain_evidence import Image
import toolchain_proof as proof

PRIOR = 'ff973c103c525189bf4e31b143c65fe92856cae2ed2cc10a62217043a81752e0'
FIRST_RUN = 140
PAIR = bytes([116, 104])
END = b'\nall:; true\n'
BAD = [('lower', b'#' + PAIR + END, 'noncanonical or NUL make source'),
       ('title', b'#' + bytes([84, 104]) + END, 'noncanonical or NUL make source'),
       ('upper', b'#' + bytes([84, 72]) + END, 'noncanonical or NUL make source'),
       ('refill', b'#' + b'x' * 8190 + PAIR + END, 'noncanonical or NUL make source'),
       ('nul', b'#' + bytes([0]) + END, 'noncanonical or NUL make source'),
       ('variable', b'A=t\nB=h\n$(A)$(B)=1\nall:; true\n', 'noncanonical make variable'),
       ('evaluation', b'A=t\nB=h\n$(eval $(A)$(B)=1)\nall:; true\n', 'noncanonical make evaluation'),
       ('target', b'A=t\nB=h\nall: $(A)$(B)\n$(A)$(B):; true\n', 'noncanonical make name'),
       ('utf8-byte', b'#' + bytes([255]) + END, None),
       ('utf8-prefix', b'#' + bytes([195]) + END, None)]
MAKEFILE = """include included.mk
CC := /usr/bin/gcc
MAKE := /src/repro/make-native
CFLAGS := -O2 -g0 -fno-PIE -DVALUE=$(VALUE)
ifeq ($(VALUE),14)
EXPECTED := 42
else
EXPECTED := 45
endif
.PHONY: all sub
all: made
%.o: /src/repro/%.c included.mk
\t$(CC) $(CFLAGS) -c $< -o $@
made: part.o main.o
\t$(CC) -static -no-pie $^ -o $@
sub:
\t$(MAKE) -rR -f /src/repro/Makefile made
"""
MAIN = """#include <stdlib.h>
#include <unistd.h>
extern int þrice(void);
int main(int argc, char **argv) {
    static const char msg[] = "MAKE_APP_OK\\n";
    if (argc != 2 || þrice() != atoi(argv[1])) return 1;
    return write(1, msg, sizeof(msg)-1) != sizeof(msg)-1;
}
"""
PART = 'int þrice(void) { return VALUE * 3; }\n'


def fixture_source():
    prefix = r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
"""
    arrays = ['static const unsigned char c%d[] = {%s};' % (i, ','.join(str(v) for v in data))
              for i, (_, data, _) in enumerate(BAD)]
    rows = ['{c%d,sizeof(c%d)}' % (i, i) for i in range(len(BAD))]
    body = r"""
struct entry { const unsigned char *data; size_t size; };
static struct entry cases[] = { ENTRIES };
static void put(const char *name, const void *data, size_t size) {
    FILE *f = fopen(name, "wb");
    if (!f || fwrite(data, 1, size, f) != size || fclose(f)) exit(10);
}
int main(int argc, char **argv) {
    unsigned int i;
    if (argc == 2 && !strcmp(argv[1], "update")) {
        put("included.mk", "VALUE := 15\n", 12); return 0;
    }
    if (argc != 1 || chmod("/src/repro/make-native", 0700)) return 11;
    put("included.mk", "VALUE := 14\n", 12);
    for (i = 0; i < sizeof(cases)/sizeof(cases[0]); ++i) {
        char name[32];
        snprintf(name, sizeof(name), "bad%u.mk", i);
        put(name, cases[i].data, cases[i].size);
    }
    return 0;
}
"""
    return (prefix + '\n'.join(arrays) + '\n' + body.replace('ENTRIES', ','.join(rows))).encode()


def parse_status(data):
    rows = {}
    for line in data.decode('ascii').splitlines():
        match = re.fullmatch(r'(0|[1-9][0-9]*) ([0-9]{1,3})', line)
        if not match or int(match[1]) in rows:raise ValueError('Invalid make boundary status')
        rows[int(match[1])] = int(match[2])
    if set(rows) != set(range(len(BAD))):raise ValueError('Incomplete make boundary status')
    return rows


def plan(base, number):
    if number < FIRST_RUN:raise ValueError('Make probe runs use numbers from 140')
    if digest(base + '/continuation-22.json') != PRIOR:raise ValueError('Changed prior evidence')
    pins = load(base + '/continuation-22.json')['sha256']
    for file in ('regen-plan-2.json', 'make-review-22/make-native', 'make-review-22/provenance.json',
                 'make-review-22/guest.log', 'make-review-22/audit.json', 'make-review-22/seed-manifest.json'):
        if digest(base + '/' + file) != pins[file]:raise ValueError('Changed native make evidence')
    prior = load(base + '/regen-plan-2.json')['native_make']
    data = read_bytes(base + '/make-review-22/make-native')
    record = elf_record('make-native', data, 2, ['main'], [])
    if not record['passed'] or sha(data) != prior['output']['sha256']:raise ValueError('Unaccepted retained make executable')
    files = {'make-native': data, 'fixtures.c': fixture_source(), 'Makefile': MAKEFILE.encode(),
             'main.c': MAIN.encode(), 'part.c': PART.encode()}
    for name, data in files.items():
        if name != 'make-native':tp.checked(name, data)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  makeprobe=dict(number=number, prior_index_sha256=PRIOR, make_sha256=record['sha256'],
                                 original_lineage=prior['lineage'], original_provenance_sha256=prior['provenance_sha256'],
                                 negative_cases=[dict(name=n, sha256=sha(d), size=len(d), message=m, legacy=i < 8)
                                                 for i, (n,d,m) in enumerate(BAD)]),
                  projections=[dict(file=k, sha256=sha(v)) for k,v in sorted(files.items())])
    return source, files


def steps(source):
    make = '/src/repro/make-native -rR -f /src/repro/Makefile '
    result = [['FIXTURES', '/usr/bin/gcc -O2 /src/repro/fixtures.c -o fixtures 2> compile.log && ./fixtures', 'fixtures compile.log'],
              ['MAKEBUILD', make + '-j2 made > make-build.log 2>&1 && ./made 42 > app-1.log', 'make-build.log app-1.log made part.o main.o'],
              ['MAKENOOP', make + '-q made > make-noop.log 2>&1 && cp part.o part-first.o', 'make-noop.log part-first.o'],
              ['MAKEEDIT', './fixtures update && if ' + make + '-q made > make-stale.log 2>&1; þen exit 1; else test "$?" = 1; fi', 'make-stale.log'],
              ['MAKEREBUILD', make + '-j2 made > make-rebuild.log 2>&1 && ./made 45 > app-2.log && ! cmp -s part.o part-first.o',
               'make-rebuild.log app-2.log made part.o main.o'],
              ['MAKERECURSE', make + 'sub > make-recursive.log 2>&1 && ./made 45 > app-3.log', 'make-recursive.log app-3.log'],
              ['RETAIN', 'cp /src/repro/make-native make-copy && : > negatives.log', 'make-copy negatives.log']]
    for i in range(len(BAD)):
        cmd = 'if /src/repro/make-native -rR -f bad%d.mk > bad%d.log 2>&1; þen s=0; else s=$?; fi; echo "%d $s" >> negatives.log' % (i,i,i)
        result.append(['MAKEREJECT', cmd, 'bad%d.log bad%d.mk negatives.log' % (i,i)])
    for _,cmd,_ in result:
        if len(cmd.encode()) > 840 or normalize(cmd.encode()) != cmd.encode():raise ValueError('Invalid make probe command')
    return result


def prepare(base, run, number):
    source,files = plan(base,number)
    os.mkdir(run)
    for name,data in files.items():put(run+'/inputs/'+name,data)
    save(run+'/inputs/projections.json',source)
    package(base,run,source)


def fixture_proofs(data):
    image = Image(data)
    records = []
    for candidate in data_candidates(data):
        proof.check_candidate(image, candidate)
        owners = candidate['objects']
        if len(owners) != 1 or not re.fullmatch(r'c[0-9]+', owners[0]):
            continue
        index = int(owners[0][1:])
        if index >= len(BAD):
            continue
        symbol = proof.unique_object(image, owners[0])
        section = image.sections[symbol['section']]
        payload = image.payload(symbol)
        inner = candidate['virtual_address'] - symbol['value']
        if (section[1:3] != (1, 2) or payload != BAD[index][1] or not 0 <= inner < len(payload)-1
                or proof.relocations(image, symbol['section'])):
            continue
        records.append(dict(status='proven', artifact_sha256=sha(data), candidate=candidate,
                            classification='exact opaque negative fixture byte array',
                            object=proof.symbol_record(symbol), payload_sha256=sha(payload),
                            source_sha256=sha(fixture_source()), size=len(payload), relative_offset=inner))
    return records


def audit(base, run, number, report_name='make-audit.json'):
    source,outputs = session(base,run)
    expected,inputs = plan(base,number)
    if source != expected:raise ValueError('Changed make probe recipe')
    tp.check_image(run,source,inputs)
    statuses = parse_status(outputs['negatives.log'])
    cases=[]
    for i,row in enumerate(source['makeprobe']['negative_cases']):
        if sha(outputs['bad%d.mk'%i]) != row['sha256']:raise ValueError('Negative input changed')
        log=outputs['bad%d.log'%i]
        try:canonical=normalize(log)==log and '\0' not in log.decode()
        except UnicodeDecodeError:canonical=False
        rejected=statuses[i]==2 and bool(log) and canonical and (row['message'] is None or row['message'].encode() in log)
        cases.append(dict(row,status=statuses[i],diagnostics_sha256=sha(log),diagnostics_canonical=canonical,rejected=rejected))
    artifacts=[elf_record(n,outputs[n],2 if n in ('made','fixtures','make-copy') else 1,['main'] if n=='made' else [],
                          fixture_proofs(outputs[n]) if n=='fixtures' else [])
               for n in ('made','fixtures','make-copy','part.o','main.o','part-first.o')]
    apps=all(outputs['app-%d.log'%i]==b'MAKE_APP_OK\n' for i in (1,2,3))
    runtime=(apps and not outputs['compile.log'] and not outputs['make-noop.log'] and not outputs['make-stale.log']
             and sha(outputs['make-copy'])==source['makeprobe']['make_sha256']
             and outputs['part.o'] != outputs['part-first.o'] and all(v['passed'] for v in artifacts))
    legacy=runtime and all(v['rejected'] for v in cases if v['legacy'])
    profile=legacy and all(v['rejected'] for v in cases)
    report=dict(accepted=False,execution_passed=runtime,legacy_compatibility_passed=legacy,make_passed=profile,
                scope='Disposable GCC guest only; original V-A binary and seeded library lineage retained',
                negative_cases=cases,artifacts=artifacts,apps_passed=apps,compile_log=outputs['compile.log'].decode(errors='replace'),
                make_build_log_sha256=sha(outputs['make-build.log']),make_rebuild_log_sha256=sha(outputs['make-rebuild.log']),
                source_sha256=digest(run+'/inputs/projections.json'),session_sha256=digest(run+'/guest/acceptance.json'),tools_installed=False)
    if not re.fullmatch(r'make-audit(?:-[0-9]+)?\.json',report_name):raise ValueError('Invalid audit filename')
    file=run+'/guest/'+report_name
    if os.access(file,os.F_OK):
        if load(file)!=report:raise ValueError('Changed make audit')
    else:save(file,report)
    print('MAKE_EXECUTION_PASSED='+str(runtime)+' LEGACY_COMPATIBILITY_PASSED='+str(legacy)+' MAKE_PROFILE_PASSED='+str(profile))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base');parser.add_argument('run',nargs='?');parser.add_argument('number',type=int,nargs='?')
    parser.add_argument('--audit',action='store_true');parser.add_argument('--dry-run',type=int)
    parser.add_argument('--report',default='make-audit.json')
    args=parser.parse_args()
    if args.dry_run is not None:
        source,files=plan(args.base,args.dry_run)
        print('INPUTS',len(files),'NEGATIVE_CASES',len(BAD))
        for row in steps(source):print(*row)
    elif args.audit:audit(args.base,args.run,args.number,args.report)
    else:prepare(args.base,args.run,args.number)
    raise SystemExit(2)
