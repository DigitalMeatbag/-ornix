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
FULL = '7efa60a33f04cc878c2ac57c0f064132174508fc3a9373d7e07253f9d3fffef6'
REPLAY = '7cb379620fba60e4c89e0176fadb5093f8eebfba561ed675bef2661f01a53668'
GROUP = {265: 257, 266: 258, 267: 259}
HOST = 'autohost-256-115'
HEADER = 'host/auto-host.h'
LIMB = 'build/gmp/gmp.h'


def host(base, full=False):
    generation, index, pin, producer = ((264, 76, FULL, 'autohost-264-129') if full
                                        else (256, 70, INDEX, HOST))
    pins = manifest(base, f'continuation-{index}.json', pin)['sha256']
    key = producer + '/guest/autohost-audit.json'
    stored = manifest(base, key, pins[key])
    fresh, outputs = verify(base, base + '/' + producer, generation)
    artifact = producer + '/guest/artifacts/auto-host.h'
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
    full = number in GROUP
    prior, attempt, index, pin = (GROUP[number], 116, 71, REPLAY) if full else ROUTES[number]
    run = 'consume-%d-%d' % (prior, attempt)
    pins = manifest(base, 'continuation-%d.json' % index, pin)['sha256']
    key = run + '/inputs/projections.json'
    expected = manifest(base, key, pins[key])
    source, files = plan(base, prior)
    selection = source['consumption']
    if source != expected or selection['batch'] != batch or len(selection['used']) != (7 if batch == 31 else 1):
        raise ValueError('Changed consumer recipe')
    native = {}
    add_probe(base, native)
    replace(selection, files, {HEADER: host(base, full), LIMB: native['build/./gmp/gmp.h']})
    selection['configuration'] = dict(baseline=run, index=pin, host=FULL if full else INDEX, gmp=ABI_INDEX)
    return source, files
