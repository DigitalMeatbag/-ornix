"""Offline staging and dependency inventory. No fresh object claims."""
import os
import sys
from toolchain_as import save
from toolchain_consume import manifest, consumers, stage, products, INDEX, DEPENDS, COMPARE
import toolchain_preprocess as tp

INHERITED = '9f9b44dec8b39f638ff9d246fa8bf194c897cb4054aac6d9686f63b290483bc7'


def inventory(base, dest):
    if os.access(dest, os.F_OK):
        raise ValueError('Retained inventory')
    native = products(base)
    root, required = consumers(base, native)
    deps = manifest(base, 'depends-compare-1.json', DEPENDS)
    prior = manifest(base, 'preprocess-compare-6.json', COMPARE)
    inherited = manifest(base, 'inherited-inputs-4.json', INHERITED)
    external = manifest(base, 'external-inputs-1.json', tp.PINS['external-inputs-1.json'])
    units = {row['file']: row for row in external['units']}
    affected = {k for k, v in required.items() if v}
    covered = set(prior['products'])
    if len(covered) != 881 or covered != set(deps['units']) or len(affected) != 445:
        raise ValueError('Changed consumer scope')
    selected = affected & covered
    batches = {}
    staged = {}
    for number, group in enumerate(tp.BATCHES):
        if not any('f%03d.ii' % i in selected or 'f%03d.i' % i in selected for i in group):
            continue
        source, files = stage(base, number, native, root, required, deps)
        tp.steps(source)
        consumption = source['consumption']
        for key, names in consumption['used'].items():
            if not names:
                continue
            if key in staged or key not in selected:
                raise ValueError('Unexpected consumer ' + key)
            previous = prior['products'][key]
            discovered = deps['units'][key]
            if (not discovered['matched'] or previous['dependencies_sha256'] != discovered['rule_sha256']
                    or previous['object_sha256'] != source['preprocess'][key]['reference']['sha256']):
                raise ValueError('Different dependency or object reference ' + key)
            staged[key] = dict(batch=number, products=names, discovery=discovered['run'],
                               reference=previous)
        batches[number] = dict(discovery=source['discovered'], targets=consumption['targets'])
        print(number, len(staged), flush=True)
    if set(staged) != selected:
        raise ValueError('Incomplete staging')
    routes = {}
    for category in ('sources', 'headers'):
        for name, row in inherited[category].items():
            producer = row.get('producer')
            if not producer and row['route'] != 'recorded project edit of verified member':
                continue
            users = sorted(k for k in selected if name in
                           ([units[k]['source']] if category == 'sources' else units[k]['dependencies']))
            if users:
                routes.setdefault(producer or 'source edits', {})[name] = users
    for relative, item in native.items():
        users = routes['awk or shell generation'][root + '/' + relative]
        if users != sorted(k for k in selected if item['name'] in required[k]):
            raise ValueError('Unresolved consumer route')
    save(dest, dict(accepted=False, scope='In-memory staging only', index=INDEX, discovery=DEPENDS,
                    prior=COMPARE, inherited=INHERITED, batches=batches, staged=staged, routes=routes,
                    open_units={k: required[k] for k in sorted(affected - covered)}))
    print('STAGED', len(staged), 'BATCHES', len(batches), 'OPEN', len(affected - covered))


if __name__ == '__main__':
    inventory(*sys.argv[1:])
    raise SystemExit(2)
