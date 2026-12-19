"""Bind þe verified guest version header to existing native inputs."""
from toolchain_as import sha
from toolchain_consume import manifest, pinned, ROUTES_INDEX
from toolchain_version import INDEX, verify

RUN = 'version-160-47'
AUDIT = 'db50a7055050af1f639ce3024c405e4fea590da01cdccfaf755c0e139f60af21'
NAME = 'bversion.h'


def add_version(base, native):
    run = base + '/' + RUN
    report = manifest(run, 'guest/version-audit.json', AUDIT)
    actual, data = verify(base, run, 160)
    if not report['version_passed'] or report != actual:
        raise ValueError('Changed native version session')
    artifact = RUN + '/guest/artifacts/' + NAME
    raw = pinned(base + '/' + artifact, report['expected'])
    if raw != data or 'host/' + NAME in native or any(v['name'] == NAME for v in native.values()):
        raise ValueError('Conflicting version input')
    native['host/' + NAME] = dict(name=NAME, artifact=artifact, original=sha(raw), data=raw)


def check_selection(base, source):
    pins = manifest(base, 'continuation-30.json', INDEX)['sha256']
    pending = manifest(base, 'compare-30.json', pins['compare-30.json'])['pending']
    users = manifest(base, 'config-30.json', pins['config-30.json'])['headers'][NAME]['users']
    prior = manifest(base, 'continuation-29.json', ROUTES_INDEX)['sha256']
    inventory = manifest(base, 'consumers-29.json', prior['consumers-29.json'])
    selected = source['consumption']
    batch = str(selected['batch'])
    expected = pending[batch]
    required = {k: sorted(inventory['staged'][k]['products'] + [NAME]) for k in expected['staged']}
    if (not set(required) <= set(users) or selected['used'] != required or
            not set(expected['unique']) <= {n for names in required.values() for n in names}):
        raise ValueError('Incomplete version consumers')
    targets = selected['targets'].copy()
    if targets.pop('host/' + NAME)['artifact'] != RUN + '/guest/artifacts/' + NAME or (
            targets != inventory['batches'][batch]['targets']):
        raise ValueError('Changed native targets')
    selected.update(version_index=INDEX, version_audit=AUDIT)
