"""V-B.8 diagnostic: native GMP table generators.

A fresh offline guest builds gen-fac, gen-fib, gen-bases and gen-psqr from
þe verified gmp-6.1.0 archive wiþ þe native GCC and runs þem wiþ þe
seed's recorded configuration. Þe audit compares every output wiþ þe
inherited staged bytes, raw and canonical. Sources are staged canonically,
as in every guest, so text þe generators print is canonical as well; raw
differences are recorded, never removed. It replaces no inherited input
and accepts noþing.
"""
import argparse
import os
import re
import tarfile

from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import INVENTORY, put
from toolchain_sources import SOURCES, fetch
import toolchain_preprocess as tp

FIRST_RUN = 137
ARCHIVE = 'gmp-6.1.0.tar.bz2'
TOP = 'gmp-6.1.0'
INPUTS = ['gen-fac.c', 'gen-fib.c', 'gen-bases.c', 'gen-psqr.c', 'bootstrap.c', 'mini-gmp/mini-gmp.c',
          'mini-gmp/mini-gmp.h']
# Seed rules from gmp's Makefile: (program, libm, [(mode, output, staged paþ below build/gmp)]).
GENERATORS = [('gen-fac', False, [(None, 'fac_table.h', 'fac_table.h')]),
              ('gen-fib', False, [('header', 'fib_table.h', 'fib_table.h'), ('table', 'fib_table.c', None)]),
              ('gen-bases', True, [('header', 'mp_bases.h', 'mp_bases.h'), ('table', 'mp_bases.c', 'mpn/mp_bases.c')]),
              ('gen-psqr', True, [(None, 'perfsqr.h', 'mpn/perfsqr.h')])]
MAKE_VALUES = ('GMP_LIMB_BITS', 'GMP_NAIL_BITS', 'LIBM_FOR_BUILD')


def recorded_configuration(root):
    """Generator parameters recorded by þe seed's gmp configure."""
    text = read_bytes(root + '/build/gmp/Makefile').decode()
    values = {}
    for name in MAKE_VALUES:
        found = re.findall('^' + name + r' = (.*)$', text, re.M)
        if len(found) != 1:
            raise ValueError('Missing recorded value ' + name)
        values[name] = found[0].strip()
    if values['LIBM_FOR_BUILD'] != '-lm' or not values['GMP_LIMB_BITS'].isdigit() or \
            not values['GMP_NAIL_BITS'].isdigit():
        raise ValueError('Unexpected recorded generator configuration')
    return values


def staged_outputs(base, root):
    """Inherited generator outputs used by covered units, by staged file."""
    if digest(base + '/' + INVENTORY[0]) != INVENTORY[1]:
        raise ValueError('Changed evidence ' + INVENTORY[0])
    inventory = load(base + '/' + INVENTORY[0])
    found = {}
    for group in ('headers', 'sources'):
        for file, row in inventory[group].items():
            if row.get('producer') == 'GMP gen-* table programs':
                found[file] = row
    result = {}
    for file in found:
        name = '/'.join(p for p in file[len(root) + len('/build/gmp/'):].split('/') if p not in ('', '.'))
        parts = []
        for part in name.split('/'):
            if part == '..':
                parts.pop()
            else:
                parts.append(part)
        data = read_bytes(file)
        result[file] = dict(output='/'.join(parts), raw=sha(data), canonical_sha256=sha(normalize(data)))
    return result


def plan(base, number):
    if number < FIRST_RUN:
        raise ValueError('Generator runs use numbers from 137')
    for file, expected in tp.PINS.items():
        if digest(base + '/' + file) != expected:
            raise ValueError('Changed evidence ' + file)
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    values = recorded_configuration(root)
    item = [v for v in SOURCES if v[0] == ARCHIVE][0]
    record = fetch('/work/toolchain', item, offline=True)
    bundle = tarfile.open('/work/toolchain/' + ARCHIVE)
    members = {}
    try:
        for info in bundle:
            name = info.name[len(TOP) + 1:]
            if info.name[:len(TOP) + 1] == TOP + '/' and name in INPUTS:
                if name in members or not info.isfile():
                    raise ValueError('Unexpected archive member ' + info.name)
                members[name] = bundle.extractfile(info).read()
    finally:
        bundle.close()
    if set(members) != set(INPUTS):
        raise ValueError('Missing generator sources')
    files = {'gmp/' + k: normalize(v) for k, v in members.items()}
    origins = {'gmp/' + k: dict(kind='verified archive member', archive=ARCHIVE, sha256=sha(v))
               for k, v in members.items()}
    for name, data in files.items():
        tp.checked(name, data)
    staged = staged_outputs(base, root)
    produced = {out for _, _, runs in GENERATORS for _, out, _ in runs}
    paþs = {paþ: out for _, _, runs in GENERATORS for _, out, paþ in runs if paþ}
    for file, row in staged.items():
        if row['output'] not in paþs:
            raise ValueError('Unplanned generator output ' + file)
        row['product'] = paþs[row['output']]
    source = dict(accepted=False, installation=base + '/native-pair-2',
                  frontends=tp.native_tools(base + '/native-pair-2'),
                  generate=dict(number=number, archive=record, configuration=values,
                                generators=[dict(program=p, libm=m, runs=[dict(mode=a, output=o, staged=s)
                                                                          for a, o, s in r])
                                            for p, m, r in GENERATORS],
                                products=sorted(produced), staged=staged),
                  pins=dict(tp.PINS, **{INVENTORY[0]: INVENTORY[1]}),
                  projections=[dict(file=k, sha256=sha(v), origins=[origins[k]]) for k, v in sorted(files.items())])
    return source, files


def steps(source):
    values = source['generate']['configuration']
    numbers = values['GMP_LIMB_BITS'] + ' ' + values['GMP_NAIL_BITS']
    result = []
    for row in source['generate']['generators']:
        program = row['program']
        libm = ' ' + values['LIBM_FOR_BUILD'] if row['libm'] else ''
        result.append(['BUILD', 'd=/src/repro && /usr/bin/gcc $d/gmp/' + program + '.c -o ' + program + libm +
                       ' 2>> compile.log', 'compile.log'])
        for run in row['runs']:
            mode = run['mode'] + ' ' if run['mode'] else ''
            result.append(['GENERATE', './' + program + ' ' + mode + numbers + ' > ' + run['output'] +
                           ' 2>> run.log', run['output'] + ' run.log'])
    for _, cmd, _ in result:
        if len(cmd.encode()) > 840 or normalize(cmd.encode()) != cmd.encode():
            raise ValueError(cmd)
    return result


def prepare(base, run, number):
    source, files = plan(base, number)
    os.mkdir(run)
    for name, data in files.items():
        put(run + '/inputs/' + name, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def differing_lines(native, staged):
    a, b = native.split(b'\n'), staged.split(b'\n')
    if len(a) != len(b):
        return None
    return [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]


def audit(base, run, number):
    source, outputs = session(base, run)
    expected, inputs = plan(base, number)
    if source != expected:
        raise ValueError('Changed generator recipe')
    tp.check_image(run, source, inputs)
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    records = {}
    for file, row in source['generate']['staged'].items():
        native = outputs[row['product']]
        staged = read_bytes(file)
        if sha(staged) != row['raw']:
            raise ValueError('Changed staged output ' + file)
        lines = differing_lines(native, staged)
        records[file] = dict(product=row['product'], native_sha256=sha(native),
                             native_canonical=normalize(native) == native,
                             raw_matched=sha(native) == row['raw'],
                             canonical_matched=sha(native) == row['canonical_sha256'],
                             raw_differing_lines=lines,
                             raw_differences_are_glyphs=lines is not None and all(
                                 normalize(staged.split(b'\n')[i - 1]) == native.split(b'\n')[i - 1]
                                 for i in lines))
    products = {k: dict(sha256=sha(outputs[k]), size=len(outputs[k])) for k in source['generate']['products']}
    compile_log = outputs['compile.log'].decode(errors='replace')
    run_log = outputs['run.log'].decode(errors='replace')
    distinct = {v['product'] for v in records.values()}
    passed = (all(v['canonical_matched'] and v['native_canonical'] for v in records.values())
              and not run_log and len(distinct) == 5)
    report = dict(accepted=False, generate_passed=passed, root=root, staged=records, products=products,
                  compile_log=compile_log, run_log=run_log, staged_files=len(records),
                  distinct_outputs=sorted(distinct),
                  raw_matched=sum(v['raw_matched'] for v in records.values()),
                  canonical_matched=sum(v['canonical_matched'] for v in records.values()),
                  inputs_sha256=digest(run + '/inputs/projections.json'),
                  session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    file = run + '/guest/generate-audit.json'
    if os.access(file, os.F_OK):
        if load(file) != report:
            raise ValueError('Changed generator audit')
    else:
        save(file, report)
    print('GENERATE_PASSED=' + str(passed))


def dry_run(base, number):
    source, files = plan(base, number)
    for key, cmd, products in steps(source):
        print(key, cmd, products)
    print(number, len(files), len(source['generate']['staged']), source['generate']['configuration'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run', nargs='?')
    parser.add_argument('number', type=int, nargs='?')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', type=int)
    args = parser.parse_args()
    if args.dry_run is not None:
        dry_run(args.base, args.dry_run)
    else:
        (audit if args.audit else prepare)(args.base, args.run, args.number)
    raise SystemExit(2)
