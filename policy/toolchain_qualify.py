"""Qualify repeated compilations, never independent clean builds."""
import json
import sys
from functools import lru_cache

from toolchain_as import sha, read_bytes
from toolchain_consume import DEPENDS
from toolchain_depends import sections, unit_options
from toolchain_link_inputs import REFERENCE
from toolchain_preprocess import dependencies
from toolchain_reference import digest, read, require

PIN = 'fe4b1e1d8d6934d95ea259d35c0cd10d9eedce84ceba6921bc01f893997b8865'
REPLAY = '93faa4671dd03685fe4ce6b8e5f6f4a55bbfd2e4964034cd560cf155a0adee42'


def sealed():
    pins = {}
    for n in range(78, 9, -1):
        name = 'continuation-%d.json' % n
        pins.update(read(name, PIN if n == 78 else pins[name])['sha256'])
    return pins


def independent(session, existing, audit, products, expected):
    require(session not in existing, 'duplicate session')
    require(audit['session_sha256'] == session and audit['source_passed'] and not audit['accepted'],
            'stale or failed audit')
    require(products == expected, 'changed products')


def same_recipe(a, b):
    require({k: v for k, v in a.items() if k != 'dependencies'} ==
            {k: v for k, v in b.items() if k != 'dependencies'}, 'changed recipe')


def qualify(replays, originals=False):
    require(sha(json.dumps(dict(accepted=False, audits=replays), sort_keys=True).encode()) == REPLAY,
            'changed session replay')
    pins = sealed()
    index = read('reference-78.json', REFERENCE)['objects']
    discovery = read('depends-compare-1.json', DEPENDS)
    reports = {}
    pending = {k for k, v in index.items() if len(v['sessions']) == 1}

    def verified(file):
        require(file in pins, 'unsealed '+file)
        return read(file, pins[file])

    @lru_cache(None)
    def plan(run):
        source = verified(run+'/inputs/projections.json')
        return source, {v['file']: v['sha256'] for v in source['projections']}

    @lru_cache(None)
    def rules(run):
        file = run+'/guest/artifacts/rules.log'
        require(digest(file) == pins[file], file)
        return sections(read_bytes(file))

    @lru_cache(None)
    def evidence(run):
        root = run+'/guest/'
        audit = verified(root+'source-audit.json')
        require(replays[run] == pins[root+'source-audit.json'], 'missing replay')
        session = verified(root+'acceptance.json')
        require(session['guest_exit'] == 0 and not session['accepted'] and
                audit['commands_sha256'] == digest(root+'commands.log') and
                audit['inputs_sha256'] == pins[run+'/inputs/projections.json'] and
                session['transcript_sha256'] == digest(root+'serial.log') and
                session['package_sha256'] == pins[run+'/package/package.json'], 'session binding')
        return audit, session, pins[root+'acceptance.json']

    def inspect(run, key, existing):
        entry = index[key]
        audit, session, pin = evidence(run)
        folder = run+'/guest/artifacts/'
        products = {n: digest(folder+n) for n in entry['products']}
        independent(pin, existing, audit, products, entry['products'])
        require(all(session['artifacts'][n] == h for n, h in products.items()), 'unbound output')
        source, files = plan(run)
        item = source['preprocess'][key]
        stem = key.split('.')[0]
        row = audit['objects'][key]
        dep = discovery['units'][key]
        origin = dep['run']
        native, staged = plan(origin)
        recipe = native['depends'][key]
        rule = rules(origin)[stem]
        require(dep['matched'] and not dep['stderr'] and dep['wait_status'] == 0 and
                sha(rule) == dep['rule_sha256'] == products[stem+'.d'] and
                dependencies(rule, item) == row['actual_inputs'] and
                item['recipe_sha256'] == recipe['recipe_sha256'] and
                unit_options(item['options']) == recipe['options'] and
                item['source'] == recipe['source'] and source['frontends'] == native['frontends'] and
                source['installation'] == native['installation'], 'native discovery')
        prior = next(iter(entry['sessions']))
        original, old = plan(prior)
        same_recipe(item, original['preprocess'][key])
        lineage = {}
        if run != prior:
            require(source['discovered'] == dict(run=origin, audit_sha256=discovery['sessions'][origin]['audit_sha256']),
                    'changed discovery')
        if 'consumption' in source:
            consumer = verified(run+'/guest/consumer-audit.json')
            require(consumer['consumers_passed'] and not consumer['accepted'] and
                    consumer['session_sha256'] == pin and all(consumer['units'][key]['matches'].values()),
                    'consumer failed')
        for name in set(item['dependencies']+[item['source']]) - {'usr/include/stdc-predef.h'}:
            require(old[name] == files[name], 'changed input '+name)
            data = read_bytes(run+'/inputs/'+name)
            require(sha(data) == files[name], 'changed staged bytes '+name)
            if files[name] != staged[name]:
                line, _, body = data.partition(b'\n')
                require(line[:9] == b'#line 1 "' and line[-1:] == b'"' and sha(body) == staged[name],
                        'discovery differs '+name)
            target = source.get('consumption', {}).get('targets', {}).get(name)
            if target:
                file = target['artifact']
                require(target['projected_sha256'] == files[name] and
                        sha(data[target['prefix_bytes']:]) == target['native_sha256'] == digest(file) == pins[file],
                        'changed producer '+file)
                lineage[name] = target
        for name in ('measure.c', stem+'.rsp'):
            require(old.get(name) == files.get(name), 'changed command input')
        return dict(session=pin, producers=lineage, discovery=origin)

    if originals:
        for key in sorted(pending):
            prior, = index[key]['sessions']
            row = inspect(prior, key, set())
            require(row['session'] == index[key]['sessions'][prior], key)
            reports[key] = row
        return dict(accepted=False, reference=REFERENCE, originals=reports)

    for run in sorted(name for name in replays if name.split('-')[0] in ('consume', 'discovered')):
        for key in verified(run+'/guest/source-audit.json')['objects']:
            entry = index[key]
            record = reports.setdefault(key, dict(original=entry['sessions'], candidates={}, qualified={}))
            try:
                require(key in pending, 'already repeated')
                prior, = entry['sessions']
                if 'verified' not in record:
                    verified_prior = inspect(prior, key, set())
                    require(verified_prior['session'] == entry['sessions'][prior], 'wrong original')
                    record['verified'] = verified_prior
                result = inspect(run, key, set(entry['sessions'].values()) | set(record['qualified'].values()))
                record['qualified'][run] = result['session']
            except (KeyError, ValueError, OSError) as error:
                result = dict(rejected=str(error))
            record['candidates'][run] = result
    qualified = {key for key, row in reports.items() if row['qualified']}
    return dict(accepted=False, clean=False, reference=REFERENCE, units=reports,
                added=len(qualified), remaining=sorted(pending-qualified), repeated=904-len(pending-qualified))


if __name__ == '__main__':
    replay = json.loads(read_bytes(sys.argv[1]).splitlines()[-1])
    print(json.dumps(qualify(replay['audits'], '--originals' in sys.argv), sort_keys=True))
    raise SystemExit(2)
