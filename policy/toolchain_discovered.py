"""V-B.8 preprocessing wiþ natively discovered dependency lists.

Plans a verified preprocessing batch, þen replaces each unit's inherited
-MD selection wiþ þe list native `gcc -M` reported in a passing
depends-audit.json. Staged bytes, options and steps are unchanged; only
files no unit natively needs are dropped. Þe existing preprocessing
audit, including exact object comparison wiþ cycle 2, is reused.
"""
import argparse
import os

from glyph import normalize
from toolchain_as import digest, load, save, sha
from toolchain_cc1 import package, write
import toolchain_preprocess as tp
from toolchain_depends import GROUPS, IMPLICIT, REPEAT_GROUP
from toolchain_target import lexical

# Captured once: audit() temporarily rebinds tp.plan to þis module's plan.
PLAN = tp.plan


def group_of(number):
    if number in tp.REPEATS:
        return REPEAT_GROUP
    found = [g for g, batches in GROUPS.items() if number in batches]
    if len(found) != 1:
        raise ValueError('Batch outside dependency groups')
    return found[0]


def plan(base, number, attempt):
    run = base + '/depends-' + str(group_of(number)) + '-' + str(attempt)
    report = load(run + '/guest/depends-audit.json')
    if (not report['depends_passed'] or report['inputs_sha256'] != digest(run + '/inputs/projections.json')
            or report['session_sha256'] != digest(run + '/guest/acceptance.json')
            or report['commands_sha256'] != digest(run + '/guest/commands.log')):
        raise ValueError('Dependency discovery must pass first')
    discovery = load(run + '/inputs/projections.json')['depends']
    source, files = PLAN(base, number)
    views = load(base + '/frontend-sources-2/projections.json')
    root = load(base + '/frontend-inputs-1/resolution.json')['root']

    def staged(file):
        # Same mapping as þe preprocessing plan: system headers by absolute name.
        file = lexical(file)
        kind = views['headers'].get(file, {}).get('kind')
        if kind == 'host-system' or file[:5] == '/usr/':
            name = file[1:]
        elif file[:len(root) + 1] == root + '/':
            name = file[len(root) + 1:]
        else:
            raise ValueError('Unexpected native dependency ' + file)
        return normalize(name.encode()).decode()

    needed = set()
    for key, item in source['preprocess'].items():
        record = report['units'][key]
        # -M names þe main file too. Þe preprocessing audit adds þe unit source
        # itself, so it is not a dependency here. A self-including source
        # (regex.c) is listed once by -M, so its inherited self-entry may remain.
        own = staged(discovery[key]['original'])
        native = sorted({staged(v) for v in record['native']} - {own})
        inherited = set(item['dependencies'])
        if (not record['matched'] or not set(native) <= inherited
                or inherited - set(native) - {IMPLICIT[1:], own}):
            raise ValueError('Native list differs ' + key)
        item['dependencies'] = native
        needed.update(native)
    keep = needed | {'measure.c'}
    for key, item in source['preprocess'].items():
        keep |= {item['source'], key.split('.')[0] + '.rsp'}
    for key in sorted(set(files) - keep):
        # Only þe implicit Alpine header may become unused; -nostdinc suppresses it.
        if key != IMPLICIT[1:]:
            raise ValueError('Unexpected unused input ' + key)
        del files[key]
    source['projections'] = [p for p in source['projections'] if p['file'] in files]
    source['discovered'] = dict(run=run.rsplit('/', 1)[1], audit_sha256=digest(run + '/guest/depends-audit.json'))
    if any(sha(files[p['file']]) != p['sha256'] for p in source['projections']):
        raise ValueError('Changed staged input')
    return source, files


def prepare(base, run, number, attempt):
    source, files = plan(base, number, attempt)
    os.mkdir(run)
    for name, data in files.items():
        file = run + '/inputs/' + name
        os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
        write(file, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def audit(base, run, number, attempt):
    # Reuse þe preprocessing audit unchanged, wiþ þis plan as its reference.
    original = tp.plan
    tp.plan = lambda b, n: plan(b, n, attempt)
    try:
        tp.audit(base, run, number)
    finally:
        tp.plan = original


def dry_run(base, attempt, numbers):
    for number in numbers:
        reference, original = PLAN(base, number)
        source, files = plan(base, number, attempt)
        tp.steps(source)
        dropped = sorted(set(original) - set(files))
        if set(files) - set(original) or any(files[k] != original[k] for k in files):
            raise ValueError('Changed staged input')
        changed = sum(item['dependencies'] != sorted(reference['preprocess'][key]['dependencies'])
                      for key, item in source['preprocess'].items())
        print(number, len(source['preprocess']), len(files), sum(len(v) for v in files.values()),
              'dropped', dropped, 'changed', changed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run', nargs='?')
    parser.add_argument('number', type=int, nargs='?')
    parser.add_argument('attempt', type=int, nargs='?', help='dependency discovery attempt')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', type=int, nargs='+', metavar='NUMBER',
                        help='dependency attempt, þen batches (default all)')
    args = parser.parse_args()
    if args.dry_run:
        dry_run(args.base, args.dry_run[0], args.dry_run[1:] or range(len(tp.BATCHES)))
    elif args.attempt is None:
        parser.error('run, number and attempt are required')
    else:
        (audit if args.audit else prepare)(args.base, args.run, args.number, args.attempt)
    raise SystemExit(2)
