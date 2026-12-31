"""Schedule remaining units and rematerialize sealed projections in private guests."""
import json
import os
import sys
import zipfile
from collections import defaultdict

import toolchain_preprocess as tp
from toolchain_consume import DEPENDS
from toolchain_link_inputs import REFERENCE
from toolchain_pack import enable
from toolchain_reference import digest, read, require

QUEUE = '506c17c3ec9261e6003ad50ef5c778e61131763195872ea0d75ada8f49267d87'


def queue(base):
    index = read(base+'/reference-78.json', REFERENCE)['objects']
    pending = read(base+'/qualify-first-79.json', QUEUE)['remaining']
    batches = defaultdict(list)
    for key in pending:
        prior, = index[key]['sessions']
        batches[prior].append(key)
    return index, batches


def schedule(base, overlap=False):
    index, batches = queue(base)
    groups = list(enumerate(sorted(batches.items()), 294))
    if overlap:
        groups += [(n, selection(index, batches, n)) for n in (351, 352)]
    jobs = []
    for number, (prior, keys) in groups:
        root = base+'/'+prior
        audit = read(root+'/guest/source-audit.json')
        rows = [audit['objects'][key] for key in keys]
        usage = [row[k+'_usage'] for row in rows for k in ('compile', 'preprocess')]
        size = sum(os.stat(root+'/guest/artifacts/'+n).st_size for key in keys for n in index[key]['products'])
        inputs = [set(row['actual_inputs']) for row in rows]
        overlap = sum(map(len, inputs))-len(set.union(*inputs))
        # Keep shared projections in one image. Measured consumer and runtime seconds.
        seconds = sum(item['seconds'] for item in usage)
        jobs.append(dict(number=number, prior=prior, units=len(keys), shared=overlap,
                         seconds=seconds, peak=max(v['max_rss_kib'] for v in usage),
                         estimate=seconds+17.50+size*4.39/933000))
    return sorted(jobs, key=lambda v: -v['estimate'])


def selection(index, batches, number):
    if number in (351, 352):
        # Lexicographic selection in link 137 split two repeat groups.
        first = {min(v['sessions']) for v in index.values()}
        conflicts = defaultdict(list)
        for key, row in index.items():
            last = max(row['sessions'])
            if len(row['sessions']) == 2 and last in first:
                require(not row['strict'], 'unexpected strict overlap')
                conflicts[last].append(key)
        require(sorted(conflicts) == ['preprocess-273-132', 'preprocess-274-132'], 'session overlap')
        prior = sorted(conflicts)[number-351]
        return prior, conflicts[prior]
    require(294 <= number < 294+len(batches), 'batch selector')
    prior = sorted(batches)[number-294]
    return prior, batches[prior]


def bundle(file, rows, root=None):
    """A byte cache only. Read every requested entry and recheck its sealed digest."""
    archive = zipfile.ZipFile(file, 'x' if root else 'r', compression=zipfile.ZIP_DEFLATED)
    try:
        if root:
            for row in rows:
                name = row['file']
                archive.writestr(name, tp.checked(name, tp.read_bytes(root+'/inputs/'+name), row['sha256']))
            return
        require(archive.namelist() == [r['file'] for r in rows] and
                all(v.file_size <= 16777216 for v in archive.infolist()) and
                sum(v.file_size for v in archive.infolist()) <= 268435456, 'unexpected cache contents')
        return {v['file']: tp.checked(v['file'], archive.read(v['file']), v['sha256']) for v in rows}
    finally:
        archive.close()


def prepare_cache(base, number):
    index, batches = queue(base)
    prior, keys = selection(index, batches, number)
    root = base+'/'+prior
    session = read(root+'/guest/acceptance.json', index[keys[0]]['sessions'][prior])
    package = read(root+'/package/package.json', session['package_sha256'])
    source = read(root+'/inputs/projections.json', package['projections_sha256'])
    bundle(base+'/'+package['projections_sha256']+'.zip', source['projections'], root)


def plan(base, number, use_cache=True):
    index, batches = queue(base)
    prior, keys = selection(index, batches, number)
    root = base+'/'+prior
    session = read(root+'/guest/acceptance.json', index[keys[0]]['sessions'][prior])
    package = read(root+'/package/package.json', session['package_sha256'])
    source = read(root+'/inputs/projections.json', package['projections_sha256'])
    require(source['installation'] == base+'/native-pair-2' and
            source['frontends'] == tp.native_tools(source['installation']) and source['pins'] == tp.PINS and
            all(digest(base+'/'+n) == h for n, h in tp.PINS.items()), 'changed preparation')
    source['preprocess'] = {k: v for k, v in source['preprocess'].items() if k in keys}
    needed = {'measure.c'}
    for key in keys:
        item = source['preprocess'][key]
        needed.update(item['dependencies']+[item['source'], key.split('.')[0]+'.rsp'])
    archive = base+'/'+package['projections_sha256']+'.zip'
    cache = bundle(archive, source['projections']) if use_cache and os.access(archive, os.F_OK) else None
    source['projections'] = [v for v in source['projections'] if v['file'] in needed]
    files = {}
    for row in source['projections']:
        name = row['file']
        files[name] = cache[name] if cache is not None else tp.checked(
            name, tp.read_bytes(root+'/inputs/'+name), row['sha256'])
    require(files['measure.c'] == tp.MEASURE, 'changed instrumentation')
    source['reuse'] = dict(prior=prior, projection=package['projections_sha256'], queue=QUEUE,
                           policy={v: digest('/repo/policy/'+v) for v in sorted(os.listdir('/repo/policy'))
                                   if v[-3:] == '.py' and v[:5] != 'test_'})
    enable(base, source, files)
    return source, files


def run_batch(base, run, number, audit):
    if not audit:
        source, files = plan(base, number)
        os.mkdir(run)
        for name, data in files.items():
            file = run+'/inputs/'+name
            os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
            tp.write(file, data)
        tp.save(run+'/inputs/projections.json', source)
        tp.package(base, run, source)
        return
    tp.audit(base, run, number, planner=plan)
    index, batches = queue(base)
    deps = read(base+'/depends-compare-1.json', DEPENDS)['units']
    report = read(run+'/guest/source-audit.json')
    prior, keys = selection(index, batches, number)
    strict = number < 351
    require(report['source_passed'] == strict and set(report['objects']) == set(keys), 'source gate')
    for key, row in report['objects'].items():
        entry = index[key]
        require(entry['strict'] == row['identical'] == strict and row['passed'] and
                not row['declared_table_errors'] and not row['unproven'] and
                all(row[u]['wait_status'] == 0 and row[u]['max_rss_kib'] > 0
                    for u in ('compile_usage', 'preprocess_usage')) and
                report['session_sha256'] not in entry['sessions'].values() and
                all(digest(run+'/guest/artifacts/'+n) == h for n, h in entry['products'].items()), key)
        if strict:
            require(deps[key]['matched'] and deps[key]['rule_sha256'] == entry['products'][key.split('.')[0]+'.d'], key)
        else:
            from toolchain_depends import sections
            from toolchain_repeat import divergence
            stem = key.split('.')[0]
            rules = base+'/depends-278-136/guest/artifacts/rules.log'
            require(tp.sha(sections(tp.read_bytes(rules))[stem]) == entry['products'][stem+'.d'], key)
            external = tp.read_bytes(base+'/frontend-sources-2/'+key)
            require(tp.sha(external) == row['external_sha256'], key)
            divergence(key, external, tp.read_bytes(run+'/guest/artifacts/'+key))
    tp.save(run+'/guest/repeat.json', dict(accepted=False, prior=prior, units=sorted(report['objects']),
                                          session=report['session_sha256']))


if __name__ == '__main__':
    if '--cache' in sys.argv:
        for arg in sys.argv[3:]:
            prepare_cache(sys.argv[1], int(arg))
    elif len(sys.argv) == 2 or '--overlap' in sys.argv:
        print(json.dumps(schedule(sys.argv[1], '--overlap' in sys.argv), indent=2))
    else:
        run_batch(sys.argv[1], sys.argv[2], int(sys.argv[3]), '--audit' in sys.argv)
    raise SystemExit(2)
