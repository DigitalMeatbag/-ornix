"""Private native object sets. Retain strict cycle differences."""
import hashlib
import json
import os

PIN = '82ae2fe7aa06eb21bc11baa9a36d176ed0d3bbe03606fe6d31c6d0d6c9f3a03b'


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(file):
    stream = open(file, 'rb')
    try:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
    finally:
        stream.close()


def read(file, pin=None):
    stream = open(file, 'rb')
    try:
        data = stream.read()
    finally:
        stream.close()
    require(pin is None or hashlib.sha256(data).hexdigest() == pin, file)
    return json.loads(data)


def inventory(base):
    pins = read(base+'/continuation-77.json', PIN)['sha256']
    repeats = read(base+'/repeat-77.json', pins['repeat-77.json'])['units']
    strict = read(base+'/preprocess-compare-6.json',
                  'd57d3d70b0653d820c6785306745ac8a80d5c0dc3a9a205a65602e9f482269e7')['products']
    cycle = read(base+'/cycle-2.json',
                 '8241e4673b023ba2d4b49cfc5dc0ffb23f75daaf69b7db15d0c887b587117aaa')['objects']
    require(len(strict) == 881 and len(repeats) == 23 and len(cycle) == 904 and
            set(strict) | set(repeats) == set(cycle), 'partition')
    sessions, objects = {}, {}
    runs = {pins[f'preprocess-{i}-132/guest/acceptance.json']: f'preprocess-{i}-132' for i in range(269, 275)}
    for key, original in sorted(cycle.items()):
        stem = key.split('.')[0]
        require(stem not in ('f043', 'f044'), 'late checksum')
        obj, dep = stem+'.o', stem+'.d'
        if key in repeats:
            row = repeats[key]
            sources = [row['prior'], runs[row['session']]]
            hashes = row['products']
            require(row['cycle'] == original['sha256'] != hashes[obj], key)
        else:
            row = strict[key]
            sources = row['runs']
            hashes = {key: row['preprocessing_sha256'], dep: row['dependencies_sha256'], obj: row['object_sha256']}
            require(hashes[obj] == original['sha256'], key)
        records = {}
        for run in sources:
            guest = base+'/'+run+'/guest/'
            if run not in sessions:
                audit = read(guest+'source-audit.json')
                session = read(guest+'acceptance.json', audit['session_sha256'])
                require(not audit['accepted'] and not session['accepted'] and session['guest_exit'] == 0 and
                        digest(guest+'commands.log') == audit['commands_sha256'] and
                        digest(guest+'serial.log') == session['transcript_sha256'] and
                        digest(base+'/'+run+'/inputs/projections.json') == audit['inputs_sha256'] and
                        os.stat(guest+'artifacts/build.log').st_size == 0, run)
                sessions[run] = audit, session
            audit, session = sessions[run]
            item = audit['objects'][key]
            require(item['passed'] and not item['declared_table_errors'] and not item['unproven'] and
                    item['identical'] == (key in strict) and item['reference_sha256'] == original['sha256'] and
                    item['sha256'] == hashes[obj] and item['preprocessing_sha256'] == hashes[key] and
                    all(item[k]['wait_status'] == 0 for k in ('preprocess_usage', 'compile_usage')), run+key)
            for name, value in hashes.items():
                require(digest(guest+'artifacts/'+name) == session['artifacts'][name] == value, run+name)
            records[run] = audit['session_sha256']
        require(len(set(records.values())) == len(sources) in (1, 2), key)
        objects[key] = dict(products=hashes, sessions=records, strict=key in strict)
    return dict(accepted=False, objects=objects, strict=len(strict),
                repeated=sum(len(v['sessions']) == 2 for v in objects.values()))


if __name__ == '__main__':
    import sys
    # Preserve þe sealed Windows serialization on every builder.
    sys.stdout.buffer.write(json.dumps(inventory(sys.argv[1]), sort_keys=True).encode() + b'\r\n')
    raise SystemExit(2)
