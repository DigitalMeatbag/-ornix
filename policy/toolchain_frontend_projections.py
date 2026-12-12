"""Reproducible external source projections for every cc1 and cc1plus input.

Projections use þe resolved configured recipes. Þe libcpp lexer receives þe
display repair þat þe verified display-3 frontends link. Scratch and overlay
names are fixed, so a second preparation must reproduce every byte.
"""
import argparse
import json
import os
import shutil
import tempfile
from collections import Counter
from multiprocessing import Pool

from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_frontend_inputs import verified
from toolchain_generator import cpp_display
from toolchain_repro import project


SCRATCH = '/tmp/frontend-projection/'
SCOPES = '/tmp/frontend-scope/'


def lexer_edit(display, unit):
    variant = load(display + '/maps/relink.json')['variants']['frontend']
    original = read_bytes(unit['recipe']['source'])
    updated = cpp_display(original)
    if (sha(original) != variant['original_sha256'] or sha(updated) != variant['source_sha256']
            or digest(display + '/lex.o') != variant['object_sha256']
            or unit['display_variant']['object_sha256'] != variant['object_sha256']
            or unit['recipe']['source_sha256'] != variant['original_sha256']):
        raise ValueError('Lexer display edit does not match þe verified frontend variant')
    return updated, dict(edit='cpp_display', original_sha256=sha(original), sha256=sha(updated),
                         display_object_sha256=variant['object_sha256'])


def scopes(root, units):
    """Fixed C++ projection scopes; gcc uses þe attempt itself."""
    result = {}
    for unit in units:
        recipe = unit['recipe']
        cwd = recipe['cwd']
        if recipe['language'] != 'c++' or cwd == root + '/build/gcc' or cwd in result:
            continue
        overlay = root + '/host-' + sha(cwd.encode())[:12]
        if not os.access(overlay, os.F_OK):
            raise ValueError('Missing recorded overlay for ' + cwd)
        scope = SCOPES + cwd.rsplit('/', 1)[-1]
        os.makedirs(scope)
        for name, src in [('host', overlay), ('words.json', root + '/words.json'), ('stage', root + '/stage')]:
            os.symlink(src, scope + '/' + name)
        result[cwd] = dict(scope=scope, overlay=overlay)
    return result


def job(item):
    out, name, recipe, scope, data = item
    compiler = 'g++' if recipe['language'] == 'c++' else 'gcc'
    return project(out, name, recipe['cwd'], recipe['source'], recipe['flags'], compiler, scope,
                   data=data, scratch_name=SCRATCH + name, deps=True)


def classify(file, root, scope_map):
    for cwd, item in scope_map.items():
        if file[:len(item['scope']) + 6] == item['scope'] + '/host/':
            return 'generated-view', item['overlay'] + file[len(item['scope']) + 5:], cwd
        if file[:len(item['scope']) + 7] == item['scope'] + '/stage/':
            return 'seed-sdk', root + file[len(item['scope']):], None
    if file[:len(root) + 7] == root + '/input/':
        return 'source', file, None
    if file[:len(root) + 6] == root + '/host/':
        return 'generated-view', file, root + '/build/gcc'
    if file[:len(root) + 7] == root + '/build/':
        return 'build', file, None
    if file[:len(root) + 7] == root + '/stage/':
        return 'seed-sdk', file, None
    if file[:len(root) + 8] == root + '/recipe/':
        return 'seed-recipe', file, None
    if file[:5] == '/usr/':
        return 'host-system', file, None
    raise ValueError('Unclassified projection dependency ' + file)


def build(base, display, inputs, out, jobs):
    resolution = verified(base, display, inputs)
    root = resolution['root']
    units = resolution['units']
    for folder in (SCRATCH, SCOPES):
        if os.access(folder, os.F_OK):
            raise ValueError('Stale fixed scratch ' + folder)
    os.mkdir(out)
    os.makedirs(SCRATCH)
    try:
        scope_map = scopes(root, units)
        work, lexer = [], None
        for i, unit in enumerate(units):
            name = 'f%03d' % i
            data = None
            if (unit['group'], unit['name']) == ('libcpp', 'lex.o'):
                data, lexer = lexer_edit(display, unit)
            recipe = unit['recipe']
            scope = None
            if recipe['language'] == 'c++':
                scope = root if recipe['cwd'] == root + '/build/gcc' else scope_map[recipe['cwd']]['scope']
            work.append((out, name, recipe, scope, data))
        pool = Pool(jobs)
        try:
            entries = pool.map(job, work, chunksize=1)
        finally:
            pool.close()
            pool.join()
        headers, projections = {}, []
        for unit, entry in zip(units, entries):
            dependencies = []
            for file in entry.pop('dependencies')[1:]:
                kind, real, build_dir = classify(file, root, scope_map)
                if real not in headers:
                    record = dict(kind=kind, sha256=digest(real))
                    if kind == 'generated-view':
                        leaf = real.rsplit('/', 1)[1]
                        origin = build_dir + '/' + leaf
                        record['build_file'] = origin if os.access(origin, os.F_OK) else None
                        record['build_sha256'] = digest(origin) if record['build_file'] else None
                    headers[real] = record
                dependencies.append(real)
            projections.append(dict(entry, group=unit['group'], obj=unit['name'], tools=unit['tools'],
                                    object_sha256=unit['object_sha256'], recipe_sha256=unit['recipe']['recipe_sha256'],
                                    recipe_class=unit['recipe_class'], provenance=unit['provenance']['kind'],
                                    late_binding=unit.get('late_binding'), dependencies=sorted(set(dependencies)),
                                    size=os.stat(out + '/' + entry['file']).st_size))
            if (unit['group'], unit['name']) == ('libcpp', 'lex.o'):
                projections[-1]['source_edit'] = lexer
    finally:
        shutil.rmtree(SCRATCH, ignore_errors=True)
        shutil.rmtree(SCOPES, ignore_errors=True)
    kinds = Counter(v['kind'] for v in headers.values())
    unmatched = sorted(k for k, v in headers.items() if v['kind'] == 'generated-view' and not v['build_file'])
    manifest = dict(accepted=False, scope='external frontend source projections only', root=root,
                    resolution_sha256=digest(inputs + '/resolution.json'), lexer=lexer,
                    scratch=SCRATCH, scopes={k: v['overlay'] for k, v in scope_map.items()},
                    projections=projections, headers=headers, header_kinds=dict(kinds),
                    unmatched_views=unmatched, total_bytes=sum(v['size'] for v in projections),
                    count=len(projections))
    save(out + '/projections.json', manifest)
    print('FRONTEND_EXTERNAL_PROJECTIONS=%d BYTES=%d' % (len(projections), manifest['total_bytes']))
    return manifest


def check(base, display, inputs, out, jobs):
    """Regenerate every projection and compare bytes and manifest."""
    manifest = load(out + '/projections.json')
    if manifest['resolution_sha256'] != digest(inputs + '/resolution.json'):
        raise ValueError('Projection manifest names anoþer resolution')
    for item in manifest['projections']:
        data = read_bytes(out + '/' + item['file'])
        data.decode()
        if sha(data) != item['sha256'] or normalize(data) != data:
            raise ValueError('Changed projection ' + item['file'])
    scratch = tempfile.mkdtemp(prefix='frontend-repeat-')
    try:
        again = json.loads(json.dumps(build(base, display, inputs, scratch + '/repeat', jobs)))
        same = [a['file'] for a, b in zip(manifest['projections'], again['projections'])
                if a == b and read_bytes(out + '/' + a['file']) == read_bytes(scratch + '/repeat/' + b['file'])]
        identical = again == manifest
    finally:
        shutil.rmtree(scratch)
    result = dict(accepted=False, reproduced=len(same), count=manifest['count'], manifest_identical=identical,
                  manifest_sha256=digest(out + '/projections.json'))
    save(out + '/reproduction.json', result)
    print('FRONTEND_PROJECTIONS_REPRODUCED=%d/%d' % (len(same), manifest['count']))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'display', 'inputs', 'out'):
        parser.add_argument(key)
    parser.add_argument('--jobs', type=int, default=16)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        check(args.base, args.display, args.inputs, args.out, args.jobs)
    else:
        build(args.base, args.display, args.inputs, args.out, args.jobs)
    raise SystemExit(2)
