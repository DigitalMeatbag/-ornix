"""Trace GMP header substitutions; configuration answers remain inherited."""
import argparse
import json
import re
from glyph import normalize
from toolchain_as import save, sha
from toolchain_consume import manifest, pinned, COMPARE
from toolchain_version import lineage
import toolchain_preprocess as tp

KEYS={b'CC',b'CFLAGS',b'DEFN_LONG_LONG_LIMB',b'GMP_LIMB_BITS',b'GMP_NAIL_BITS',
      b'HAVE_HOST_CPU_FAMILY_power',b'HAVE_HOST_CPU_FAMILY_powerpc',b'LIBGMP_DLL'}


def project(template,status):
    keys=set(re.findall(rb'@([A-Za-z_]\w*)@',template))
    if keys!=KEYS:raise ValueError('Changed GMP substitutions')
    answers={}
    for line in status.splitlines():
        m=re.fullmatch(rb'S\["([A-Za-z_]\w*)"\]=(".*")',line)
        if not m or m[1] not in keys:continue
        k=m[1]
        if k in answers:raise ValueError('Repeated GMP answer')
        v=json.loads(m[2]).encode()
        if b'\0' in v or b'\n' in v or b'\r' in v:raise ValueError('Invalid GMP answer')
        answers[k]=v
    if set(answers)!=keys:raise ValueError('Missing GMP answer')
    if len({normalize(k) for k in keys})!=len(keys):raise ValueError('GMP name collision')
    return re.sub(rb'@([A-Za-z_]\w*)@',lambda m:answers[m[1]],template),answers


def trace(base,dest):
    cfg=lineage(base)
    key='frontend-sources-2/projections.json'
    root=manifest(base,key,tp.PINS[key])['root']
    template=pinned(root+'/input/gcc-9.5.0/gmp/gmp-h.in',cfg['files']['gmp/gmp-h.in'])
    status=pinned(root+'/build/gmp/config.status',cfg['files']['gmp/config.status'])
    rebuilt,answers=project(template,status)
    item=cfg['headers']['gmp.h'];raw=pinned(item['origin'],item['sha256'])
    view=pinned(item['view'],item['sha256'])
    if raw!=view or rebuilt!=raw:raise ValueError('GMP reconstruction differs')
    units=manifest(base,'external-inputs-1.json',tp.PINS['external-inputs-1.json'])['units']
    covered=manifest(base,'preprocess-compare-6.json',COMPARE)['products']
    users=sorted(u['file'] for u in units if u['file'] in covered and item['view'] in u['dependencies'])
    if len(users)!=482 or not set(item['users'])<=set(users):raise ValueError('Changed GMP consumers')
    report=dict(accepted=False,native=False,scope='Exact host reconstruction from inherited answers',
                template_sha256=sha(template),status_sha256=sha(status),raw_sha256=sha(raw),
                canonical_sha256=sha(normalize(raw)),raw_equal=True,
                answers={k.decode():v.decode() for k,v in sorted(answers.items())},
                original_dependency=item['view'],users=users)
    import os
    if os.access(dest,os.F_OK):raise ValueError('Retained GMP trace')
    save(dest,report)
    print('GMP_RAW_EQUAL=True SUBSTITUTIONS=8 USERS='+str(len(users)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base');p.add_argument('dest')
    a=p.parse_args();trace(a.base,a.dest)
    raise SystemExit(2)
