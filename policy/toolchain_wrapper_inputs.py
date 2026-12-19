"""Bind exported wrappers to corresponding host views."""
from toolchain_consume import manifest, pinned
from toolchain_wrapper import verify, NAMES, INDEX

RUN = 'wrapper-162-49'
AUDIT = 'c7907177031d18bdb1bf69a763cf27aac9e50afe188f95c106117aeba8c5dae9'
PRIOR = '6d2e26f500458cfafd520002056a874ebd444a6db2cd6b2b1980149ad0724528'


def add_wrappers(base, native):
    run = base + '/' + RUN
    report = manifest(run, 'guest/wrapper-audit.json', AUDIT)
    actual, outputs = verify(base, run, 162)
    if not report['wrapper_passed'] or report != actual:
        raise ValueError('Changed wrapper session')
    additions = {}
    for name in NAMES:
        row = report['comparisons'][name]
        artifact = RUN + '/guest/artifacts/' + name
        data = pinned(base + '/' + artifact, row['canonical'])
        if data != outputs[name] or 'host/' + name in native or any(v['name'] == name for v in native.values()):
            raise ValueError('Conflicting wrapper input')
        additions['host/' + name] = dict(name=name, artifact=artifact, original=row['raw'], data=data)
    native.update(additions)


def check_wrappers(base, source):
    pins = manifest(base, 'continuation-31.json', PRIOR)['sha256']
    prior = manifest(base, 'stage-31.json', pins['stage-31.json'])
    pending = manifest(base, 'compare-31.json', pins['compare-31.json'])['pending']
    config = manifest(base, 'continuation-30.json', INDEX)['sha256']
    headers = manifest(base, 'config-30.json', config['config-30.json'])['headers']
    selected = source['consumption']
    batch = str(selected['batch'])
    original = prior['batches'][batch]
    expected = {k: sorted(names + [n for n in NAMES if k in headers[n]['users']])
                for k, names in original['used'].items()}
    targets = selected['targets'].copy()
    for n in NAMES:
        if targets.pop('host/' + n)['artifact'] != RUN + '/guest/artifacts/' + n:
            raise ValueError('Changed wrapper origin')
    if (selected['used'] != expected or targets != original['targets'] or
            sorted(expected) != pending[batch]['staged'] or
            not set(pending[batch]['unique']) <= {n for names in expected.values() for n in names}):
        raise ValueError('Changed wrapper consumers')
    selected.update(wrapper_audit=AUDIT, prior=PRIOR)
