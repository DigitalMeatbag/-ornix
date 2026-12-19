"""Read back fixed awk jobs, input digests and token data from a native ELF."""
import os
import struct
import sys
from toolchain_as import load, read_bytes, save, sha
from toolchain_awk import plan, PINS
from toolchain_awk_replay import recipes
from toolchain_evidence import Image
from toolchain_cc1 import session
from toolchain_proof import unique_object
from toolchain_recipe import PRODUCTS, inputs, pinned
from glyph import normalize

PROBE = '63139b6154b40b55bcfc5b34138c51f0991869e94443f098b2940d5f5a70b821'


def pointers(image, name):
    payload = image.payload(unique_object(image, name))
    return [image.cstring_at(p) if p else None for p, in struct.iter_unpack('<Q', payload)]


def tables(base, run, number):
    source, files, refs = plan(base, number)
    actual_source, outputs = session(base, run)
    if actual_source != source:
        raise ValueError('Changed generator manifest')
    audit = load(run + '/guest/awk-audit.json')
    binary = outputs['probe']
    if audit['session_sha256'] != sha(read_bytes(run + '/guest/acceptance.json')):
        raise ValueError('Changed session')
    if sha(binary) != PROBE or audit['artifact']['sha256'] != PROBE or not audit['probe_passed']:
        raise ValueError('Expected audited private candidate')
    image = Image(binary)
    names = {s['name'] for s in image.symbols if s['section']}
    if not {'main', 'awk_main', 'name_size', 'hashidx', 'snapshot', 'glyph_utf8_feed'} <= names:
        raise ValueError('Missing boundary symbols')
    if names & {'popen', 'system', 'execve'}:
        raise ValueError('Unexpected process interface')
    tokens = image.payload(unique_object(image, 'tokenlist'))
    if tokens.count(bytes([6]) + 'lengþ'.encode()) != 1 or binary.count('RLENGÞ\0'.encode()) != 1:
        raise ValueError('Unexpected token or variable data')
    _, spec, _ = inputs(base)
    jobs = recipes(spec['option_inputs'])
    actual = [pointers(image, n) for n in names if n[:4] == 'job.']
    expected = [['awk'] + args + [None] for args in jobs.values()]
    if sorted(actual) != sorted(expected):
        raise ValueError('Changed embedded invocation')
    pins = pointers(image, 'pins')
    pairs = list(zip(pins[::2], pins[1::2]))
    wanted = {n: sha(d) for n, d in files.items() if n not in
              ('private.h', 'pins.h', 'jobs.h', 'make-utf8.h', 'probe.c')}
    wanted['-'] = sha(refs['optionlist'])
    if len(pins) != 2 * len(wanted) or dict(pairs) != wanted:
        raise ValueError('Changed compiled input digests')
    artifacts = run + '/guest/artifacts/'
    hashes = {}
    for n in sorted(os.listdir(artifacts)):
        data = read_bytes(artifacts + n)
        if n in PINS and data != refs[n]:
            raise ValueError('Changed product ' + n)
        hashes[n] = sha(data)
    if set(hashes) != set(outputs) or not set(PINS) <= set(hashes):
        raise ValueError('Missing product')
    return dict(compiled_pins=dict(pairs), compiled_jobs=sorted(actual), artifacts=hashes,
                tokenlist_sha256=sha(tokens), inputs={n: sha(d) for n, d in files.items()})


def repeat(base, dest):
    first = tables(base, base + '/awkprobe-146-38', 146)
    second = tables(base, base + '/awkprobe-147-39', 147)
    if first != second or os.access(dest, os.F_OK):
        raise ValueError('Changed repeat or retained report')
    root, _, inventory = inputs(base)
    coverage = {}
    for file, row in inventory['generated_inputs'].items():
        name = file.rsplit('/', 1)[1]
        relative = 'host/options.h' if name == 'options.h' else 'build/gcc/' + name
        if file != root + '/' + relative or name in coverage or not row['pinned']:
            raise ValueError('Unexpected script inventory')
        pin = (PINS if name in PINS else PRODUCTS)[name]
        raw = pinned(root + '/build/gcc/' + name, pin)
        if pinned(file, pin) != raw:
            raise ValueError('Different inherited input ' + name)
        expected = sha(normalize(raw))
        if name in PINS:
            actual = first['artifacts'][name]
            runs = [146, 147]
        else:
            runs = [144, 145]
            actual, = {sha(read_bytes(base + '/recipe-%d-%d/guest/artifacts/' % (n, n-108) + name))
                       for n in runs}
        if actual != expected:
            raise ValueError('Changed native generation ' + name)
        coverage[name] = dict(file=relative, original=pin, canonical=expected, native=actual, runs=runs,
                              unit=row.get('unit'), consumers=row.get('units'))
    if len(coverage) != 7:
        raise ValueError('Incomplete inherited script inventory')
    save(dest, dict(accepted=False, tools_installed=False, runs=[146, 147], coverage=coverage, **first))
    print('REPEAT', len(first['artifacts']), 'PINS', len(first['compiled_pins']), 'JOBS', len(first['compiled_jobs']))


if __name__ == '__main__':
    repeat(*sys.argv[1:])
    raise SystemExit(2)
