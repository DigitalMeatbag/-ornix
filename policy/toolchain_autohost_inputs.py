"""Bind canonical auto-host.h from a verified private guest."""
from toolchain_consume import manifest, pinned
from toolchain_autohost import NAME, verify

RUN = 'autohost-164-51'
AUDIT = 'db50820e23f7900c8e24b937755a89962bf1067d818d0d259c189bc8177046eb'
PRIOR = 'b16d6561bc591d688cd64baaeafbd1473b0d1badb40172201bf4ed2e27e2beff'


def add_autohost(base, native):
    run = base + '/' + RUN
    report = manifest(run, 'guest/autohost-audit.json', AUDIT)
    actual, outputs = verify(base, run, 164)
    if not report['autohost_passed'] or report != actual:
        raise ValueError('Changed substitution session')
    row = report['comparisons'][NAME]
    artifact = RUN + '/guest/artifacts/' + NAME
    data = pinned(base + '/' + artifact, row['canonical'])
    if data != outputs[NAME] or 'host/' + NAME in native or any(v['name'] == NAME for v in native.values()):
        raise ValueError('Conflicting configuration input')
    native['host/' + NAME] = dict(name=NAME, artifact=artifact, original=row['raw'], data=data)


def check_autohost(base, source):
    pins = manifest(base, 'continuation-32.json', PRIOR)['sha256']
    prior = manifest(base, 'stage-32.json', pins['stage-32.json'])
    pending = manifest(base, 'compare-32.json', pins['compare-32.json'])['pending']
    selected = source['consumption']
    batch = str(selected['batch'])
    original = prior['batches'][batch]
    expected = {k: sorted(names + [NAME]) for k, names in original['used'].items()}
    targets = selected['targets'].copy()
    if (targets.pop('host/' + NAME)['artifact'] != RUN + '/guest/artifacts/' + NAME or
            selected['used'] != expected or targets != original['targets'] or
            sorted(expected) != pending[batch]['staged'] or
            not set(pending[batch]['unique']) <= {n for names in expected.values() for n in names}):
        raise ValueError('Changed configuration consumers')
    selected.update(autohost_audit=AUDIT, prior=PRIOR)
