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


def combined(base, number, batch):
    """Share sealed plans and producer audits across four private guests."""
    from toolchain_reference import PIN
    pins = manifest(base, 'continuation-77.json', PIN)['sha256']
    producers = manifest(base, 'headers-77.json', pins['headers-77.json'])['runs']
    prior = {279: 'consume-265-130', 280: 'consume-266-130',
             281: 'consume-267-130', 282: 'consume-182-69'}[number]
    key = prior + '/inputs/projections.json'
    pin = '5ea92da4d76caa0e02784d84af9c382c9745bafd1d95d29b1e2126676503f77e' if number == 282 else pins[key]
    source = manifest(base, key, pin)
    files = {r['file']: pinned(base+'/'+prior+'/inputs/'+r['file'], r['sha256']) for r in source['projections']}
    selection = source['consumption']
    if selection['batch'] != batch or set(selection['used']) != set(source['preprocess']):
        raise ValueError('Changed configuration group')
    sdk, = [k for k in files if k.split('/')[-2:] == ['bits', 'c++config.h']]
    for target, producer in [(HEADER, 'autohost-268-131'), (LIMB, 'gmp-header-275-133'), (sdk, 'cxxconfig-276-134')]:
        name = target.split('/')[-1]
        artifact = producer + '/guest/artifacts/' + name
        data = pinned(base+'/'+artifact, pins[artifact])
        if (producers[producer]['outputs'][name] != sha(data) or
                producers[producer]['session'] != pins[producer+'/guest/acceptance.json']):
            raise ValueError('Changed producer')
        projected = project(files[target], data)
        files[target] = projected
        selection['targets'][target] = dict(product=name, artifact=artifact, native_sha256=sha(data),
                                            prefix_bytes=len(projected)-len(data), projected_sha256=sha(projected))
        for unit, item in source['preprocess'].items():
            if target not in item['dependencies']:
                raise ValueError('Missing configuration dependency ' + unit)
            selection['used'][unit] = sorted(set(selection['used'][unit]) | {name})
    selection['configuration'] = dict(baseline=prior, plan=pin, index=PIN)
    return source, files


PROBES = {
    'auto-host.h': ('autohost-285-144', 'autohost', 'c5811045dafb4cd5033286544a5b8a7cf4c98cf07498522e9b44be3a124e5fc4'),
    'gmp.h': ('gmp-header-283-140', 'gmp_header', 'e40437489b74e5eeadce2503f95baf027ed7de39a8341b8064991ee8d79ac207'),
    'c++config.h': ('cxxconfig-284-141', 'cxxconfig', '8146b16cc92c6452a8f5dfcdfb51b2e42cabbbf834e7fd2a3b954176f0c201ae')}


def measured(base, group=281, batch=31, probes=None):
    if probes is None:
        probes = PROBES
    source, files = combined(base, group, batch)
    selection = source['consumption']
    projections = {v['file']: v for v in source['projections']}
    for name, (producer, kind, pin) in probes.items():
        folder = producer+'/guest/'
        report = manifest(base, folder+kind+'-audit.json', pin)
        session = manifest(base, folder+'acceptance.json', report['session_sha256'])
        target, = [k for k, v in selection['targets'].items() if v['product'] == name]
        row = selection['targets'][target]
        artifact = folder+'artifacts/'+name
        data = pinned(base+'/'+artifact, session['artifacts'][name])
        if (not report[kind+'_passed'] or report['accepted'] or report['tools_installed']
                or sha(data) != report['comparisons'][name]['canonical']
                or (sha(data) != row['native_sha256']) != (name == 'gmp.h')):
            raise ValueError('Changed native configuration')
        files[target] = files[target][:row['prefix_bytes']] + data
        projections[target]['sha256'] = sha(files[target])
        row.update(native_sha256=sha(data), projected_sha256=sha(files[target]), artifact=artifact)
    selection['configuration']['probes'] = {k: v[2] for k, v in probes.items()}
    return source, files


def policy_header(base, number, batch):
    pairs = [('cxxconfig-350-159', 'c439e617535397d341ad36066a23c9dea65982c5dc4e499ee0b614a102ad45d8'),
             ('cxxconfig-350-163', '99c24c1116df9239470db9dcb03f91e8d054b8a330fe33209ba08fc6c547602f')]
    run, pin = pairs[(number-355) % 2]
    probes = dict(PROBES)
    probes['c++config.h'] = (run, 'cxxconfig', pin)
    return measured(base, number-76, batch, probes)
