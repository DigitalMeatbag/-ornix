"""Bind private native gengtype products to verified frontend views."""
from glyph import normalize
from toolchain_as import sha
from toolchain_cc1 import session
from toolchain_consume import manifest, pinned, products
import toolchain_gtype as gt
import toolchain_preprocess as tp

INDEX = '0625b3089e7825c9ed677714bc48f2b6ecde339e193af636865b9d3b465c2f30'
INHERITED = '9f9b44dec8b39f638ff9d246fa8bf194c897cb4054aac6d9686f63b290483bc7'
RUN = 'gtype-153-44'


def validated(base, pins):
    run = base + '/' + RUN
    key = RUN + '/guest/gtype-audit.json'
    audit = manifest(base, key, pins[key])
    source, outputs = session(base, run)
    expected, files = gt.plan(base, 153, True)
    if (source != expected or not audit['probe_passed'] or
            audit != gt.execution_audit(base, run, source, outputs)):
        raise ValueError('Generator execution changed')
    tp.check_image(run, source, files)
    return outputs


def insert(native, relative, name, data, original, projected):
    if (relative in native or any(r['name'] == name for r in native.values()) or
            normalize(projected) != data or sha(projected) != original):
        raise ValueError('Ambiguous or changed generator view')
    native[relative] = dict(name=name, data=tp.checked(name, data), original=original,
                            artifact=RUN + '/guest/artifacts/out/' + name)


def combined(base):
    pins = manifest(base, 'continuation-28.json', INDEX)['sha256']
    coverage = manifest(base, 'coverage-28.json', pins['coverage-28.json'])
    prior = manifest(base, 'continuation-27.json', gt.INDEX)['sha256']
    trace = manifest(base, 'gtype-trace-27.json', prior['gtype-trace-27.json'])
    outputs = validated(base, pins)
    native = products(base)
    inherited = manifest(base, 'inherited-inputs-4.json', INHERITED)
    key = 'frontend-sources-2/projections.json'
    views = manifest(base, key, tp.PINS[key])
    prefix = views['root'] + '/'
    seen = set()
    for category in ('headers', 'sources'):
        for file, row in inherited[category].items():
            if row.get('producer') != 'gengtype':
                continue
            info = views['headers'][file] if category == 'headers' else row
            build = info.get('build_file', file)
            private = build.split('/')[-1]
            name = normalize(private.encode()).decode()
            product = trace['outputs'][name]
            key = RUN + '/guest/artifacts/out/' + name
            raw = pinned(base + '/' + key, pins[key])
            if (file[:len(prefix)] != prefix or build != prefix + 'build/gcc/' + private or
                    sha(private.encode()) != product['private_name_sha256'] or
                    product['sha256'] != coverage['rows'][name]['sha256'] or
                    raw != outputs['out/' + name] or raw != pinned(build, product['sha256']) or
                    info.get('build_sha256', info['sha256']) != product['sha256']):
                raise ValueError('Changed generator binding')
            insert(native, file[len(prefix):], name, raw, info['sha256'], pinned(file, info['sha256']))
            seen.add(name)
    if seen != set(coverage['rows']) or len(seen) != 77:
        raise ValueError('Incomplete generator binding')
    return native
