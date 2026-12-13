"""Diagnose projection differences, including filenames in unused expressions.

Keep þis separate from exact object and repeat comparisons. Never adapt
guest bytes before compilation or use a diagnostic match as acceptance.
"""
import argparse
import json
import re

from c import canonical_c
from cxx import canonical_cxx
from glyph import normalize
from toolchain_preprocess import PINS
from toolchain_preprocess_compare import read, sha, transport


def lines(data):
    return [line.strip() for line in data.splitlines()
            if line.strip() and not re.match(rb'^# [0-9]+(?: |$)', line)]


def differences(native, external, cpp):
    expected = lines(external)
    adapted = lines(normalize((canonical_cxx if cpp else canonical_c)(native)))
    result = dict(raw=native == external, trimmed=lines(native) == expected,
                  adapted=adapted == expected)
    if adapted != expected:
        pos = next((i for i, pair in enumerate(zip(adapted, expected)) if pair[0] != pair[1]),
                   min(len(adapted), len(expected)))
        result.update(first_difference=pos + 1, native_lines=len(adapted), external_lines=len(expected))
    return result


def diagnose(base, runs):
    name = 'frontend-sources-2/projections.json'
    manifest = read(base + '/' + name)
    if sha(manifest) != PINS[name]:
        raise ValueError('Changed projection index')
    views = {item['file']: item for item in json.loads(manifest)['projections']}
    results = {}
    for run in runs:
        report, files, session = transport(base, run, 'source-audit')
        units = {}
        for key, item in report['objects'].items():
            view = views[key]
            external = read(base + '/frontend-sources-2/' + key)
            if (view['late_binding'] or sha(external) != view['sha256']
                    or item['external_sha256'] != view['sha256']
                    or sha(files[key]) != item['preprocessing_sha256']):
                raise ValueError('Changed intermediate ' + key)
            units[key] = differences(files[key], external, key[-3:] == '.ii')
            if not units[key]['adapted']:
                print(run, key, units[key])
        results[run] = dict(session=session, source_passed=report['source_passed'], units=units)
    return dict(accepted=False, runs=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output')
    parser.add_argument('runs', nargs='+')
    args = parser.parse_args()
    report = diagnose(args.base, args.runs)
    stream = open(args.output, 'x', encoding='utf8')
    try:
        json.dump(report, stream, indent=2)
    finally:
        stream.close()
    raise SystemExit(2)
