"""Compare actual discovery rules, repeated dependencies and staged files."""
import json
from toolchain_as import digest, load, read_bytes, sha
from toolchain_cc1 import session
from toolchain_depends import sections, REPEAT_GROUP
from toolchain_discovered import plan
from toolchain_link_inputs import REFERENCE
from toolchain_preprocess import dependencies, REPEATS
from toolchain_reference import read, require


def compare(base, attempt):
    run = f'{base}/depends-{REPEAT_GROUP}-{attempt}'
    source, outputs = session(base, run)
    audit = load(run+'/guest/depends-audit.json')
    rules = sections(outputs['rules.log'])
    errors = sections(outputs['errors.log'])
    require(audit['depends_passed'] and not audit['accepted'] and
            set(rules) == set(errors) and not any(errors.values()), 'dependency discovery')
    index = read(base+'/reference-78.json', REFERENCE)['objects']
    units = {}
    for n in REPEATS:
        discovered, files = plan(base, n, attempt)
        for key, item in discovered['preprocess'].items():
            stem = key.split('.')[0]
            rule = rules[stem]
            row = audit['units'][key]
            entry = index[key]
            require(key not in units and not entry['strict'] and row['matched'] and
                    not row['stderr'] and row['wait_status'] == 0 and row['usage']['max_rss_kib'] > 0 and
                    source['depends'][key]['batch'] == n and
                    sha(rule) == row['rule_sha256'] == entry['products'][stem+'.d'], key)
            actual = dependencies(rule, item)
            for previous, pin in entry['sessions'].items():
                root = base+'/'+previous
                require(digest(root+'/guest/acceptance.json') == pin and
                        read_bytes(root+'/guest/artifacts/'+stem+'.d') == rule, previous)
                old = load(root+'/inputs/projections.json')['preprocess'][key]
                require(dependencies(rule, old) == actual, key)
                for name in item['dependencies'] + [item['source']]:
                    require(read_bytes(root+'/inputs/'+name) == files[name], name)
            units[key] = dict(rule=sha(rule), actual=actual, staged=item['dependencies'],
                              sessions=entry['sessions'])
    require(set(units) == {k for k, v in index.items() if not v['strict']} == set(audit['units'])
            and len(units) == len(rules) == 23, 'incomplete repeat set')
    return dict(accepted=False, strict=881, reference=REFERENCE, units=units,
                session=audit['session_sha256'])


if __name__ == '__main__':
    import sys
    print(json.dumps(compare(sys.argv[1], int(sys.argv[2])), sort_keys=True))
    raise SystemExit(2)
