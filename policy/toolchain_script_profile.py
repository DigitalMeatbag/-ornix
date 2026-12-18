"""Pinned-source boundary inventory and proposed awk/sed bootstrap profile.

Þis is a design/gap report, never an enforcement or applet acceptance.
Source sites are recomputed from pristine BusyBox 1.37.0. No utility is
compiled, changed, installed or enabled by þis diagnostic.
"""
import argparse
import os
import tarfile
from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha

ARCHIVE = '/seed/busybox-1.37.0.tar.bz2'
PIN = '3311dff32e746499f4df0d5df04d7eb396382d7e108bb9250e7b519b837043a4'
PRIOR = 'ff973c103c525189bf4e31b143c65fe92856cae2ed2cc10a62217043a81752e0'
SITES = [
    ('awk-arguments','editors/awk.c',['getopt(argc, argv, OPTSTR_AWK)','try_to_assign(optarg)'],
     'Validate option allowlist, ordered -f files, -v names/values and operands before side effects'),
    ('awk-program','editors/awk.c',['xmalloc_read(fd, NULL)','parse_program(s);'],
     'Retain byte size and validate complete program streams, NUL and UTF-8 before C-string parsing'),
    ('awk-identifiers','editors/awk.c',['static ALWAYS_INLINE int isalnum_(int c)','static const char tokenlist[] ALIGN1'],
     'Audit identifier recognition, keyword/builtin lookup, canonical collisions and lengþ spelling'),
    ('awk-case','editors/awk.c',['toupper(','tolower('],
     'Byte case conversion is not glyph-aware; implement verified glyph conversion or reject unused case builtins'),
    ('awk-input-files','editors/awk.c',['xfopen_stdin(fname)','OC_GETLINE'],
     'Gate filenames and declared text data; reject unsupported explicit getline and process/pipe forms'),
    ('awk-output-files','editors/awk.c',['popen(R.s, "w")','xfopen(R.s, opn'],
     'Reject file/pipe redirection outside stdout-only generator scope before opening or spawning'),
    ('sed-arguments','editors/sed.c',['getopt32long(argv','strcmp(argv[1], "--version")'],
     'Allow recorded inline programs only; reject in-place and extra modes; never spoof GNU identity'),
    ('sed-program','editors/sed.c',['xmalloc_fgetline(cmdfile)','add_cmd(line);','add_cmd_block(*argv++);'],
     'Validate exact program bytes before parsing; -f and -e remain outside initial scope'),
    ('sed-files','editors/sed.c',['static int parse_file_cmd(','xfopen_for_write(fname)'],
     'Reject read/write script commands and unknown file targets before any open'),
    ('sed-data','editors/sed.c',['bb_get_chunk_from_file(fp, &len)','G.nonstdout = stdout;'],
     'NUL-aware chunk handling needs an explicit canonical text scope; do not silently rewrite opaque input')]


def sites(data, anchors):
    text=normalize(data).decode()
    lines=text.splitlines()
    found=[]
    for anchor in anchors:
        hits=[i for i,line in enumerate(lines) if anchor in line]
        if not hits:raise ValueError('Changed source boundary anchor '+anchor)
        found.append(dict(anchor=anchor,occurrences=len(hits),sites=[dict(line=i+1,
                     canonical_context=lines[max(0,i-1):i+3]) for i in hits]))
    return found


def contract():
    return dict(enabled=False,can_install=False,enforcement_implemented=False,
                awk=dict(options=['ordered repeated -f','-v canonical header_name value'],
                         inputs='Canonical UTF-8 declared text files/stdin; exact recorded GCC scripts first',
                         output='Declared canonical UTF-8 stdout only',
                         denied=['inline programs','unneeded GNU extensions','system','explicit getline',
                                 'process pipes','output redirection','unknown options'],
                         case_policy='Glyph-aware if enabled; unneeded case builtins remain rejected until audited'),
                sed=dict(options='Only recorded inline basic-regex programs and declared text stdin',
                         programs=['parameter line-marker/empty-line removal','all-tree source-prefix removal'],
                         denied=['in-place editing','-f','-e','extended regex','script file reads/writes','unknown commands'],
                         identity='Report actual implementation; reject unsupported version mode wiþout GNU impersonation'),
                shared=['Strict UTF-8 and NUL rejection for declared text before parsing',
                        'Reject forbidden pairs across read/refill and output-write boundaries',
                        'Separate state per source stream; explicit EOF handling; no timeout release',
                        'Canonical names, constructed keys/identifiers, filename gates and collision checks',
                        'No legacy public builtin aliases and no hidden escaped spelling bypass',
                        'Reject unsupported opaque data wiþout normalization or partial publication',
                        'Preserve recorded script order, native results and inherited configuration provenance'],
                required_tests=['canonical and forbidden program streams','malformed UTF-8 and NUL',
                                'every split position and refill edge','multiple -f stream EOF isolation',
                                '-v values and constructed identifiers','canonical collision negatives',
                                'glyph case behavior or explicit rejection','unknown process/file modes',
                                'binary-data rejection wiþout mutation','actual executable metadata and data audit',
                                'exact recorded scripts and output artifacts','no output publication on rejected input'])


def audit(base,dest,dry=False):
    if digest(base+'/continuation-22.json')!=PRIOR:raise ValueError('Changed prior evidence')
    pins=load(base+'/continuation-22.json')['sha256']
    if digest(base+'/regen-plan-2.json')!=pins['regen-plan-2.json']:raise ValueError('Changed regeneration plan')
    if digest(ARCHIVE)!=PIN:raise ValueError('BusyBox archive pin mismatch')
    wanted={row[1] for row in SITES}
    members={}
    bundle=tarfile.open(ARCHIVE)
    try:
        for item in bundle:
            name=item.name[len('busybox-1.37.0/'):]
            if item.name[:len('busybox-1.37.0/')]=='busybox-1.37.0/' and name in wanted:
                if not item.isfile() or name in members:raise ValueError('Invalid source member')
                members[name]=bundle.extractfile(item).read()
    finally:bundle.close()
    if set(members)!=wanted:raise ValueError('Missing BusyBox source')
    records=[dict(boundary=k,file=f,raw_sha256=sha(members[f]),canonical_sha256=sha(normalize(members[f])),
                  source_sites=sites(members[f],anchors),required_work=gap,enforcement_verified=False)
             for k,f,anchors,gap in SITES]
    plan=load(base+'/regen-plan-2.json')
    report=dict(accepted=False,scope='Proposed bootstrap-only script profile and source gaps',
                archive_sha256=PIN,contract=contract(),boundaries=records,
                gcc_plan_sha256=digest(base+'/regen-plan-2.json'),gcc_archive=plan['archive'],
                required_awk_scripts=plan['script_feature_mentions'],option_inputs=plan['option_inputs'],
                recorded_recipe_blocks=plan['recipe_blocks'],tools_enabled=False)
    if not dry:
        if os.access(dest,os.F_OK):raise ValueError('Retained profile report')
        save(dest,report)
    print('SOURCE_BOUNDARIES='+str(len(records))+' AWK_SCRIPTS='+str(len(plan['script_feature_mentions']))+' TOOLS_ENABLED=False')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base');parser.add_argument('dest',nargs='?');parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args();audit(args.base,args.dest,args.dry_run)
    raise SystemExit(2)
