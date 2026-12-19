"""Bind private guest GMP substitution and retain every prior native input."""
from toolchain_consume import manifest,pinned
from toolchain_gmp_guest import verify

RUN='gmp-header-166-53'
AUDIT='796b6603c3871ed2aebe516dabd3b9edc377e04bec2bf6018e5992f6c31b65f4'
PRIOR='6f84f885b6fc1cd098ea7d935d9abda8ec3e1f2d6c0865e4ae1bcf0f0c02bf60'
NAME='gmp.h'


def add_gmp(base,native):
    report=manifest(base+'/'+RUN,'guest/gmp_header-audit.json',AUDIT)
    actual,outputs=verify(base,base+'/'+RUN,166)
    if report!=actual or not report['gmp_header_passed']:raise ValueError('Changed GMP session')
    row=report['comparisons'][NAME]
    artifact=RUN+'/guest/artifacts/'+NAME
    data=pinned(base+'/'+artifact,row['canonical'])
    if data!=outputs[NAME] or any(v['name']==NAME for v in native.values()):raise ValueError('Conflicting GMP input')
    native['build/./gmp/gmp.h']=dict(name=NAME,artifact=artifact,original=row['raw'],data=data)


def check_gmp(base,source):
    pins=manifest(base,'continuation-33.json',PRIOR)['sha256']
    prior=manifest(base,'stage-33.json',pins['stage-33.json'])
    pending=manifest(base,'compare-33.json',pins['compare-33.json'])['pending']
    selected=source['consumption'];batch=str(selected['batch'])
    original=prior['batches'][batch]
    targets=selected['targets'].copy()
    added=[k for k,v in targets.items() if v['product']==NAME]
    if len(added)!=1 or targets.pop(added[0])['artifact']!=RUN+'/guest/artifacts/'+NAME or targets!=original['targets']:
        raise ValueError('Changed prior native inputs')
    expected={k:sorted(v+[NAME]) for k,v in original['used'].items()}
    if selected['used']!=expected or sorted(expected)!=pending[batch]['staged']:
        raise ValueError('Changed GMP batch users')
    selected.update(gmp_audit=AUDIT,prior=PRIOR)
