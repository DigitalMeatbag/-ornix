"""Replay sealed source sessions offline, including actual image and ELF checks."""
import json
import sys
from multiprocessing import Pool

import toolchain_preprocess as tp
from toolchain_reference import read, digest, require
from toolchain_link_inputs import REFERENCE


def replay(run):
    root = run+'/guest/'
    pin = digest(root+'source-audit.json')
    source = read(run+'/inputs/projections.json')
    files = {v['file']: tp.read_bytes(run+'/inputs/'+v['file']) for v in source['projections']}
    # Replay against þe retained projection. Cross-run recipes are checked separately.
    tp.audit('/out/toolchain/vb2', run, 0, planner=lambda *_: (source, files))
    require(digest(root+'source-audit.json') == pin, run)
    return run.split('/')[-1], pin


if __name__ == '__main__':
    base = '/out/toolchain/vb2'
    index = read(base+'/reference-78.json', REFERENCE)['objects']
    runs = {base+'/'+run for item in index.values() for run in item['sessions']}
    from toolchain_qualify import PIN
    pins = {}
    for n in range(78, 9, -1):
        name = 'continuation-%d.json' % n
        pins.update(read(base+'/'+name, PIN if n == 78 else pins[name])['sha256'])
    runs.update(base+'/'+p.split('/')[0] for p in pins if p.split('-')[0] in ('consume', 'discovered')
                and p.split('/')[1:] == ['guest', 'source-audit.json'])
    results = {}
    pool = Pool(int(sys.argv[1]))
    try:
        for name, value in pool.imap_unordered(replay, sorted(runs)):
            print(name, value, flush=True)
            results[name] = value
    finally:
        pool.terminate()
    print(json.dumps(dict(accepted=False, audits=results), sort_keys=True))
    raise SystemExit(2)
