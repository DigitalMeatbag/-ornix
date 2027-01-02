"""Consume canonical guest edits under pinned original compiler options."""
from toolchain_reference import read, require
from toolchain_link_inputs import SECOND
from toolchain_generator import cpp_display
from toolchain_as import sha, read_bytes, digest
import toolchain_preprocess as tp

GROUPS = {359: [309], 360: [143, 459], 361: [20, 21],
          362: [89], 367: [663, 666, 671, 678]}
OLD = 'recipe/guest/gcc-text.h'
NEW = 'gcc-text.h'
BEFORE = ('/src/repro/'+OLD).encode()
AFTER = ('/src/repro/'+NEW).encode()
PRODUCERS = {
    'extract-354-168': 'b08f25752e2a565eebd94f141bfc77acc4e45991e005d2a4db82e744db9e9ed9',
    'extract-354-169': '1acdfb6fdc076b586243ae859be7520f6f5a17ab22106d0caf1fdbffd36155f3'}


def product(file, pin):
    data = read_bytes(file)
    require(sha(data) == pin, file)
    return data


def plan(base, number):
    from toolchain_pack import enable
    side = int(number not in GROUPS)
    producer, pin = list(PRODUCERS.items())[side]
    folder = base+'/'+producer+'/guest/'
    report = read(folder+'extract-audit.json', pin)
    session = read(folder+'acceptance.json', report['session_sha256'])
    require(report['extract_passed'] and not report['accepted'] and not session['guest_exit']
            and not session['accepted'] and digest(folder+'serial.log') == session['transcript_sha256'], producer)
    products = report['canonical_sources']
    index = read(base+'/reference-79.json', SECOND)['objects']
    root = read(base+'/frontend-inputs-1/resolution.json', tp.PINS['frontend-inputs-1/resolution.json'])['root']
    files, units, changes, plans = {}, {}, {}, {}
    for i in GROUPS[367 if number == 368 else number-4*side]:
        stem = 'f%03d' % i
        key = stem+('.i' if i == 678 else '.ii')
        ref = index[key]
        prior = ref['first']
        batch = int(prior.split('-')[1])
        if batch not in plans:
            plans[batch] = tp.plan(base, batch)
        source, staged = plans[batch]
        item = source['preprocess'][key]
        name = item['source']
        row, = [r for r in source['projections'] if r['file'] == name]
        original = row['origins'][0]['original']
        member = tp.lexical(original).removeprefix(root+'/input/')
        entry = products[member]
        file = entry['file']
        data = product(folder+'artifacts/'+file, session['artifacts'][file])
        require(sha(data) == entry['sha256'], file)
        if i == 666:
            require(cpp_display(data) != data and OLD not in item['dependencies'], key)
            data = cpp_display(data)
        else:
            require(staged[name].count(BEFORE) == 1 and item['dependencies'].count(OLD) == 1
                    and staged[OLD] == read_bytes('/repo/guest/gcc-text.h'), key)
        if item['language'] == 'c++':
            prefix = ('#line 1 "/tmp/frontend-projection/'+name+'"\n').encode()
            data = prefix+data
        require(data == staged[name].replace(BEFORE, AFTER), key)
        for src in [name, 'measure.c'] + item['dependencies'] + ([stem+'.rsp'] if stem+'.rsp' in staged else []):
            dest = NEW if src == OLD else src
            blob = data if src == name else staged[src]
            require(files.setdefault(dest, blob) == blob, dest)
        units[key] = dict(item, dependencies=[NEW if s == OLD else s for s in item['dependencies']])
        changes[key] = dict(original=original, member=member, guest_file=file, baseline=prior,
                            display=i == 666, strict=ref['strict'])
    result = dict(accepted=False, installation=source['installation'], frontends=source['frontends'],
                  preprocess=units, pins=tp.PINS, local_sources=changes, producer=producer, producer_pin=pin,
                  projections=[dict(file=k, sha256=sha(tp.checked(k, v))) for k, v in sorted(files.items())])
    enable(base, result, files)
    return result, files


def dependency_rule(data):
    """GCC wraps before a word crossing column 72, excluding continuation indent."""
    target, *words = data.replace(b'\\\n', b' ').split()
    lines = [target]
    for word in words:
        if len(lines[-1]) + 1 + len(word) > 72:
            lines.append(word)
        else:
            lines[-1] += b' '+word
    return b' \\\n '.join(lines)+b'\n'


def compare(base, source, outputs):
    index = read(base+'/reference-79.json', SECOND)['objects']
    result = {}
    for key, row in source['local_sources'].items():
        ref = index[key]
        folder = base+'/'+ref['first']+'/guest/artifacts/'
        changes = {}
        for name, pin in ref['products'].items():
            old = product(folder+name, pin)
            new = outputs[name]
            if name[-2:] == '.o' or row['display']:
                require(old == new, name)
            else:
                count = old.count(BEFORE)
                require(count > 0 and AFTER not in old, name)
                expected = old.replace(BEFORE, AFTER)
                if name == key:
                    require(expected == new and all(line[:2] == b'# ' for line in old.splitlines()
                                                    if BEFORE in line), key)
                else:
                    require(count == 1 and dependency_rule(old) == old and dependency_rule(expected) == new, name)
                changes[name] = count
        result[key] = changes
    return result
