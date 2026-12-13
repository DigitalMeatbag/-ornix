"""Cross-check fresh frontend products against original cycle serial bytes."""
import argparse
import hashlib
import json

from bootstrap_evidence import extract_files


def read(file):
    stream = open(file, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def transport(base, run, audit_name, expected=None):
    root = base + '/' + run
    guest = root + '/guest/'
    audit = read(guest + audit_name + '.json')
    if expected and sha(audit) != expected:
        raise ValueError('Changed audit ' + run)
    report = json.loads(audit)
    session = read(guest + 'acceptance.json')
    serial = read(guest + 'serial.log')
    package = read(root + '/package/package.json')
    record = json.loads(session)
    if (report['session_sha256'] != sha(session) or record['guest_exit'] or
            record['transcript_sha256'] != sha(serial) or record['package_sha256'] != sha(package)):
        raise ValueError('Changed session ' + run)
    hashes = dict(record['artifacts'], **json.loads(package)['resolved'])
    files = extract_files(serial, set(hashes))
    if files['build.log'] or files['status.log'] or any(sha(files[k]) != v for k, v in hashes.items()):
        raise ValueError('Invalid products ' + run)
    return report, files, dict(audit=sha(audit), serial=sha(serial), image=record['runtime_image'])


def compare(base, runs):
    cycle = read(base + '/cycle-2.json')
    if sha(cycle) != '8241e4673b023ba2d4b49cfc5dc0ffb23f75daaf69b7db15d0c887b587117aaa':
        raise ValueError('Changed cycle index')
    refs = json.loads(cycle)['objects']
    sessions, cache, products = {}, {}, {}
    for run in runs:
        audit, files, info = transport(base, run, 'source-audit')
        if not audit['source_passed'] or info['image'] in [v['image'] for v in sessions.values()]:
            raise ValueError('Missing independent session ' + run)
        sessions[run] = info
        for key, item in audit['objects'].items():
            ref = refs[key]
            prior = ref['run'].split('/')[-1]
            if prior not in cache:
                report, cache[prior], sessions[prior] = transport(base, prior, 'frontend-audit', ref['audit_sha256'])
                if not report['batch_passed']:
                    raise ValueError('Failed cycle batch')
            original = cache[prior][ref['file'].split('/')[-1]]
            stem = key.split('.')[0]
            obj = files[stem + '.o']
            if obj != original or sha(obj) != ref['sha256'] or sha(obj) != item['sha256']:
                raise ValueError('Object mismatch ' + key)
            result = dict(object_sha256=sha(obj), preprocessing_sha256=sha(files[key]),
                          dependencies_sha256=sha(files[stem + '.d']), cycle=prior, runs=[])
            entry = products.setdefault(key, result)
            if dict(entry, runs=[]) != result:
                raise ValueError('Repeat mismatch ' + key)
            entry['runs'].append(run)
    return dict(accepted=False, cycle_sha256=sha(cycle), sessions=sessions, products=products,
                count=len(products), repeated=sorted(k for k, v in products.items() if len(v['runs']) > 1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output')
    parser.add_argument('runs', nargs='+')
    args = parser.parse_args()
    result = compare(args.base, args.runs)
    stream = open(args.output, 'x', encoding='utf8')
    try:
        json.dump(result, stream, indent=2)
    finally:
        stream.close()
    print('SERIAL_MATCHES', result['count'], 'REPEATED', result['repeated'])
    raise SystemExit(2)
