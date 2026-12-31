"""Join disjoint compilation sessions after per-image offline audits."""
import json
from functools import lru_cache

from toolchain_as import read_bytes, sha
from toolchain_fresh import QUEUE, queue, selection
from toolchain_link_inputs import REFERENCE
from toolchain_pack import BINARY
from toolchain_preprocess import dependencies, steps, usage_records
from toolchain_reference import digest, read, require


def distinct(first, second):
    require(first.isdisjoint(second), 'shared compilation session')


def assemble(base):
    index, batches = queue(base)
    inventory = read(base+'/qualify-first-79.json', QUEUE)
    first, second = set(), set()
    choices = {}
    for key, entry in index.items():
        sessions = entry['sessions']
        prior = min(sessions)
        first.add(sessions[prior])
        if len(sessions) == 2:
            choices[key] = max(sessions), sessions[max(sessions)]
        elif inventory['units'].get(key, {}).get('qualified'):
            alternative = inventory['units'][key]['qualified']
            choices[key] = min(alternative), alternative[min(alternative)]

    @lru_cache(None)
    def previous(run):
        return read(base+'/'+run+'/inputs/projections.json')

    fresh = {}
    for number in [*range(294, 350), 351, 352]:
        prior, keys = selection(index, batches, number)
        run = 'fresh-%d-%d' % (number, 156 if number < 350 else 160)
        root = base+'/'+run+'/'
        guest = root+'guest/'
        proof = read(guest+'repeat.json')
        audit = read(guest+'source-audit.json')
        pin = proof['session']
        session = read(guest+'acceptance.json', pin)
        package = read(root+'package/package.json', session['package_sha256'])
        source = read(root+'inputs/projections.json', package['projections_sha256'])
        old = previous(prior)
        require(not proof['accepted'] and not audit['accepted'] and not session['accepted'] and
                proof['units'] == sorted(keys) == sorted(audit['objects']) == sorted(source['preprocess']) and
                prior == proof['prior'] == source['reuse']['prior'] and source['reuse']['queue'] == QUEUE and
                source['reuse']['projection'] == digest(base+'/'+prior+'/inputs/projections.json') and
                source['installation'] == old['installation'] and source['frontends'] == old['frontends'] and
                audit['inputs_sha256'] == package['projections_sha256'] and
                audit['commands_sha256'] == digest(guest+'commands.log') and
                audit['session_sha256'] == pin and pin not in fresh and session['guest_exit'] == 0 and
                session['transcript_sha256'] == digest(guest+'serial.log') and
                package['initramfs_sha256'] == digest(root+'package/seed-initramfs.gz') and
                package['kernel_sha256'] == digest(root+'package/seed-kernel') and
                package['steps'] == steps(source) and package['sources']['pack.bin'] == BINARY, run)
        original = {r['file']: r['sha256'] for r in old['projections']}
        original['pack.bin'] = BINARY
        for name, value in package['sources'].items():
            require(digest(root+'inputs/'+name) == original[name] == value, run+name)
        folder = guest+'artifacts/'
        require(not read_bytes(folder+'build.log') and not read_bytes(folder+'status.log'), run)
        raw = read_bytes(folder+'usage.log')
        usage = usage_records(raw)
        require(sha(raw) == session['artifacts']['usage.log'] and len(raw.splitlines()) == len(usage) == 2*len(keys),
                'usage')
        for key in keys:
            entry = index[key]
            row = audit['objects'][key]
            item = source['preprocess'][key]
            stem = key.split('.')[0]
            require((key in choices) == (number > 350) and pin not in entry['sessions'].values() and
                    row['identical'] == entry['strict'] == audit['source_passed'] and
                    row['passed'] and not row['declared_table_errors'] and not row['unproven'] and
                    item == old['preprocess'][key] and
                    dependencies(read_bytes(folder+stem+'.d'), item) == row['actual_inputs'] and
                    all(digest(folder+n) == session['artifacts'][n] == h for n, h in entry['products'].items()), key)
            for suffix, label in [('p', 'preprocess_usage'), ('c', 'compile_usage')]:
                stat = usage[stem+suffix]
                require(row[label] == stat and stat['max_rss_kib'] > 0 and stat['wait_status'] == 0, key)
            choices[key] = run, pin
        fresh[pin] = dict(run=run, audit=digest(guest+'source-audit.json'), units=len(keys))
    require(set(choices) == set(index) and len(index) == 904 and len(fresh) == 58, 'coverage')
    objects = {}
    for key, entry in index.items():
        prior = min(entry['sessions'])
        run, pin = choices[key]
        second.add(pin)
        for name, expected in entry['products'].items():
            require(digest(base+'/'+run+'/guest/artifacts/'+name) == expected, run+name)
        require(digest(base+'/'+run+'/guest/acceptance.json') == pin, run)
        objects[key] = dict(entry, sessions={prior: entry['sessions'][prior], run: pin}, first=prior, second=run)
    distinct(first, second)
    return dict(accepted=False, clean=False, reference=REFERENCE, objects=objects, fresh=fresh,
                strict=881, repeated=len(objects), first=len(first), second=len(second))


if __name__ == '__main__':
    import sys
    print(json.dumps(assemble(sys.argv[1]), sort_keys=True))
    raise SystemExit(2)
