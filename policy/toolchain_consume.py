"""Rebuild consumers of pinned native script products from verified guest sessions."""
import argparse
import os
import re
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
from toolchain_awk_tables import tables
from toolchain_recipe import pinned, prepare_inputs
import toolchain_preprocess as tp
import toolchain_discovered as discovery

INDEX = 'e6856753fe6231a488793ee7d9f32712a1ad13ad2e92bfae21e8f79eb02ab86a'
COMPARE = 'd57d3d70b0653d820c6785306745ac8a80d5c0dc3a9a205a65602e9f482269e7'
DEPENDS = 'd4736183c555255ca299a5a30a30ab4d5e769f1ec048a85bdeacc6b0cf1f4ec8'
BATCH = {148: 35, 149: 121, 154: 91, 155: 33, 156: 83, 157: 78, 158: 64, 159: 69, 161: 45, 163: 76, 165: 48, 167: 31, 169: 40, 171: 121, 174: 49, 175: 67, 176: 68, 177: 79, 178: 86, 179: 101, 180: 113, 181: 55}
# Additional runs follow pending batches by unit count, þen batch number.
MAPPED = {
    182: 56, 183: 58, 184: 60, 185: 73,
    186: 75, 187: 89, 188: 92, 189: 93, 190: 95, 191: 107,
    192: 53, 193: 57, 194: 59, 195: 61, 196: 70, 197: 71, 198: 80,
    199: 82, 200: 90, 201: 96, 202: 100, 203: 110, 204: 115, 205: 116,
    206: 84, 207: 85, 208: 88, 209: 94, 210: 36, 211: 37, 212: 32,
}
BATCH.update(MAPPED)
BATCH.update({290: 120, 291: 124, 292: 56})
BATCH.update({355: 120, 356: 124, 357: 31, 358: 56})
BATCH[215] = 26
BATCH.update({235: 35, 236: 121, 237: 91, 238: 101, 239: 118, 240: 119, 241: 122, 242: 123, 243: 125, 247: 120, 248: 124, 250: 31})
BATCH.update({257: 120, 258: 124, 259: 31, 265: 120, 266: 124, 267: 31, 279: 120, 280: 124, 281: 31, 282: 56, 287: 31})
SDK_INDEX = '5d252b615a365e2152dba37bfe120c3a5e334e9631ac766e36817ce5bc403ccc'
ROUTES_INDEX = '4556a7ab1952f1e5a70bc4b0814222f21907f46b6c34f6602f0c6b416092210b'


def select_batches(routes, previous):
    pending = routes['pending']
    grouped = {}
    for name, batches in routes['routes'].items():
        if len(batches) == 1 and name not in previous['generated']:
            grouped.setdefault(str(batches[0]), []).append(name)
    if (set(grouped) != set(pending) or
            any(sorted(names) != pending[k]['unique'] for k, names in grouped.items())):
        raise ValueError('Changed remaining products')
    return sorted(map(int, pending), key=lambda k: (-len(grouped[str(k)]), k))


def verify_selection(base, number, source):
    pins = manifest(base, 'continuation-29.json', ROUTES_INDEX)['sha256']
    routes = manifest(base, 'routes-29.json', pins['routes-29.json'])
    prior = manifest(base, 'compare-29.json', pins['compare-29.json'])
    inventory = manifest(base, 'consumers-29.json', pins['consumers-29.json'])
    batch = select_batches(routes, prior)[number - 158]
    selection = source['consumption']
    expected = routes['pending'][str(batch)]
    used = {k: names for k, names in selection['used'].items() if names}
    if (batch != BATCH[number] or batch != selection['batch'] or
            selection['targets'] != inventory['batches'][str(batch)]['targets'] or
            sorted(used) != expected['staged'] or
            any(names != inventory['staged'][k]['products'] for k, names in used.items()) or
            not set(expected['unique']).issubset({v for names in used.values() for v in names})):
        raise ValueError('Changed consumer batch')
    selection['routes_index'] = ROUTES_INDEX


def manifest(base, relative, expected):
    file = base + '/' + relative
    pinned(file, expected)
    return load(file)


def products(base):
    pins = manifest(base, 'continuation-26.json', INDEX)['sha256']
    repeat = manifest(base, 'repeat-26.json', pins['repeat-26.json'])
    prior = manifest(base, 'continuation-25.json', pins['continuation-25.json'])['sha256']
    results = {}
    for n in (144, 145, 146, 147):
        folder = ('recipe' if n < 146 else 'awkprobe') + '-%d-%d' % (n, n - 108)
        run = base + '/' + folder
        key = folder + '/guest/acceptance.json'
        index = prior if n < 146 else pins
        pinned(base + '/' + key, index[key])
        if n < 146:
            source, outputs = session(base, run)
            expected, files, refs = prepare_inputs(base, n)
            report = folder + '/guest/recipe-audit.json'
            audit = manifest(base, report, prior[report])
            if (source != expected or not audit['recipe_passed'] or audit['session_sha256'] != prior[key]
                    or any(outputs[k] != v for k, v in refs.items())):
                raise ValueError('Changed fixed recipe session')
            tp.check_image(run, source, files)
        else:
            checked = tables(base, run, n)
            if any(repeat[k] != v for k, v in checked.items()):
                raise ValueError('Changed awk session')
        results[n] = folder, index
    data = {}
    for name, item in repeat['coverage'].items():
        first, second = item['runs']
        for n in (first, second):
            folder, index = results[n]
            key = folder + '/guest/artifacts/' + name
            raw = pinned(base + '/' + key, index[key])
            tp.checked(name, raw, item['native'])
            if n == first:
                reference = raw
            elif reference != raw:
                raise ValueError('Native outputs differ')
        if item['file'] in data or item['native'] != item['canonical']:
            raise ValueError('Ambiguous native output')
        data[item['file']] = dict(name=name, artifact=key, data=raw, original=item['original'])
    if len(data) != 7:
        raise ValueError('Missing native products')
    return data


def project(original, native):
    prefix = original[:-len(native)] if native else b''
    if not native or (prefix and not re.fullmatch(rb'#line 1 "[^"\n]+"\n', prefix)):
        raise ValueError('Unexpected projection prefix')
    if prefix + native != original:
        raise ValueError('Different native projection')
    return prefix + native


def bind(source, files, root, native, required):
    targets = {}
    for row in source['projections']:
        origins = {r.get('original') for r in row['origins']}
        for relative, product in native.items():
            file = root + '/' + relative
            if file not in origins:
                continue
            name = row['file']
            if (origins != {file} or name in targets or
                    any(o['original_sha256'] != product['original'] for o in row['origins'])):
                raise ValueError('Conflicting input lineage')
            if 'banner_reference' in product:
                if product['name']!='gstdint.h':raise ValueError('Unexpected banner route')
                reference=product['banner_reference'];native_data=product['data']
                original=project(files[name],reference)
                if (reference.split(b'\n',1)[1]!=native_data.split(b'\n',1)[1] or
                    not reference.split(b'\n',1)[0][-3:]==b' */' or
                    not native_data.split(b'\n',1)[0][-3:]==b' */'):
                    raise ValueError('Different configuration body')
                prefix=original[:-len(reference)]
                data=prefix+native_data
                row['configuration_banner_audit']=product['banner_audit']
                row['sha256']=sha(data)
            else:data = project(files[name], product['data'])
            files[name] = tp.checked(name, data, row['sha256'])
            targets[name] = dict(product=product['name'], artifact=product['artifact'],
                                 native_sha256=sha(product['data']), prefix_bytes=len(data)-len(product['data']),
                                 projected_sha256=sha(data))
    used = {}
    for key, item in source['preprocess'].items():
        names = set(item['dependencies']) | {item['source']}
        used[key] = sorted(targets[n]['product'] for n in names if n in targets)
        if used[key] != required[key]:
            raise ValueError('Incomplete native selection ' + key)
    if not targets or set(targets) != {n for item in source['preprocess'].values()
                                       for n in item['dependencies'] + [item['source']] if n in targets}:
        raise ValueError('Unused selection')
    return dict(index=INDEX, targets=targets, used=used)


def consumers(base, native):
    external = manifest(base, 'external-inputs-1.json', tp.PINS['external-inputs-1.json'])
    key = 'frontend-inputs-1/resolution.json'
    root = manifest(base, key, tp.PINS[key])['root']
    mapping = {root + '/' + k: v['name'] for k, v in native.items()}
    required = {}
    for unit in external['units']:
        names = set(unit['dependencies']) | {unit['source']}
        required[unit['file']] = sorted(mapping[f] for f in names if f in mapping)
    return root, required


def stage(base, batch, native, root, required, deps):
    source, files = discovery.plan(base, batch, 19)
    origin = source['discovered']
    if origin['audit_sha256'] != deps['sessions'][origin['run']]['audit_sha256']:
        raise ValueError('Changed discovery audit')
    source['consumption'] = bind(source, files, root, native, required)
    source['consumption']['batch'] = batch
    if len(native) > 7:
        from toolchain_gtype_inputs import INDEX as generator_index
        source['consumption']['generator_index'] = generator_index
    return source, files


def check_sdk_batch(number, consumption):
    batch, product, consumer, peers = {
        175: (67, 'gt-varasm.h', 'f459.ii', ('f040.ii', 'f143.ii')),
        176: (68, 'gt-caller-save.h', 'f041.ii', ('f246.ii', 'f266.ii')),
        177: (79, 'gt-cp-class.h', 'f069.ii', ('f379.ii', 'f458.ii')),
        178: (86, 'gt-cp-decl2.h', 'f079.ii', ('f175.ii', 'f397.ii')),
        179: (101, 'gt-dwarf2out.h', 'f133.ii', ('f209.ii', 'f213.ii')),
        180: (113, 'gt-trans-mem.h', 'f366.ii', ('f426.ii', 'f441.ii')),
        181: (55, 'gt-cp-init.h', 'f085.ii', ('f011.ii', 'f050.ii', 'f256.ii')),
    }[number]
    used = consumption['used']
    required = {'auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h'}
    if (consumption['batch'] != batch or set(used) != {consumer, *peers} or
            any(not required.issubset(names) for names in used.values()) or
            {key for key, names in used.items() if product in names} != {consumer}):
        raise ValueError('Changed consumers or missing native inputs for ' + product)


def check_mapped_batch(number, consumption, pending, staged):
    batch = MAPPED[number]
    expected = pending[str(batch)]
    used = consumption['used']
    if (consumption['batch'] != batch or sorted(used) != expected['staged']
            or not used or not expected['unique']):
        raise ValueError('Changed mapped batch or unit set')
    common = {'auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h'}
    for key, names in used.items():
        row = staged[key]
        if (row['batch'] != batch or len(names) != len(set(names))
                or not common.union(row['products']).issubset(names)):
            raise ValueError('Missing or duplicated native input for ' + key)
    for product in expected['unique']:
        owners = {k for k in used if product in staged[k]['products']}
        if len(owners) != 1 or owners != {k for k in used if product in used[k]}:
            raise ValueError('Changed consumers for ' + product)


def verify_mapped(base, number, consumption):
    pins = manifest(base, 'continuation-44.json', SDK_INDEX)['sha256']
    prior = manifest(base, 'compare-44.json', pins['compare-44.json'])
    routes = manifest(base, 'continuation-29.json', ROUTES_INDEX)['sha256']
    inventory = manifest(base, 'consumers-29.json', routes['consumers-29.json'])
    check_mapped_batch(number, consumption, prior['pending'], inventory['staged'])


def check_varasm(consumption):
    check_sdk_batch(175, consumption)


def plan(base, number):
    batch = BATCH[number]
    if number in (355, 356, 357, 358):
        from toolchain_config_consumers import policy_header
        from toolchain_pack import enable
        source, files = policy_header(base, number, batch)
        enable(base, source, files)
        return source, files
    if number in (287, 290, 291, 292):
        from toolchain_config_consumers import measured
        source, files = measured(base, {287: 281, 290: 279, 291: 280, 292: 282}[number], batch)
        if number != 287:
            from toolchain_pack import enable
            enable(base, source, files)
        return source, files
    if number in (279, 280, 281, 282):
        from toolchain_config_consumers import combined
        return combined(base, number, batch)
    if number in (257, 258, 259, 265, 266, 267):
        from toolchain_config_consumers import replay
        return replay(base, number, batch)
    probe = number == 250
    if probe:
        # Replay only þe inputs of 167, replacing its GMP producer.
        number = 167
    if number >= 154:
        from toolchain_gtype_inputs import combined
        native = combined(base)
    else:
        native = products(base)
    if number >= 161:
        from toolchain_version_inputs import add_version, check_selection
        add_version(base, native)
    if number >= 163:
        from toolchain_wrapper_inputs import add_wrappers, check_wrappers
        add_wrappers(base, native)
    if number >= 165:
        from toolchain_autohost_inputs import add_autohost, check_autohost
        add_autohost(base, native)
    if number >= 167:
        from toolchain_gmp_inputs import add_gmp,check_gmp
        if probe:
            from toolchain_gmp_inputs import add_probe, check_probe
            add_probe(base, native)
        else:
            add_gmp(base,native)
    if number >= 169:
        from toolchain_stdint_inputs import add_stdint
        add_stdint(base,native)
    if number == 171:
        from toolchain_cxxconfig_inputs import add_cxxconfig
        add_cxxconfig(base,native)
    if number >= 174:
        from toolchain_native_sdk import add_native_sdk
        add_native_sdk(base,native)
    if number >= 235:
        import toolchain_machine_inputs as machine
        expected = machine.add_products(base, batch, native)
    elif number == 215:
        from toolchain_md_inputs import add_machine, check_machine
        add_machine(base, native)
    root, required = consumers(base, native)
    source, files = stage(base, batch, native, root, required, manifest(base, 'depends-compare-1.json', DEPENDS))
    if number >= 235:
        machine.check(source['consumption'], expected)
    elif number == 215:
        check_machine(source['consumption'])
    elif number in MAPPED:
        verify_mapped(base, number, source['consumption'])
    elif number in (175, 176, 177, 178, 179, 180, 181):
        check_sdk_batch(number, source['consumption'])
    elif probe:
        check_probe(base, source)
    elif number == 167:
        check_gmp(base,source)
    elif number == 161:
        check_selection(base, source)
    elif number == 163:
        check_wrappers(base, source)
    elif number == 165:
        check_autohost(base, source)
    elif number in (171,174):
        if not any('c++config.h' in v for v in source['consumption']['used'].values()):raise ValueError('Missing SDK consumer')
    elif number == 169:
        if not any('gstdint.h' in v for v in source['consumption']['used'].values()):raise ValueError('Missing stdint consumer')
    elif number >= 158:
        verify_selection(base, number, source)
    return source, files


def audit(base, run, number):
    tp.audit(base, run, number, planner=plan)
    prior = manifest(base, 'preprocess-compare-6.json', COMPARE)['products']
    deps = manifest(base, 'depends-compare-1.json', DEPENDS)['units']
    report = load(run + '/guest/source-audit.json')
    source = load(run + '/inputs/projections.json')
    rows = {}
    for key, record in report['objects'].items():
        stem = key.split('.')[0]
        ref = prior[key]
        folder = run + '/guest/artifacts/'
        matches = {n: digest(folder + n) == ref[k + '_sha256'] for n, k in
                   [(key, 'preprocessing'), (stem + '.o', 'object'), (stem + '.d', 'dependencies')]}
        matches['discovery'] = deps[key]['matched'] and deps[key]['rule_sha256'] == ref['dependencies_sha256']
        rows[key] = dict(used=source['consumption']['used'][key], matches=matches, references=ref['runs'])
    passed = report['source_passed'] and all(all(row['matches'].values()) for row in rows.values())
    dest = run + '/guest/consumer-audit.json'
    if os.access(dest, os.F_OK):
        raise ValueError('Retained consumer report')
    save(dest, dict(accepted=False, consumers_passed=passed, units=rows, comparison=COMPARE,
                    discovery=DEPENDS, session_sha256=report['session_sha256']))
    print('CONSUMERS_PASSED', passed)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base')
    p.add_argument('run')
    p.add_argument('number', type=int, choices=BATCH)
    p.add_argument('--audit', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    if a.audit:
        audit(a.base, a.run, a.number)
    else:
        source, files = plan(a.base, a.number)
        if a.dry_run:
            print(source['consumption'], tp.steps(source))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
