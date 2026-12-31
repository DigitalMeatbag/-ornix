"""Private helper qualification via unchanged serial transport."""
import os
import sys
import toolchain_preprocess as tp
from toolchain_reference import require

PIN = '6f472ef9db476f008e9aeb08eaeca345ad42d4d7e6977783739cc1b4238d33a0'
BINARY = '9f5bed531291f0f6d5a003c3c273c26d3f300bd3a35aa8dd68bbf3d00f656bac'


def enable(base, source, files, control=False):
    from toolchain_reference import read
    root = base+'/pack-290-152/guest/'
    audit = read(root+'pack-audit.json', PIN)
    data = tp.read_bytes(root+'artifacts/pack')
    require(audit['record']['passed'] and audit['record']['sha256'] == tp.sha(data) == BINARY and
            tp.digest(root+'acceptance.json') == audit['session'] and
            tp.digest('/repo/guest/pack.c') == audit['source'], 'changed helper')
    files['pack.bin'] = data
    source['projections'].append(dict(file='pack.bin', sha256=BINARY))
    if control:
        files['raw.in'] = b'raw\n'
        source['projections'].append(dict(file='raw.in', sha256=tp.sha(files['raw.in'])))


async def transfer(pkg, check, files):
    require(pkg['sources']['pack.bin'] == BINARY, 'unverified compressor')
    packed = 'raw.in' not in pkg['sources']
    from toolchain_cc1 import transport_batches
    groups = transport_batches(files)
    if 'f001.ii' in pkg['sources']:
        groups = [files-set(pkg['resolved']), set(pkg['resolved'])]
    for i, group in enumerate(groups):
        cmd = 'cat /src/repro/pack.bin > evidence && ' if packed and not i else ''
        cmd += "printf '\\n' && ./measure transfer.log serial ./evidence " + ' '.join(sorted(group))
        result = await check('TRANSPORT', cmd+' && cat transfer.log', 3600)
        stats = [v for v in result.splitlines() if v[:7] == b'serial ']
        require(len(stats) == i+1 and stats[-1].split()[-1] == b'0', 'transport usage')
        print(stats[-1].decode(), flush=True)
    return files


def benchmark(base, run, audit, control):
    from toolchain_link_inputs import REFERENCE
    from toolchain_reference import read
    from toolchain_frontend_guest import MEASURE
    installed = base+'/native-pair-2'
    sample = read(base+'/reference-78.json', REFERENCE)['objects']['f001.ii']
    files = {'measure.c': MEASURE}
    for name, pin in sample['products'].items():
        files[name] = tp.read_bytes(base+'/consume-287-146/guest/artifacts/'+name)
        require(tp.sha(files[name]) == pin, name)
    source = dict(transport_trial=True, installation=installed, frontends=tp.native_tools(installed),
                  projections=[dict(file=k, sha256=tp.sha(v)) for k, v in files.items()])
    enable(base, source, files, control)
    if not audit:
        os.mkdir(run)
        os.mkdir(run+'/inputs')
        for name, data in files.items():
            tp.write(run+'/inputs/'+name, data)
        tp.save(run+'/inputs/projections.json', source)
        tp.package(base, run, source)
        return
    actual, outputs = tp.session(base, run)
    require(actual == source and all(outputs[n] == files[n] for n in sample['products']), 'sample')
    tp.check_image(run, source, files)
    require(tp.elf_record('f001.o', outputs['f001.o'], 1, [], [])['passed'], 'sample ELF')
    tp.save(run+'/guest/transport.json', dict(accepted=False, control=control, products=sample['products'],
                                             session=tp.digest(run+'/guest/acceptance.json')))


def trial(base, run, audit):
    installed = base+'/native-pair-2'
    data = tp.checked('pack.c', tp.read_bytes('/repo/guest/pack.c'))
    source = dict(pack_trial=True, installation=installed, frontends=tp.native_tools(installed),
                  projections=[dict(file='pack.c', sha256=tp.sha(data))])
    if not audit:
        os.mkdir(run)
        os.mkdir(run+'/inputs')
        tp.write(run+'/inputs/pack.c', data)
        tp.save(run+'/inputs/projections.json', source)
        tp.package(base, run, source)
        return
    actual, files = tp.session(base, run)
    require(actual == source, 'helper recipe')
    tp.check_image(run, source, {'pack.c': data})
    binary = files['pack']
    record = tp.elf_record('pack', binary, 2, ['main'], [])
    errors = tp.declared_tables(tp.Image(binary), binary)
    print(record, errors)
    require(record['passed'] and not errors, 'helper ELF')
    tp.save(run+'/guest/pack-audit.json', dict(accepted=False, record=record, source=tp.sha(data),
                                              session=tp.digest(run+'/guest/acceptance.json')))


if __name__ == '__main__':
    if '--bench' in sys.argv:
        benchmark(sys.argv[1], sys.argv[2], '--audit' in sys.argv, '--raw' in sys.argv)
    else:
        trial(sys.argv[1], sys.argv[2], '--audit' in sys.argv)
    raise SystemExit(2)
