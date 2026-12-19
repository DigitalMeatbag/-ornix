"""Inspect inherited configuration inputs for staged frontend units."""
import os
import sys
from toolchain_as import save, sha
from toolchain_consume import ROUTES_INDEX, manifest, pinned
from toolchain_preprocess import PINS

TARGET = 'x86_64-pc-linux-musl'
CPP = TARGET + '/libstdc++-v3/include/'
MAKE = 'gcc/Makefile'
RECIPES = {
    'auto-host.h': ('configure probes', 'gcc/config.status', b'auto-host.h:config.in', 'gcc/config.in'),
    'gmp.h': ('configure substitutions', 'gmp/config.status', b'gmp.h:gmp-h.in', 'gmp/gmp-h.in'),
    'gstdint.h': ('configure command', 'libdecnumber/config.status', b'"gstdint.h":C)', None),
    'bversion.h': ('version recipe', MAKE, b's-bversion: BASE-VER', 'gcc/BASE-VER'),
    'c++config.h': ('configured SDK recipe', CPP + 'Makefile', b'/c++config.h: ${CONFIG_HEADER}',
                    'libstdc++-v3/include/bits/c++config')}
for header in ('config.h', 'tm.h', 'tm_p.h'):
    RECIPES[header] = ('configured wrapper', MAKE, b'/mkconfig.sh ' + header.encode(), 'gcc/mkconfig.sh')

FILES = {
    MAKE: '9a9c2a05ccc41f0eea132142051e73a3b9ee09496abc8ba85f20702a5e01cbf0',
    'gcc/config.status': '3dd0898f19692c776e48fb981625023d33123c8d359b5c796206abbd4d652db2',
    'gmp/config.status': 'd60a0bdd447e6054e66602e90eb25eaebcb5ee358e79fbee28a3c3b86090f1b3',
    'libdecnumber/config.status': '07baf85431f809ecbf77d8bd11072f0a6bd9b993e3f052460476f5b701965bb2',
    CPP + 'Makefile': '92eb2509e70b92087cd3bb24c327113d1e730ca53a1ab901272ffd76b2a4d91d',
    'gcc/mkconfig.sh': '6a32efdd580f1f7934349558a3426fc1f37f794074c81c0b605b1483bee5fc8c',
    'gcc/BASE-VER': 'c073f1444bd5b84e8b30b29389ecd55c16ffd778c0c899d5eb60893063342a80',
    'gcc/config.in': '175ee2619cf0600a7f5824e597cb1fb23e05a731c9d1f7abc0294cf97901549b',
    'gmp/gmp-h.in': 'c80d435819f513f35e95e8206c21b9d11e432274bc4ce98604458185316d825f',
    'libstdc++-v3/include/bits/c++config': 'bbbae2072a7bade4b6f09d8b8a12e5f264a8c766a0b3273597b25495e875dc8e'}


def version_header(data):
    parts = data.strip().split(b'.')
    if len(parts) != 3 or not all(n.isdigit() for n in parts):
        raise ValueError('Invalid GCC version')
    return (b'#define BUILDING_GCC_MAJOR %s\n#define BUILDING_GCC_MINOR %s\n'
            b'#define BUILDING_GCC_PATCHLEVEL %s\n'
            b'#define BUILDING_GCC_VERSION (BUILDING_GCC_MAJOR * 1000 + BUILDING_GCC_MINOR)\n') % tuple(parts)


def inventory(base, dest):
    if os.access(dest, os.F_OK):
        raise ValueError('Retained inventory')
    pins = manifest(base, 'continuation-29.json', ROUTES_INDEX)['sha256']
    prior = manifest(base, 'consumers-29.json', pins['consumers-29.json'])
    key = 'frontend-sources-2/projections.json'
    views = manifest(base, key, PINS[key])
    key = 'external-inputs-1.json'
    units = manifest(base, key, PINS[key])['units']
    root = views['root']
    build = root + '/build/'
    rows = {}
    for file, users in prior['routes']['configure or configuration script'].items():
        name = file.split('/')[-1]
        kind, recipe, marker, template = RECIPES[name]
        info = views['headers'][file]
        data = pinned(file, info['sha256'])
        actual = sorted(u['file'] for u in units if u['file'] in prior['staged'] and file in u['dependencies'])
        origin = info.get('build_file', file)
        if name == 'c++config.h':
            origin = build + CPP + TARGET + '/bits/' + name
        if (name in rows or users != actual or not users or
                data != pinned(origin, info.get('build_sha256', info['sha256'])) or
                marker not in pinned(build + recipe, FILES[recipe])):
            raise ValueError('Configuration provenance mismatch')
        if template:
            raw = pinned(root + '/input/gcc-9.5.0/' + template, FILES[template])
            if name == 'bversion.h' and version_header(raw) != data:
                raise ValueError('Version header mismatch')
        rows[name] = dict(kind=kind, recipe=recipe, template=template, users=users,
                          view=file, origin=origin, sha256=sha(data))
    if set(rows) != set(RECIPES):
        raise ValueError('Incomplete configuration inventory')
    save(dest, dict(accepted=False, native=False, index=ROUTES_INDEX, files=FILES, headers=rows))
    print({n: len(r['users']) for n, r in rows.items()})


if __name__ == '__main__':
    inventory(*sys.argv[1:])
    raise SystemExit(2)
