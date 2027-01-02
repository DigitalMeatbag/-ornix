"""V-B.8 isolated frontend preprocessing from pinned, canonical text."""
import argparse
import os
import re
import subprocess
import tempfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session, write
from toolchain_audit import data_candidates
from toolchain_compiler_audit import declared_tables, gmp_claims, strip_record
from toolchain_evidence import Image
from toolchain_proof import prove_member_table
from toolchain_frontend_guest import MEASURE, flags_for, native_tools, usage_records
from toolchain_frontend_projections import lexer_edit
from toolchain_target import lexical

PINS = {
    'external-inputs-1.json': 'a754cdb5b35e92f62efb6c81a20f148e272713b6bc8473b76df3e1c91cc6c8ac',
    'cycle-2.json': '8241e4673b023ba2d4b49cfc5dc0ffb23f75daaf69b7db15d0c887b587117aaa',
    'frontend-inputs-1/resolution.json': 'f37eec26fccd56633f679eda7eb1945eb1dbab283448c9aa5d9df3f61b8a596b',
    'frontend-sources-2/projections.json': 'e194c692878e6419bdb9bd218a22a887993feeca993183e6815d7924251dcdee'}
BATCHES = [[704, 348, 666], list(range(658, 666)), list(range(667, 673)),
           list(range(678, 690)), list(range(690, 702)), [702, 703, *range(705, 714)],
           list(range(673, 678)), [199, 357],
           list(range(714, 726)), list(range(726, 738)), list(range(738, 748)),
           list(range(474, 486)),
           *(list(range(i, min(i + 28, 649))) for i in range(486, 649, 28)),
           list(range(649, 658)), list(range(894, 906)),
           *(list(range(i, min(i + 25, 894))) for i in range(748, 894, 25)),
           [121, 347, 211, 191, 467, 280],
           [462, 193, 142, 112], [122, 338, 135, 250, 187],
           [220, 308, 463],
           [314, 65, 153, 309, 353, 123, 206, 124],
           [302, 1, 7, 137, 363, 304, 299],
           [155, 116, 358, 382, 450, 318, 375, 468, 376, 359],
           [30, 14, 25, 184, 29, 22, 37, 36, 24],
           # Keep f364 open. Its native compiler identification differs from cycle 2.
           [20, 21, 104, 105, 295],
           [214, 297, 217, 215, 298],
           [185, 278, 19, 192, 46, 63, 127],
           [253, 424, 332, 255, 279, 201, 334],
           [126, 186, 329, 188, 48, 312, 301],
           [316, 150, 49, 325, 352, 456],
           [52, 254, 350, 115, 128, 120],
           [349, 26, 144, 469, 117, 342, 259],
           [17, 204, 34, 31, 221],
           [145, 330, 27, 149, 10],
           [241, 371, 47, 292, 311],
           [83, 95, 96, 80, 84],
           [461, 156, 466, 160, 54],
           [263, 180, 205, 61, 75],
           # Size-bounded groups from cycle 2 measurements. Keep 22 units open.
           # Þeir external projections joined split literals wiþout line markers,
           # so cycle 2 objects embed shifted __builtin_LINE() values.
           # f303 moved to batch 126 for its relative include name.
           [0, 393, 289, 360],
           [9, 38, 2],
           [118, 365, 410, 3, 178],
           [251, 76, 361, 4, 226],
           [420, 377, 262, 283, 5],
           [438, 6, 113, 151, 232],
           [224, 460, 8, 119, 321],
           [11, 50, 85, 256],
           [12, 453, 183, 323],
           [131, 381, 234, 231, 13],
           [138, 236, 101, 15],
           [111, 106, 268, 16, 102],
           [313, 225, 291, 18],
           [125, 390, 285, 257, 23],
           [228, 28, 370, 247],
           [32, 333, 273, 200, 66],
           [287, 33, 51, 409],
           [400, 372, 407, 35, 404],
           [394, 39],
           [40, 459, 143],
           [266, 41, 246],
           [78, 284, 42],
           [395, 56, 45, 427, 130],
           [53, 176, 336, 237, 86],
           [55, 337, 414, 413, 351],
           [57, 99, 219, 422],
           [271, 170, 58, 277, 64],
           [140, 161, 59, 248],
           [147, 68],
           [181, 62, 369],
           [331, 90, 162, 405],
           [458, 69, 379],
           [442, 471, 270, 70, 91],
           [421, 436, 293, 71, 109],
           [288, 354, 244, 72, 389],
           [196, 267, 182, 73, 229, 290],
           [356, 429, 171, 164, 74, 300],
           [433, 82, 77, 465, 335, 310],
           [175, 79, 397],
           [432, 346, 282, 242, 81],
           [88, 417, 385, 317, 296, 87],
           [451, 396, 249, 89],
           [437, 272, 305, 108, 92],
           [189, 207, 93],
           [141, 94, 146, 276],
           [315, 134, 139, 97],
           [98, 172, 340, 114, 195, 198],
           [454, 100, 343, 136],
           [368, 322, 157, 103, 367],
           [107, 326, 197, 464],
           [440, 399, 406, 110, 245],
           [264, 344, 403, 129],
           [378, 319, 306, 269, 132],
           [209, 213, 133],
           [324, 154, 434, 148, 428],
           [380, 227],
           [159, 168, 169, 431, 179],
           [341, 222, 243, 166, 252],
           [281, 425, 398, 386, 167],
           [384, 418, 444, 173],
           [327, 275, 416, 174],
           [401, 233, 402, 374, 177],
           [362, 261, 345, 320, 190],
           [307, 415, 430, 194, 239],
           [203, 412],
           [426, 366, 441],
           [240, 274, 387, 435, 238],
           [439, 328, 265, 258, 355],
           [294, 455, 339, 392, 419],
           [472, 470, 408, 391, 473],
           # Large generated or slow units run alone and last.
           [216],
           [208],
           [152],
           [202],
           [218],
           [210],
           [165],
           [212],
           # Name headers as found via relative include directories.
           [303]]

SDK = 'stage/usr/include/c++/9.5.0'
SDK_SUFFIXES = ('', '/x86_64-pc-linux-musl', '/backward')
VERSION_STRINGS = {'-DBASEVER': '"9.5.0"', '-DDATESTAMP': '""', '-DREVISION': '""',
                   '-DDEVPHASE': '""', '-DPKGVERSION': '"(GCC) "',
                   '-DBUGURL': '"<https://gcc.gnu.org/bugs/>"'}


def macro_option(arg, response=False):
    # Match staged identifiers. Quoted values require a response file.
    option = normalize(arg.encode()).decode()
    name, _, value = option.partition('=')
    if response and name in VERSION_STRINGS:
        if value != VERSION_STRINGS[name]:
            raise ValueError('Changed version option ' + name)
        return option
    if response and re.fullmatch(r'-D[^\W\d]\w*="[\w./ +-]*"', option):
        return option
    if not re.fullmatch(r'-[DU][^\W\d]\w*(?:=\w+)?', option):
        raise ValueError('Unsupported macro option ' + arg)
    return option


def response_bytes(options):
    # Preserve literal double quotes and spaces as part of one argument.
    lines = []
    for arg in options:
        if arg[:2] in ('-D', '-U'):
            arg = macro_option(arg, True)
        elif arg in ['$s' + suffix for suffix in SDK_SUFFIXES]:
            arg = '/src/repro/' + SDK + arg[2:]
        elif re.fullmatch(r'(-I)?\$d/[\w./+-]+', arg):
            arg = arg.replace('$d/', '/src/repro/')
            folder = arg.removeprefix('-I')
            if lexical(folder) != folder:
                raise ValueError('Invalid include directory')
        elif arg not in ('-O2', '-g0', '-std=gnu99', '-std=gnu++98', '-fno-PIE',
                         '-fno-exceptions', '-fno-rtti', '-fno-jump-tables',
                         '-fasynchronous-unwind-tables', '-nostdinc', '-iquote', '-isystem'):
            raise ValueError('Unsafe response argument')
        lines.append("'" + arg + "'\n")
    return ''.join(lines).encode()


def include_name(recipe, file):
    # GCC spells a header found via a relative -I directory from þat
    # directory. Sources in þe build directory find þeir neighbours first.
    if recipe['source'].rsplit('/', 1)[0] == recipe['cwd']:
        return file
    args = iter(recipe['flags'])
    for arg in args:
        if arg[:2] != '-I':
            continue
        folder = arg[2:] or next(args, '')
        if not folder or folder[0] in '/-':
            continue
        prefix = recipe['cwd'] + '/' + ('' if folder == '.' else folder + '/')
        rest = file[len(prefix):]
        if file[:len(prefix)] == prefix and rest and rest[:3] != '../':
            return folder + '/' + rest
    return file


def gcdext_comments(data):
    if (sha(data) != 'f261bcf976d67021e75c0b38e36df70ffa3e28f82fd109b3955a48b8062a8137'
            or [i for i, c in enumerate(data) if c >= 128] != [1874, 4978]
            or data.count(bytes([177])) != 2):
        raise ValueError('Changed GMP comments')
    return data.replace(bytes([177]), '±'.encode())


def checked(name, data, expected=None):
    data.decode()
    if ((expected is not None and sha(data) != expected) or b'\0' in data or normalize(data) != data or
            normalize(name.encode()) != name.encode() or not re.fullmatch(r'[\w+./-]+', name)
            or lexical(name) != '/' + name):
        raise ValueError('Invalid guest input ' + name)
    return data


# Separate repeatability experiments. Keep cycle 2 as þe strict comparator
# and preserve original include spelling for direct comparison to attempts 9 and 13.
REPEATS = {269: [449, 60, 286, 223], 270: [446, 67, 163, 411],
           271: [452, 260, 373, 388], 272: [423, 457, 383, 447],
           273: [448, 443, 445, 230], 274: [364, 158, 235]}


def plan(base, number):
    if number in range(359, 369):
        from toolchain_local_sources import plan as local_plan
        return local_plan(base, number)
    if number not in REPEATS and number not in range(len(BATCHES)):
        raise ValueError('Unknown batch')
    for file, expected in PINS.items():
        if digest(base + '/' + file) != expected:
            raise ValueError('Changed evidence ' + file)
    inventory, cycle, resolution, views = [load(base + '/' + file) for file in PINS]
    external = {v['file']: v for v in inventory['units']}
    root = resolution['root']
    installed = base + '/native-pair-2'
    files, origins, units = {}, {}, {}

    def stage(name, data, origin):
        checked(name, data)
        if files.setdefault(name, data) != data:
            raise ValueError('Conflicting views ' + name)
        origins.setdefault(name, []).append(origin)

    stage('measure.c', MEASURE, dict(kind='measurement'))
    for i in (REPEATS[number] if number in REPEATS else BATCHES[number]):
        unit = resolution['units'][i]
        recipe = unit['recipe']
        view = views['projections'][i]
        key = view['file']
        stem = key.split('.')[0]
        ref = cycle['objects'][key]
        row = external[key]
        cpp = recipe['language'] == 'c++'
        src = recipe['source']
        if (view['late_binding'] or unit.get('late_binding') or i in (43, 44)
                or key != 'f%03d.' % i + ('ii' if cpp else 'i')
                or row['source'] != src or row['dependencies'] != view['dependencies']
                or view['recipe_sha256'] != recipe['recipe_sha256'] or view['obj'] != ref['obj']
                or digest(base + '/frontend-sources-2/' + key) != view['sha256']
                or digest(ref['file']) != ref['sha256'] or digest(src) != recipe['source_sha256']):
            raise ValueError('Changed unit ' + key)

        def relative(file):
            file = lexical(file)
            if file[:len(root)+1] != root + '/':
                raise ValueError(file)
            return normalize(file[len(root)+1:].encode()).decode()

        data = read_bytes(src)
        edit = None
        if i == 510:
            data = gcdext_comments(data)
            edit = dict(edit='UTF-8 plus-minus in comments', offsets=[1874, 4978], sha256=sha(data))
        header = root + '/recipe/guest/gcc-text.h'
        if header in row['dependencies']:
            directive = ('#include "' + header + '"').encode()
            if data.count(directive) != 1:
                raise ValueError('Unexpected recipe include ' + key)
            data = data.replace(directive, b'#include "/src/repro/recipe/guest/gcc-text.h"')
            edit = dict(edit='relocate recipe include', sha256=sha(data))
        if i == 666:
            data, edit = lexer_edit(base + '/display-3', unit)
            if edit != view['source_edit'] or edit != views['lexer']:
                raise ValueError('Changed lexer')
        name = relative(src)
        flags, dropped = flags_for(recipe)
        options = flags + ['-nostdinc']
        if cpp:
            overlay = relative(views['scopes'].get(recipe['cwd'], root + '/host'))
            options += ['-I$d/' + overlay, '-iquote', '$d/' + overlay,
                        '-iquote', '$d/' + name.rsplit('/', 1)[0]]
            name = stem + '/unit.cc'
            data = ('#line 1 "' + views['scratch'] + name + '"\n').encode() + data
        elif view['group'] in ('mpc', 'mpfr', 'libbacktrace', 'zlib') or (view['group'] == 'gmp' and i >= 486):
            # Preserve assertion filenames. Keep þe initial GMP pilot unchanged.
            data = ('#line 1 "' + src + '"\n').encode() + data
        stage(name, normalize(data), dict(kind=view['provenance'], original=src,
                                         original_sha256=recipe['source_sha256'], edit=edit))
        deps = []
        for file in row['dependencies']:
            info = views['headers'][file]
            raw = read_bytes(file)
            if sha(raw) != info['sha256']:
                raise ValueError('Changed header ' + file)
            dest = file[1:] if info['kind'] == 'host-system' else relative(file)
            dest = normalize(dest.encode()).decode()
            staged = raw
            # GCC assertions expand __FILE__ in headers even in unused functions.
            if ((view['group'] == 'gcc' and i != 348 and
                 dest.split('/')[0] in ('host', 'input', 'build')) or
                    dest in ('input/gcc-9.5.0/mpfr/src/lngamma.c', 'input/gcc-9.5.0/mpfr/src/jyn_asympt.c')):
                spelled = include_name(recipe, file) if number >= 126 and number not in REPEATS else file
                staged = ('#line 1 "' + spelled + '"\n').encode() + raw
            stage(dest, normalize(staged), dict(kind=info['kind'], original=file, original_sha256=sha(raw)))
            deps.append(dest)
        response = view['group'] in ('mpfr', 'zlib') or (cpp and number >= 29)
        remaining = iter(dropped)
        for arg in remaining:
            if arg[:2] in ('-D', '-U'):
                options.append(macro_option(arg, response))
            elif arg[:2] == '-I':
                folder = arg[2:] or next(remaining, '')
                if not folder or folder[0] == '-':
                    raise ValueError('Missing include directory')
                include = '-I$d/' + relative(folder if folder[:1] == '/' else recipe['cwd'] + '/' + folder)
                if include not in options:
                    options.append(include)
            elif arg[:2] != '-W' and arg != '-pedantic':
                raise ValueError(arg)
        if cpp:
            for suffix in SDK_SUFFIXES:
                options += ['-isystem', '$s' + suffix]
        unwind = 'usr/lib/gcc/x86_64-alpine-linux-musl/15.2.0/include'
        if unwind + '/unwind.h' in deps:
            options += ['-isystem', '$d/' + unwind]
        options += ['-isystem', '$d/usr/include']
        if response:
            stage(stem + '.rsp', response_bytes(options), dict(kind='recipe', unit=key))
        units[key] = dict(source=name, language=recipe['language'], options=options, flags=flags,
                          dependencies=deps, reference=ref, external_sha256=view['sha256'],
                          recipe_sha256=recipe['recipe_sha256'])
    return dict(accepted=False, installation=installed, frontends=native_tools(installed),
                preprocess=units, pins=PINS, projections=[
                    dict(file=k, sha256=sha(v), origins=origins[k]) for k, v in files.items()]), files


def steps(source):
    result = [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']]
    for key, item in source['preprocess'].items():
        stem = key.split('.')[0]
        prefix = './measure usage.log ' + stem
        options = ' '.join(item['options'])
        if any(p['file'] == stem + '.rsp' for p in source.get('projections', [])):
            options = '@$d/' + stem + '.rsp'
        cmd = ('d=/src/repro && s=$d/' + SDK + ' && ' + prefix +
               'p /usr/bin/gcc ' + options + ' -E -MD -MF ' + stem +
               '.d $d/' + item['source'] + ' -o ' + key)
        if len(cmd.encode()) > 840 or normalize(cmd.encode()) != cmd.encode():
            raise ValueError(cmd)
        result.append(['PREPROCESS', cmd, key + ' ' + stem + '.d usage.log'])
        result.append(['COMPILE', prefix + 'c /usr/bin/gcc ' + ' '.join(item['flags']) +
                       ' -c ' + key + ' -o ' + stem + '.o', stem + '.o'])
    return result


def prepare(base, run, number):
    source, files = plan(base, number)
    os.mkdir(run)
    for name, data in files.items():
        file = run + '/inputs/' + name
        os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
        write(file, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def dependencies(data, item):
    names = data.decode().replace('\\\n', ' ').split(':', 1)[1].split()
    actual = {lexical(v) for v in names}
    expected = {'/src/repro/' + v for v in item['dependencies'] + [item['source']]}
    # Alpine implicitly includes stdc-predef.h. Guest -nostdinc suppresses it.
    expected.discard('/src/repro/usr/include/stdc-predef.h')
    if actual != expected:
        raise ValueError(('Dependency mismatch', actual - expected, expected - actual))
    return names


def check_image(run, source, inputs, headers=None):
    scratch = tempfile.TemporaryDirectory()
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', run + '/package/seed-initramfs.gz'], cwd=root, check=True)
        installed = load(source['installation'] + '/package/package.json')['installed']
        if any(digest(root + k) != v for k, v in installed.items()):
            raise ValueError('Changed installed tools')
        for name, expected in (headers or {}).items():
            if digest(root + name) != expected:
                raise ValueError('Changed installed header ' + name)
        prefix = root + '/src/repro/'
        found = {folder[len(prefix):] + '/' + file if folder != prefix else file
                 for folder, _, names in os.walk(prefix) for file in names}
        if found != set(inputs) or any(read_bytes(prefix + k) != v for k, v in inputs.items()):
            raise ValueError('Unexpected packaged sources')
    finally:
        scratch.cleanup()


def bases_proof(base, data):
    if sha(data) != '54bc3d9f8c8fe1266c60ff66557c5fdbd7ff93614d062eda8e47d309d4e6e5c5':
        raise ValueError('Changed GMP object')
    candidate, = data_candidates(data)
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    scratch = tempfile.TemporaryDirectory()
    try:
        tables, _ = gmp_claims(root, scratch.name)
    finally:
        scratch.cleanup()
    claim = dict(tables['__gmpn_bases'], kind='member-table', artifact_sha256=sha(data))
    return strip_record(prove_member_table(data, candidate, claim))


def audit(base, run, number, planner=None):
    source, outputs = session(base, run)
    expected, inputs = (planner or plan)(base, number)
    if source != expected:
        raise ValueError('Changed preprocessing recipe')
    check_image(run, source, inputs)
    usage = usage_records(outputs['usage.log'])
    records = {}
    for key, item in source['preprocess'].items():
        stem = key.split('.')[0]
        obj = stem + '.o'
        data = outputs[obj]
        ref = item['reference']
        original = read_bytes(ref['file'])
        pre = outputs[key]
        checked(key, pre)
        proofs = [bases_proof(base, data)] if key == 'f567.i' else []
        record = elf_record(obj, data, 1, [], proofs)
        record.update(identical=data == original, reference_sha256=ref['sha256'],
                      declared_table_errors=declared_tables(Image(data), data),
                      preprocessing_sha256=sha(pre), external_sha256=item['external_sha256'],
                      actual_inputs=dependencies(outputs[stem + '.d'], item),
                      preprocess_usage=usage[stem + 'p'], compile_usage=usage[stem + 'c'])
        records[key] = record
    passed = (len(usage) == 2 * len(records) and
              all(v['wait_status'] == 0 and v['max_rss_kib'] > 0 for v in usage.values()) and
              all(v['passed'] and v['identical'] and not v['declared_table_errors'] for v in records.values()))
    report = dict(accepted=False, source_passed=passed, objects=records,
                  inputs_sha256=digest(run + '/inputs/projections.json'),
                  session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    if 'local_sources' in source:
        from toolchain_local_sources import compare
        report['include_changes'] = compare(base, source, outputs)
    file = run + '/guest/source-audit.json'
    if os.access(file, os.F_OK):
        if load(file) != report:
            raise ValueError('Changed source audit')
    else:
        save(file, report)
    print('SOURCE_PASSED=' + str(passed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    (audit if args.audit else prepare)(args.base, args.run, args.number)
    raise SystemExit(2)
