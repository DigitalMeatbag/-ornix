"""Offline fixed make recipes for native parameter and tree generation."""
import argparse
import os
from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
from toolchain_gencheck import DEFS
import toolchain_preprocess as tp

PROFILE = '178f30aa157061bad49ac3ef52caf4d8d7b896900b4cc800839bd8c1d88b7159'
MAKE = 'a5d3a2f2e004f4986e70edd669ec15dd2d642c50ad3a37a858cc8ae6bea7932b'
PRODUCTS = {
    'params.list': '87ae320e78095f786576f455987a4dfa6698c5ae703ebb2bdbdf0b6f8fdd1487',
    'params.options': '9847fc72b3d36ca93289dcb94de16b7a5f63eefaf992c6d7bf1065525626816f',
    'all-tree.def': '8f61943df83556104d42c961a59cfef5c493cfcb81b38d99cbb1b2d36d3d994a',
}
RECIPE = """all:
	/usr/bin/gcc -E -nostdinc /src/repro/params-list.h > list.i
	./recipe params < list.i > params.list
	/usr/bin/gcc -E -nostdinc /src/repro/params-options.h > options.i
	./recipe params < options.i > params.options
	./recipe tree < /src/repro/languages > languages.def
	cat /src/repro/base.def languages.def > all-tree.def
"""


def pinned(file, expected):
    data = read_bytes(file)
    if sha(data) != expected:
        raise ValueError('Changed input ' + file)
    return data


def inputs(base):
    profile = base + '/script-profile-2.json'
    pinned(profile, PROFILE)
    spec = load(profile)
    file = base + '/regen-plan-2.json'
    pinned(file, spec['gcc_plan_sha256'])
    plan = load(file)
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    prefix = root + '/input/gcc-9.5.0/gcc/'
    if plan['inherited_language_selection'] != [prefix + n for n in DEFS[2:]]:
        raise ValueError('Changed language selection')
    pinned(root + '/build/gcc/Makefile', plan['makefile_sha256'])
    return root, spec, plan


def projected(root, plan, name):
    row, = [v for v in plan['archive_inputs'] if v['file'] == 'gcc/' + name]
    raw = pinned(root + '/input/' + row['member'], row['raw_sha256'])
    return tp.checked(name, normalize(raw), row['canonical_sha256'])


def prepare_inputs(base, number):
    if number < 144:
        raise ValueError('Reserved run')
    root, spec, plan = inputs(base)
    refs = {n: normalize(pinned(root + '/build/gcc/' + n, h)) for n, h in PRODUCTS.items()}
    files = {n: projected(root, plan, n) for n in ('params-list.h', 'params-options.h', 'params.def')}
    files.update({'Recipe': RECIPE.encode(),
                  'languages': ''.join('#include "/src/repro/gcc/%s"\n' % n for n in DEFS[2:]).encode(),
                  'base.def': b'#include "tree.def"\nEND_OF_BASE_TREE_CODES\n#include "c-family/c-common.def"\n'})
    for n in ('recipe.c', 'make-utf8.h'):
        files[n] = read_bytes('/repo/guest/' + n)
    for n, data in files.items():
        tp.checked(n, data)
    make = pinned(base + '/makebuild-143-35/guest/artifacts/make-native', MAKE)
    if not elf_record('make-native', make, 2, ['main'], [])['passed']:
        raise ValueError('Make audit failed')
    files['make-native'] = make
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  recipe=dict(number=number, profile=PROFILE, configuration='inherited', make=MAKE,
                              original=PRODUCTS, canonical={n: sha(d) for n, d in refs.items()}),
                  projections=[dict(file=n, sha256=sha(d)) for n, d in sorted(files.items())])
    return source, files, refs


def steps(source):
    return [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/recipe.c -o recipe 2> cc.log', 'recipe cc.log'],
            ['REJECT', 'if ./recipe -f > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi', 'reject.log'],
            ['GENERATE', './recipe > make.log 2>&1', 'make.log list.i options.i languages.def ' + ' '.join(PRODUCTS)]]


def audit(base, run, number):
    actual, outputs = session(base, run)
    source, files, refs = prepare_inputs(base, number)
    if actual != source:
        raise ValueError('Changed recipe')
    tp.check_image(run, source, files)
    elf = elf_record('recipe', outputs['recipe'], 2, ['main'], [])
    comparisons = {n: dict(expected=sha(d), actual=sha(outputs[n]), identical=d == outputs[n])
                   for n, d in refs.items()}
    for n in ('list', 'options'):
        raw = tp.checked(n + '.i', outputs[n + '.i'])
        filtered = b''.join(line + b'\n' for line in raw.split(b'\n') if line and line[:1] != b'#')
        if filtered != outputs['params.' + n]:
            raise ValueError('Unexpected CPP filtering')
    logs = {n: len(outputs[n]) for n in ('cc.log', 'make.log', 'reject.log')}
    passed = (elf['passed'] and not any(logs.values()) and all(r['identical'] for r in comparisons.values())
              and files['base.def'] + outputs['languages.def'] == refs['all-tree.def'])
    dest = run + '/guest/recipe-audit.json'
    if os.access(dest, os.F_OK):
        raise ValueError('Retained audit')
    save(dest, dict(accepted=False, recipe_passed=passed, tools_installed=False, comparisons=comparisons,
                    artifact=elf, diagnostics=logs, recipe=source['recipe'],
                    session_sha256=digest(run + '/guest/acceptance.json')))
    print('RECIPE_PASSED', passed, comparisons)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    a = parser.parse_args()
    if a.audit:
        audit(a.base, a.run, a.number)
    else:
        source, files, refs = prepare_inputs(a.base, a.number)
        if a.dry_run:
            print(source['recipe'], steps(source))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
