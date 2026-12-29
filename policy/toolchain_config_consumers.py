"""Replay sealed frontend batches using two verified configuration probes."""
from toolchain_as import sha
from toolchain_autohost import verify
from toolchain_consume import manifest, pinned, plan, project
from toolchain_gmp_inputs import add_probe, ABI_INDEX

INDEX = '2216726c03b29a5d03a37ee16f210a585f9907d4dedd568831f22484d8c66dda'
PATTERN = '8ae21757dc380218045e2dc29cf2c45eb27d0689e7806bb7a8d6ae9d366093b3'
GMP = '9a56ba0051abe6099caae4b572393a842110734ee78b98263fb68e0e9df2b9c0'
ROUTES = {257: (247, 105, 63, PATTERN), 258: (248, 105, 63, PATTERN),
          259: (250, 107, 65, GMP)}
HOST = 'autohost-256-115'
HEADER = 'host/auto-host.h'
LIMB = 'build/gmp/gmp.h'


def host(base):
    pins = manifest(base, 'continuation-70.json', INDEX)['sha256']
    key = HOST + '/guest/autohost-audit.json'
    stored = manifest(base, key, pins[key])
    fresh, outputs = verify(base, base + '/' + HOST, 256)
    artifact = HOST + '/guest/artifacts/auto-host.h'
    data = pinned(base + '/' + artifact, pins[artifact])
    if (fresh != stored or not fresh['autohost_passed'] or fresh['tools_installed']
            or fresh['accepted'] or outputs['auto-host.h'] != data):
        raise ValueError('Changed host configuration probe')
    return dict(name='auto-host.h', data=data, artifact=artifact)


def replace(selection, files, products):
    used = selection['used']
    if not used or any(not {'auto-host.h', 'gmp.h'}.issubset(names) for names in used.values()):
        raise ValueError('Missing configuration consumer')
    staged = {}
    for key in (HEADER, LIMB):
        row = selection['targets'][key]
        product = products[key]
        data = product['data']
        projected = project(files[key], data)
        if (row['product'] != product['name'] or row['native_sha256'] != sha(data)
                or row['prefix_bytes'] != len(projected) - len(data)
                or row['projected_sha256'] != sha(projected)):
            raise ValueError('Changed configuration projection')
        staged[key] = projected
    for key, data in staged.items():
        files[key] = data
        selection['targets'][key]['artifact'] = products[key]['artifact']


def replay(base, number, batch):
    prior, attempt, index, pin = ROUTES[number]
    run = 'consume-%d-%d' % (prior, attempt)
    pins = manifest(base, 'continuation-%d.json' % index, pin)['sha256']
    key = run + '/inputs/projections.json'
    expected = manifest(base, key, pins[key])
    source, files = plan(base, prior)
    selection = source['consumption']
    if source != expected or selection['batch'] != batch or len(selection['used']) != (7 if prior == 250 else 1):
        raise ValueError('Changed consumer recipe')
    native = {}
    add_probe(base, native)
    replace(selection, files, {HEADER: host(base), LIMB: native['build/./gmp/gmp.h']})
    selection['configuration'] = dict(baseline=run, index=pin, host=INDEX, gmp=ABI_INDEX)
    return source, files
