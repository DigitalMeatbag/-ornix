"""V-B.8 guest archive construction and late checksum generation."""
import os
import re
import shutil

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


def prepare_native(base, run, tool):
    from toolchain_cc1 import inventory, reproduced, package, write
    source = selection(base, tool)
    _, _, entries, _ = inventory(base)
    index = base + '/cycle-2.json'
    if digest(index) != source['objects_sha256']:
        raise ValueError('Changed cycle')
    objects = reproduced(base, source['installation'], index, entries)
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    for item in source['members'].values():
        obj = objects[item['group'], item['obj']]
        if any(item[k] != v for k, v in obj.items()):
            raise ValueError('Wrong native object')
        name = item['projection'].split('.')[0] + '.o'
        shutil.copyfile(item['file'], folder + '/' + name)
        if digest(folder + '/' + name) != item['sha256']:
            raise ValueError('Changed object')
    write(folder + '/linksum.c', generator(source['checksum_args']))
    write(folder + '/checksum-options', ('/usr/bin/gcc ' + source['flags'] + ' -lstdc++ -lm\n').encode())
    source['projections'] = [dict(file=k, sha256=digest(folder + '/' + k)) for k in sorted(os.listdir(folder))]
    save(folder + '/projections.json', source)
    package(base, run, source)


def steps(source):
    result = []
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
    if {k: v for k, v in source.items() if k != 'projections'} != recipe:
        raise ValueError('Changed native plan')
    expected = {v['projection'].split('.')[0] + '.o': v['sha256'] for v in source['members'].values()}
    expected['linksum.c'] = sha(generator(source['checksum_args']))
    expected['checksum-options'] = sha(('/usr/bin/gcc ' + source['flags'] + ' -lstdc++ -lm\n').encode())
    if expected != {v['file']: v['sha256'] for v in source['projections']}:
        raise ValueError('Unexpected native inputs')
    prior = base + '/cycle-' + tool + '-link-2/inputs/projections.json'
    known = {v['file']: v['sha256'] for v in load(prior)['projections']}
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
