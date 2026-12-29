"""Bind pinned generator sessions to selected native frontend batches."""
import re
from toolchain_as import sha
from toolchain_consume import COMPARE, manifest, pinned
from toolchain_conditions import replay
from toolchain_md_inputs import add_machine
import toolchain_preprocess as tp
import toolchain_rtl as rtl

INDEX = '952edcc03fc237f89d185a6743bcc48425b2a95bb2555d0eff93a13317e0dc66'
PATTERN_INDEX = '9fef152343467fe4c310998ce7366c90f1852ccc82c48ecb43953866d6a8ade0'
PATTERNS = {120: ('generic-match.c', 'f152.ii'), 124: ('gimple-match.c', 'f165.ii')}
RUNS = {
    52: ('rtl-218-81', ('tm-preds.h', 'tm-constrs.h', 'insn-preds.c')),
    54: ('rtl-222-86', ('insn-attr.h', 'insn-attr-common.h', 'insn-config.h', 'insn-target-def.h')),
    55: ('rtl-224-88', ('insn-flags.h', 'insn-codes.h', 'insn-opinit.h', 'insn-opinit.c')),
    56: ('rtl-226-91', ('insn-emit.c', 'insn-extract.c')),
    57: ('rtl-228-93', ('insn-attrtab.c', 'insn-dfatab.c', 'insn-latencytab.c')),
    58: ('rtl-230-95', ('insn-output.c',)),
    59: ('rtl-232-97', ('insn-automata.c',)),
    60: ('rtl-234-100', ('insn-recog.c',))}
FOCUS = {35: ('insn-opinit.c', 'insn-preds.c'), 121: ('insn-target-def.h',),
         91: ('insn-attrtab.c',), 101: ('insn-dfatab.c', 'insn-latencytab.c'),
         118: ('insn-output.c',), 119: ('insn-automata.c',), 122: ('insn-recog.c',),
         123: ('insn-emit.c',), 125: ('insn-extract.c',)}


def audit(base, number, outputs):
    if number == 246:
        import toolchain_match as match
        return rtl.execution_audit(outputs, match.REFERENCE, match.statistics(base))
    if number == 218:
        return rtl.execution_audit(outputs)
    batch = rtl.generation(number)
    if number == 222:
        return rtl.execution_audit(outputs, batch.REFERENCE)
    if number == 224:
        return batch.execution_audit(outputs)
    return batch.execution_audit(base, outputs)


def inventory(base, batch):
    root = manifest(base, 'frontend-inputs-1/resolution.json', tp.PINS['frontend-inputs-1/resolution.json'])['root']
    external = manifest(base, 'external-inputs-1.json', tp.PINS['external-inputs-1.json'])
    products = manifest(base, 'preprocess-compare-6.json', COMPARE)['products']
    selected = {}
    for unit in external['units']:
        key = unit['file']
        if key not in products or not any(re.fullmatch('preprocess-%d-[0-9]+' % batch, v)
                                          for v in products[key]['runs']):
            continue
        selected[key] = set(unit['dependencies']) | {unit['source']}
    mapping = {}
    for _, names in RUNS.values():
        for name in names:
            prefix = 'host/' if name[-2:] == '.h' else 'build/gcc/'
            full = root + '/' + prefix + name
            if any(full in nameset for nameset in selected.values()):
                mapping[name] = (prefix + name, external['headers'].get(full))
    if batch in PATTERNS:
        name, unit = PATTERNS[batch]
        relative = 'build/gcc/' + name
        if set(selected) != {unit} or root + '/' + relative not in selected[unit]:
            raise ValueError('Missing pattern consumer')
        mapping[name] = (relative, None)
    elif not set(FOCUS[batch]).issubset(mapping):
        raise ValueError('Missing machine consumer')
    return mapping, set(selected)


def add_products(base, batch, native):
    add_machine(base, native)
    mapping, units = inventory(base, batch)
    index = PATTERN_INDEX if batch in PATTERNS else INDEX
    for i in range(62 if batch in PATTERNS else 60, 51, -1):
        pins = manifest(base, 'continuation-%d.json' % i, index)['sha256']
        if i > 52:
            index = pins['continuation-%d.json' % (i-1)]
        if i == 62:
            run, names = 'rtl-246-104', (PATTERNS[batch][0],)
        elif i in RUNS:
            run, names = RUNS[i]
        else:
            continue
        wanted = set(names).intersection(mapping)
        if not wanted:
            continue
        number = int(run.split('-')[1])
        source, _, outputs = replay(base, run, pins, lambda out, _: audit(base, number, out))
        if source['rtl']['number'] != number:
            raise ValueError('Wrong machine generation')
        for name in sorted(wanted):
            relative, header = mapping[name]
            key = run + '/guest/artifacts/' + name
            data = tp.checked(name, pinned(base + '/' + key, pins[key]))
            original = sha(outputs.get('tmp-' + name[5:], data))
            if name[-2:] == '.h':
                if header['build_sha256'] != original:
                    raise ValueError('Mismatched machine header origin')
                original = header['sha256']
            if relative in native or data != outputs[name]:
                raise ValueError('Conflicting machine input')
            native[relative] = dict(name=name, artifact=key, data=data, original=original)
    return set(mapping) | {'insn-constants.h'}, units


def check(selection, expected):
    names, units = expected
    used = selection['used']
    found = {row['product'] for row in selection['targets'].values()
             if row['artifact'][:4] in ('rtl-', 'mach')}
    batch = selection['batch']
    if batch in PATTERNS:
        name, unit = PATTERNS[batch]
        if units != {unit} or name not in used.get(unit, []):
            raise ValueError('Wrong pattern unit')
        focus = {name}
    else:
        focus = set(FOCUS[batch])
    if (found != names or set(used) != units or not focus.issubset(found)
            or not found.issubset({v for items in used.values() for v in items})):
        raise ValueError('Changed machine product selection')
    selection['machine_index'] = PATTERN_INDEX if batch in PATTERNS else INDEX
