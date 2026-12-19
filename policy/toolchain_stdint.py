"""Reproduce gstdint.h using inherited answers in a private guest."""
import argparse
import json
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned, COMPARE
from toolchain_extract import put
from toolchain_version import lineage, INDEX
from toolchain_wrapper import compare
import toolchain_preprocess as tp

NAME = 'gstdint.h'


LOG='eaa54e52ee137f9d2875e8cd66d2e87fd87d8c6805aee46e1bbec76b777beb0b'


def derive(status):
    start=status.index(b'"gstdint.h":C)')
    recipe=status[start:]
    blocks=re.findall(rb"sed 's/\^ \*//' >> tmp-stdint.h <<EOF\n(.*?)\nEOF",recipe,re.S)
    if len(blocks)!=14:raise ValueError('Changed stdint recipe blocks')
    required={'GCC':'yes','acx_cv_header_stdint':'stdint.h','ac_cv_type_u_int32_t':'',
              'ac_cv_type_uint64_t':'yes','ac_cv_type_int_least32_t':'yes',
              'ac_cv_type_int_fast32_t':'yes','ac_cv_type_uintmax_t':'yes'}
    for k,v in required.items():
        if status.splitlines().count((k+'='+json.dumps(v)).encode())!=1:raise ValueError('Changed inherited answer '+k)
    parts=[b'\n'.join(row.lstrip(b' ') for row in block.split(b'\n'))+b'\n' for block in blocks]
    body=parts[0]+b'#include <stdint.h>\n'+parts[1]+parts[4]+parts[5]+parts[13]
    return parts,body


def plan(base,number):
    if number<168:raise ValueError('Reserved selector')
    cfg=lineage(base);key='frontend-sources-2/projections.json'
    root=manifest(base,key,tp.PINS[key])['root']
    status=pinned(root+'/build/libdecnumber/config.status',cfg['files']['libdecnumber/config.status'])
    log=pinned(root+'/build/libdecnumber/config.log',LOG)
    parts,body=derive(status)
    item=cfg['headers']['gstdint.h'];raw=pinned(item['origin'],item['sha256'])
    if raw!=pinned(item['view'],item['sha256']) or raw.split(b'\n',1)[1]!=body:
        raise ValueError('Recipe body differs')
    banner=raw.split(b'\n',1)[0]
    version=banner[len(b'/* generated for  '):-3]
    if banner!=b'/* generated for  '+version+b' */' or log.splitlines().count(version)!=1:
        raise ValueError('Unverified external compiler banner')
    table=('static const char *const parts[] = {'+','.join(json.dumps(normalize(p).decode(),ensure_ascii=False) for p in parts)+'};\n').encode()
    files={'parts.h':table,'stdint.c':read_bytes('/repo/guest/gstdint.c'),
           'make-utf8.h':read_bytes('/repo/guest/make-utf8.h')}
    for n,d in files.items():tp.checked(n,d)
    installed=base+'/native-pair-2'
    source=dict(accepted=False,installation=installed,frontends=tp.native_tools(installed),
                stdint=dict(number=number,inherited=True,status=sha(status),log=LOG,raw=sha(raw),body=sha(body),external_banner=version.decode()),
                projections=[dict(file=k,sha256=sha(v)) for k,v in sorted(files.items())])
    return source,files,raw


def steps():
    return [['DRIVER','/usr/bin/gcc -O2 -static -no-pie -I/src/repro /src/repro/stdint.c -o stdintgen 2> cc.log','stdintgen cc.log'],
            ['VERSION','/usr/bin/gcc --version > version.log 2> version-error.log','version.log version-error.log'],
            ['GENERATE','./stdintgen > gstdint.h 2> generate.log','gstdint.h generate.log']]


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed stdint recipe')
    tp.check_image(run, source, files)
    elf=elf_record('stdintgen',outputs['stdintgen'],2,['main'],[])
    header=outputs[NAME];version=outputs['version.log'].splitlines()[0]
    banner=b'/* generated for  '+version+b' */'
    banner_ok=header.split(b'\n',1)[0]==banner
    body_ok=header.split(b'\n',1)[1]==normalize(expected.split(b'\n',1)[1])
    checks=compare(NAME,header,expected)
    logs={n:len(outputs[n]) for n in ('cc.log','generate.log','version-error.log')}
    passed=elf['passed'] and banner_ok and body_ok and not any(logs.values())
    return dict(accepted=False,tools_installed=False,stdint_passed=passed,artifact=elf,
                banner_verified=banner_ok,body_equal=body_ok,comparisons=checks,diagnostics=logs,
                version_sha256=sha(outputs['version.log']),session_sha256=digest(run+'/guest/acceptance.json')),outputs



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--audit', action='store_true')
    a = parser.parse_args()
    if a.audit:
        report, data = verify(a.base, a.run, a.number)
        dest = a.run + '/guest/stdint-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained stdint audit')
        save(dest, report)
        print('STDINT_PASSED', report['stdint_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['stdint'], sorted(files), steps())
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
