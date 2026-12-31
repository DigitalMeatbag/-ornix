"""V-B.8 guest archive construction and late checksum generation."""
import os
import re
import shutil
import subprocess
import tempfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_proof import archive_members

PLANS = dict(cc1='b5fccb2ba60dc222eed6a1db4aec82a626f1277eed25d88c0252ecdd852a0e4e',
             cc1plus='e0b950c9ba668b4cf24f8739637a84c58eb0c485da2602e5a37f9750bbaedc74')


def generator(names):
    if any(not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9.-]*', k) or normalize(k.encode()) != k.encode()
           for k in names):
        raise ValueError('Invalid checksum input')
    template = read_bytes(__file__.rsplit(os.sep, 2)[0] + '/guest/linksum.c')
    data = template.replace(b'/* INPUTS */', ',\n    '.join('"' + k + '"' for k in names).encode())
    if normalize(data) != data:
        raise ValueError('Invalid checksum source')
    return data


def selection(base, tool):
    file = base + '/cycle-' + tool + '-link-2/inputs/projections.json'
    if digest(file) != PLANS[tool]:
        raise ValueError('Changed link recipe')
    source = load(file)
    for k in ('generator', 'ar_sha256', 'generated_sha256', 'projections'):
        del source[k]
    source['native_inputs'] = PLANS[tool]
    return source


REFERENCE = '683c358c04ab45a41f46d6452ccc5fd233c12d602b00d1946e38bfa545314547'
SECOND = 'f6cb062859ec2cfb20c971c3ed2e8780f351a3b0a70aadc751459a68e31bfd66'


def reference(base, source, side):
    from toolchain_reference import read
    if side not in ('first', 'last', 'packed-first', 'packed-second'):
        raise ValueError('Unknown native selection')
    objects = read(base + '/reference-78.json', REFERENCE)['objects']
    second = side == 'packed-second'
    if second:
        group = read(base+'/reference-79.json', SECOND)
        if group['reference'] != REFERENCE or group['repeated'] != 904 or group['strict'] != 881:
            raise ValueError('Changed compilation generation')
        for key, row in objects.items():
            pair = group['objects'][key]
            if (min(row['sessions']) != pair['first'] or row['products'] != pair['products'] or
                    row['strict'] != pair['strict'] or pair['first'] == pair['second']):
                raise ValueError('Changed compilation pair')
        objects = group['objects']
    source.update(reference=side, objects_sha256=SECOND if second else REFERENCE)
    for item in source['members'].values():
        key = item['projection']
        row = objects[key]
        name = key.split('.')[0] + '.o'
        run = row['second'] if second else sorted(row['sessions'])[-1 if side == 'last' else 0]
        if row['strict'] != (item['sha256'] == row['products'][name]):
            raise ValueError('Changed strict relationship')
        for k in ('audit_sha256', 'usage', 'peak_bytes', 'basis'):
            del item[k]
        item.update(run=base+'/'+run, file=base+'/'+run+'/guest/artifacts/'+name,
                    sha256=row['products'][name], session_sha256=row['sessions'][run])


def oracle(folder, source):
    from toolchain_cc1 import checksum
    result = {}
    scratch = tempfile.TemporaryDirectory()
    try:
        tmp = scratch.name
        for lib, names in source['archives'].items():
            file = tmp + '/' + lib
            cmd = subprocess.run(['ar', 'rcsD', file] + names, cwd=folder, capture_output=True, check=True)
            if cmd.stdout or cmd.stderr:
                raise ValueError('Archive diagnostics')
            result[lib] = digest(file)
        result['checksum.ii'] = sha(('extern const ' + checksum(folder, source['checksum_args'], tmp)).encode())
    finally:
        scratch.cleanup()
    return result


def prepare_native(base, run, tool, side=None):
    from toolchain_cc1 import inventory, reproduced, package, write
    source = selection(base, tool)
    if side:
        reference(base, source, side)
    else:
        _, _, entries, _ = inventory(base)
    index = base + '/cycle-2.json'
    if not side and digest(index) != source['objects_sha256']:
        raise ValueError('Changed cycle')
    objects = None if side else reproduced(base, source['installation'], index, entries)
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    for item in source['members'].values():
        if not side and any(item[k] != v for k, v in objects[item['group'], item['obj']].items()):
            raise ValueError('Wrong native object')
        name = item['projection'].split('.')[0] + '.o'
        shutil.copyfile(item['file'], folder + '/' + name)
        if digest(folder + '/' + name) != item['sha256']:
            raise ValueError('Changed object')
    write(folder + '/linksum.c', generator(source['checksum_args']))
    write(folder + '/checksum-options', ('/usr/bin/gcc ' + source['flags'] + ' -lstdc++ -lm\n').encode())
    source['projections'] = [dict(file=k, sha256=digest(folder + '/' + k)) for k in sorted(os.listdir(folder))]
    if side in ('packed-first', 'packed-second'):
        from toolchain_pack import enable
        from toolchain_frontend_guest import MEASURE
        files = {'measure.c': MEASURE}
        source['projections'].append(dict(file='measure.c', sha256=sha(MEASURE)))
        enable(base, source, files)
        for name, data in files.items():
            write(folder+'/'+name, data)
    save(folder + '/projections.json', source)
    package(base, run, source)


def steps(source):
    result = []
    if source.get('reference') in ('packed-first', 'packed-second'):
        result.append(['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', ''])
    for lib, names in source['archives'].items():
        for i in range(0, len(names), 90):
            cmd = 'cd /src/repro && /usr/bin/ar rcsD ' + lib + ' ' + ' '.join(names[i:i+90])
            result.append(['ARCHIVE', cmd, ''])
        result.append(['RETURN', 'cp /src/repro/' + lib + ' ' + lib, lib])
    result += [
        ['BUILDGEN', '/usr/bin/gcc -static -O2 -fno-jump-tables /src/repro/linksum.c /src/repro/f695.o -o linksum', 'linksum'],
        ['GENERATE', '(cd /src/repro && /tmp/vb/linksum) > checksum.ii && cp checksum.ii /src/repro/checksum.ii', 'checksum.ii']]
    return result


def verify_products(base, run, source, files):
    from toolchain_compiler_audit import declared_tables
    from toolchain_evidence import Image
    tool = source['frontend']
    recipe = selection(base, tool)
    if 'reference' in source:
        reference(base, recipe, source['reference'])
    if {k: v for k, v in source.items() if k != 'projections'} != recipe:
        raise ValueError('Changed native plan')
    expected = {v['projection'].split('.')[0] + '.o': v['sha256'] for v in source['members'].values()}
    expected['linksum.c'] = sha(generator(source['checksum_args']))
    expected['checksum-options'] = sha(('/usr/bin/gcc ' + source['flags'] + ' -lstdc++ -lm\n').encode())
    if source.get('reference') in ('packed-first', 'packed-second'):
        from toolchain_pack import BINARY
        from toolchain_frontend_guest import MEASURE
        expected.update({'measure.c': sha(MEASURE), 'pack.bin': BINARY})
    if expected != {v['file']: v['sha256'] for v in source['projections']}:
        raise ValueError('Unexpected native inputs')
    prior = base + '/cycle-' + tool + '-link-2/inputs/projections.json'
    known = {v['file']: v['sha256'] for v in load(prior)['projections']}
    if 'reference' in recipe:
        known = oracle(run + '/inputs', recipe)
    archives = {}
    for lib, names in source['archives'].items():
        data = files[lib]
        if (sha(data) != known[lib] or
                [(k, sha(v)) for k, v in archive_members(data)] != [(k, expected[k]) for k in names]):
            raise ValueError('Changed guest archive ' + lib)
        archives[lib] = dict(sha256=sha(data), members=len(names))
    data = files['linksum']
    report = elf_record('linksum', data, 2, ['main', 'md5_init_ctx', 'md5_process_block', 'md5_finish_ctx'], [])
    report['declared_table_errors'] = declared_tables(Image(data), data)
    if not report['passed'] or report['declared_table_errors'] or sha(files['checksum.ii']) != known['checksum.ii']:
        raise ValueError('Unexpected generator or checksum')
    return dict(archives=archives, generator=report, generated_sha256=sha(files['checksum.ii']))
