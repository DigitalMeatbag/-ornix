"""V-B.8 diagnostic: combine native dependency discovery audits.

Each run must hold a depends-audit.json bound to its retained session,
inputs and commands. Units are counted once. Þe report compares native
`gcc -M` lists wiþ þe inherited -MD lists, which are never edited.
"""
import argparse
import sys

from toolchain_as import digest, load, save
from toolchain_depends import IMPLICIT


def combine(base, runs):
    covered = set(load(base + '/preprocess-compare-6.json')['products'])
    units, sessions, repeats = {}, {}, {}
    for run in runs:
        folder = base + '/' + run
        report = load(folder + '/guest/depends-audit.json')
        if (report['inputs_sha256'] != digest(folder + '/inputs/projections.json')
                or report['session_sha256'] != digest(folder + '/guest/acceptance.json')
                or report['commands_sha256'] != digest(folder + '/guest/commands.log')):
            raise ValueError('Changed dependency session ' + run)
        sessions[run] = dict(depends_passed=report['depends_passed'], units=len(report['units']),
                             audit_sha256=digest(folder + '/guest/depends-audit.json'))
        for key, record in report['units'].items():
            if key not in covered:
                raise ValueError('Uncovered unit ' + key)
            row = dict(run=run, matched=record['matched'], wait_status=record['wait_status'],
                       native=len(record.get('native', [])), only_external=record.get('only_external'),
                       only_native=record.get('only_native'), shadows=record.get('shadows'),
                       includer_relative=record.get('includer_relative'), stderr=record['stderr'],
                       rule_sha256=record['rule_sha256'], max_rss_kib=record['usage']['max_rss_kib'],
                       seconds=record['usage']['seconds'])
            if key in units:
                repeats.setdefault(key, [units[key]]).append(row)
            else:
                units[key] = row
    matched = sorted(k for k, v in units.items() if v['matched'])
    implicit = sorted(k for k, v in units.items() if v['matched'] and v['only_external'] == [IMPLICIT])
    differing = {k: v for k, v in sorted(units.items()) if not v['matched']}
    repeat_rows = {k: dict(identical_rules=len({r['rule_sha256'] for r in v}) == 1,
                           runs=[r['run'] for r in v]) for k, v in sorted(repeats.items())}
    return dict(accepted=False, scope='V-B.8 native dependency discovery for covered units',
                covered=len(covered), discovered=len(units), matched=len(matched),
                implicit_only=len(implicit), missing=sorted(covered - set(units)),
                differing=differing, repeats=repeat_rows, sessions=sessions,
                max_rss_kib=max([v['max_rss_kib'] for v in units.values()] or [0]),
                max_seconds=max([v['seconds'] for v in units.values()] or [0]),
                units=units)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output')
    parser.add_argument('runs', nargs='+')
    args = parser.parse_args()
    result = combine(args.base, args.runs)
    save(args.output, result)
    print({k: result[k] for k in ('covered', 'discovered', 'matched', 'implicit_only')},
          'differing', len(result['differing']), 'repeats', len(result['repeats']))
    sys.exit(2)
