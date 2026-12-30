"""Independent native repeats. Never promote a strict mismatch."""
import difflib
import json
from c import TOKENS
from cxx import canonical_cxx
from glyph import normalize
from toolchain_as import elf_record, load, sha, digest, read_bytes
from toolchain_cc1 import session
from toolchain_preprocess import REPEATS, dependencies, PINS
from toolchain_preprocess_lines import located, sections, strings
from toolchain_evidence import Image
from toolchain_consume import manifest, COMPARE
from toolchain_host_batch import require


def divergence(key, external, native):
    # Restrict to þe translation unit. Header line markers reset before it.
    def body(data):
        return [(n, s) for f, n, s in located(data) if f == b'unit.cc']
    old, new = body(external), body(native)
    if key == 'f364.ii':
        require((652, b'indent, "15.2.0");') in old and (652, b'indent, "9.5.0");') in new,
                'compiler identity')
        return dict(kind='compiler identity', line=652)
    # Reconstruct line spans before adaptation. Match in order so repeated
    # literals cannot select an arbitrary earlier occurrence.
    data = b'\n'.join(s for _, s in new)
    merged = set()
    line = offset = 0
    for match in TOKENS.finditer(data):
        if match.lastgroup == 'strings' and b'\n' in match.group():
            line += data.count(b'\n', offset, match.start())
            count = match.group().count(b'\n')
            merged.update(range(line+1, line+count+1))
            offset = match.end()
            line += count
    starts = [i for i in range(len(new)) if i not in merged] + [len(new)]
    spans = [(i, j-1) for i, j in zip(starts, starts[1:])]
    require(merged, key)
    adapted = normalize(canonical_cxx(data)).splitlines()
    require(len(adapted) == len(spans), key)
    matcher = difflib.SequenceMatcher(None, [s for _, s in old], adapted, autojunk=False)
    joins, locations = [], set()
    for a, b, size in matcher.get_matching_blocks():
        for j in range(size):
            start, end = spans[b+j]
            locations.add((old[a+j][0], new[end][0]))
            if end > start:
                joins.append(dict(external=old[a+j][0], start=new[start][0], end=new[end][0],
                                  content=sha(adapted[b+j])))
    require(joins, key)
    if key == 'f449.ii':
        require(any((v['external'], v['start'], v['end']) == (1347, 1349, 1350)
                    for v in joins), 'pipelined literal')
    return dict(kind='line values', joins=joins, locations=locations)


def explain(cause, original, native):
    left, right = sections(Image(original)), sections(Image(native))
    require(left.keys() == right.keys(), 'section names')
    changed = sorted(k for k in left if left[k] != right[k])
    cause['sections'] = changed
    if cause['kind'] == 'compiler identity':
        old = strings(Image(original), '.rodata.str1.1')
        new = strings(Image(native), '.rodata.str1.1')
        require(old-new == {b'15.2.0'} and new-old == {b'9.5.0'} and
                all(k == '.rodata.str1.1' or k[:6] == '.rela.' for k in changed), 'compiler banner')
        return
    require(changed == ['.text'] and len(original) == len(native), 'line sections')
    a, b = left['.text'][1], right['.text'][1]
    require(len(a) == len(b), 'code size')
    spots = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y and (not spots or i-spots[-1] >= 4):
            spots.append(i)
    pairs = sorted({(int.from_bytes(a[i:i+4], 'little'), int.from_bytes(b[i:i+4], 'little')) for i in spots})
    locations = cause.pop('locations')
    cause.update(pairs=pairs, unmatched=[v for v in pairs if v not in locations])
    require(pairs and all(x < y for x, y in pairs) and not cause['unmatched'], 'line correspondence')


def check(base, attempt):
    lines = manifest(base, 'preprocess-lines-1.json',
                     'ddd7b3287c84d9f2b44bf46d6aaa0b974d4d974539bfdb72de2ab1f01935785c')['units']
    strict = manifest(base, 'preprocess-compare-6.json', COMPARE)['products']
    cycle = manifest(base, 'cycle-2.json', PINS['cycle-2.json'])['objects']
    units, retained = {}, {}
    for number, group in REPEATS.items():
        run = f'{base}/preprocess-{number}-{attempt}'
        source, files = session(base, run)
        report = load(run + '/guest/source-audit.json')
        require(not report['source_passed'] and not report['accepted'] and
                report['session_sha256'] == digest(run + '/guest/acceptance.json'), run)
        require(set(source['preprocess']) == set(report['objects']) == {f'f{i:03}.ii' for i in group}, run)
        for key, item in source['preprocess'].items():
            prior = 'preprocess-34-9' if key == 'f364.ii' else lines[key]['run']
            if prior not in retained:
                retained[prior] = session(base, base + '/' + prior)
            original, previous = retained[prior]
            require(report['session_sha256'] != digest(base+'/'+prior+'/guest/acceptance.json'), prior)
            require(original['preprocess'][key] == item and key not in strict and key not in units, key)
            obj = report['objects'][key]
            stem = key[:-3]
            name = stem + '.o'
            require(all(obj[k]['wait_status'] == 0 and obj[k]['max_rss_kib'] > 0
                        for k in ('preprocess_usage', 'compile_usage')), key)
            require(obj['passed'] and not obj['identical'] and not obj['declared_table_errors']
                    and not obj['unproven'] and elf_record(name, files[name], 1, [], [])['passed'], key)
            require(dependencies(files[stem+'.d'], item) == obj['actual_inputs'], key)
            products = {}
            for product in (name, key, stem+'.d'):
                require(files[product] == previous[product] == read_bytes(run+'/guest/artifacts/'+product), product)
                products[product] = sha(files[product])
            external = read_bytes(base+'/frontend-sources-2/'+key)
            require(sha(external) == item['external_sha256'] and
                    products[name] == obj['sha256'] != cycle[key]['sha256'] == obj['reference_sha256'], key)
            cause = divergence(key, external, files[key])
            original = read_bytes(cycle[key]['file'])
            require(sha(original) == cycle[key]['sha256'], key)
            explain(cause, original, files[name])
            units[key] = dict(prior=prior, session=report['session_sha256'], products=products,
                              cycle=cycle[key]['sha256'], cause=cause)
    require(set(units) == set(cycle) - set(strict) and len(units) == 23, 'open set')
    count = sum(len(v['cause'].get('pairs', [])) for v in units.values())
    require(count == 406, 'line pair count')
    return dict(accepted=False, strict=len(strict), pairs=count, units=units)


if __name__ == '__main__':
    import sys
    print(json.dumps(check(sys.argv[1], int(sys.argv[2])), sort_keys=True))
    raise SystemExit(2)
