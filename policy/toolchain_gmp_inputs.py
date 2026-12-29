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


ABI_INDEX = '884aed0db7c59935c67e2084595a693412f202089bde14e611092ec4c8357b6e'
ABI_RUN = 'gmp-header-249-106'
ABI_FILE = ABI_RUN + '/guest/artifacts/gmp.h'
ORIGINAL = '8c9ace1950a425dba33e34ad3eccacb47974d34cfdc997c5e6655950cf15c400'


def add_probe(base, native):
    pins = manifest(base, 'continuation-64.json', ABI_INDEX)['sha256']
    key = ABI_RUN + '/guest/gmp_header-audit.json'
    stored = manifest(base, key, pins[key])
    fresh, outputs = verify(base, base + '/' + ABI_RUN, 249)
    data = pinned(base + '/' + ABI_FILE, pins[ABI_FILE])
    if (fresh != stored or not fresh['gmp_header_passed'] or data != outputs[NAME]
            or fresh['probe']['inherited'] != ['CC', 'CFLAGS']
            or any(v['name'] == NAME for v in native.values())):
        raise ValueError('Changed native GMP probe')
    native['build/./gmp/gmp.h'] = dict(name=NAME, artifact=ABI_FILE, data=data,
                                      original=fresh['comparisons'][NAME]['raw'])


def match_probe(selection, prior):
    targets = prior['targets'].copy()
    key = 'build/gmp/gmp.h'
    if (prior['batch'] != 31 or prior['gmp_audit'] != AUDIT or prior['prior'] != PRIOR or
            targets[key]['artifact'] != RUN + '/guest/artifacts/gmp.h' or
            len(prior['used']) != 7 or any(NAME not in names for names in prior['used'].values())):
        raise ValueError('Unexpected baseline GMP batch')
    targets[key] = dict(targets[key], artifact=ABI_FILE)
    expected = {k: v for k, v in prior.items() if k not in ('gmp_audit', 'prior')}
    if selection != dict(expected, targets=targets):
        raise ValueError('Changed native GMP consumer')
    selection.update(probe_index=ABI_INDEX, baseline=ORIGINAL)


def check_probe(base, source):
    pins = manifest(base, 'continuation-34.json', ORIGINAL)['sha256']
    key = 'consume-167-54/inputs/projections.json'
    prior = manifest(base, key, pins[key])
    match_probe(source['consumption'], prior['consumption'])
    if source['projections'] != prior['projections'] or source['preprocess'] != prior['preprocess']:
        raise ValueError('Changed batch 31 recipe')
