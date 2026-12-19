"""Trace external gengtype inputs and outputs before attempting native replacement."""
import json
import os
import sys
from bootstrap_port import source
from glyph import normalize
from toolchain_as import digest, read_bytes, save, sha
from toolchain_generator import host_view
from toolchain_consume import INDEX, manifest, pinned
from toolchain_consumer_inventory import INHERITED
from toolchain_target import lexical

SEED = '1e060c2a31eb3a3b90413aa285592bece34aa8da358180dc438102a61a6e4293'
LIST = '5d9f8458f6ed5954d7d39f5b56eb81f40b9e57e38af81b28c32005e78122fa61'
STATE = 'c0aa929427b24b517b5480f79ce90659b28945372a2c404cb2bf1ec3f532ec47'


def trace(base, dest):
    seed = manifest(base, 'seed-23/attempt.json', SEED)
    inherited = manifest(base, 'inherited-inputs-4.json', INHERITED)
    root = seed['attempt_directory']
    src = root + '/input/gcc-9.5.0/'
    build = root + '/build/gcc/'
    location = 'seed-23/generator/'
    report = manifest(base, location + 'report.json', seed['generator']['report_sha256'])
    folder = report['attempt_directory'] + '/'
    if (not report['generation_complete'] or report['inherited_build'] != root + '/build'
            or folder != root + '/generator/' or os.access(dest, os.F_OK)):
        raise ValueError('Unexpected external generator')
    hooks = {r['name']: r for r in seed['source_edits'] + seed['input_enforcement_edits']}
    edits = {}
    for file, row in inherited['sources'].items():
        if row['kind'] != 'edited-source':
            continue
        name = file[len(src):]
        hook = hooks[name]
        if file != src + name or hook['original_sha256'] != row['pinned_member'] or hook['sha256'] != row['sha256']:
            raise ValueError('Changed edit chain ' + name)
        pinned(file, row['sha256'])
        edits[name] = dict(unit=row['unit'], original=row['pinned_member'], retained=row['sha256'])
    if len(edits) != 10:
        raise ValueError('Changed edit count')
    pins = manifest(base, 'continuation-26.json', INDEX)['sha256']
    native = 'awkprobe-147-39/guest/artifacts/options.h'
    header = pinned(base + '/' + native, pins[native])
    order, rows, seen = [], [], {}
    for line in pinned(build + 'gtyp-input.list', LIST).decode().splitlines():
        if not line:
            continue
        if line[:1] == '[':
            order.append(line)
            continue
        row = report['inputs'][len(rows)]
        original = lexical(line if line[:1] == '/' else build + line)
        name = original[len(src):] if original[:len(src)] == src else 'generated/' + line
        canonical = normalize(name.encode()).decode()
        if (row['name'] != canonical or row['canonical_name'] != canonical or
                seen.setdefault(canonical, name) != name):
            raise ValueError('Ambiguous generator input')
        view = folder + 'view/' + canonical
        data = source(pinned(original, row['sha256']), True)
        if data != pinned(view, row['view_sha256']):
            raise ValueError('Changed generator input projection ' + name)
        if name == 'generated/options.h' and data != header:
            raise ValueError('Native options header differs')
        order.append(view)
        rows.append(dict(row, original_name_sha256=sha(name.encode()), edited=name in edits))
    if (len(rows) != len(report['inputs']) or 'generated/options.h' not in seen or
            digest(folder + 'inputs.list') != sha(('\n'.join(order) + '\n').encode())):
        raise ValueError('Changed generator order')
    for item in report['inherited_objects']:
        pinned(item['name'], item['sha256'])
    for i, cmd in enumerate(report['commands']):
        if cmd['status']:
            raise ValueError('Failed retained command')
        for stream in ('stdout', 'stderr'):
            pinned(base + '/' + location + str(i) + '.' + stream, cmd[stream + '_sha256'])
    state = pinned(base + '/' + location + 'state', STATE)
    if source(state) != pinned(folder + 'state', STATE):
        raise ValueError('Changed generator state')
    planted = {r['name']: r for r in seed['generator']['planted']}
    if len(planted) != len(report['outputs']):
        raise ValueError('Missing planted output')
    words = {k.encode(): v.encode() for k, v in json.loads(read_bytes(root + '/words.json'))}
    output_names = set()
    for item in report['outputs']:
        name = item['name']
        data = pinned(base + '/' + location + 'canonical/' + name, item['sha256'])
        target = planted[name]
        private = host_view(name.encode(), words)
        if normalize(private).decode() != target['build_name'] or private in output_names:
            raise ValueError('Ambiguous planted output')
        output_names.add(private)
        target['private_name_sha256'] = sha(private)
        if (data != pinned(folder + 'output/' + name, item['sha256']) or
                data != pinned(build + private.decode(), target['sha256'])):
            raise ValueError('Changed generator output ' + name)
    save(dest, dict(accepted=False, native_generation=False, seed=SEED, report=seed['generator']['report_sha256'],
                    edits=edits, inputs=rows, order=order, unique_inputs=len(seen), list_sha256=LIST,
                    state_sha256=STATE, native_header=native, objects=report['inherited_objects'],
                    commands=report['commands'], outputs=planted))
    print('EDITED', len(edits), 'INPUTS', len(rows), 'UNIQUE', len(seen), 'OUTPUTS', len(planted))


if __name__ == '__main__':
    trace(*sys.argv[1:])
    raise SystemExit(2)
