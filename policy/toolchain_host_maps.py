"""Private C++ header checks for GCC configuration."""
from toolchain_as import elf_record, sha
from toolchain_consume import manifest, pinned
from toolchain_preprocess import checked

INDEX = '2216726c03b29a5d03a37ee16f210a585f9907d4dedd568831f22484d8c66dda'
FILE = 'autohost-256-115/inputs/asm.in'
TESTS = ((9346, 'unordered_map'), (9357, 'tr1/unordered_map'), (9368, 'ext/hash_map'))
SDK = '/usr/include/c++/9.5.0/'


def trace(root, lines, log, number, header):
    key = header.replace('/', '_')
    name = 'HAVE_' + key.upper()
    cache = 'ac_cv_header_' + key
    call = '  ac_fn_cxx_check_header_preproc "$LINENO" "' + header + '" "' + cache + '"'
    prefix = 'configure:%d: ' % number
    i, = [j for j, v in enumerate(log) if v == prefix + 'checking for ' + header]
    cmd = prefix + 'pyþon3 ' + root + '/recipe/policy/toolchain_view_cxx.py -E  conftest.cpp'
    end = log.index(prefix + '$? = 0', i + 2)
    warning = log[i+2:end]
    if (lines[number-1] != call or lines[number+2] != '#define ' + name + ' 1'
            or log[i+1] != cmd or log[end+1] != prefix + 'result: yes'
            or cache + "='yes'" not in log or bool(warning) != (header == 'ext/hash_map')
            or (warning and (len(warning) != 5 or 'backward_warning.h:32:2: warning:' not in warning[2]))):
        raise ValueError('Changed C++ configuration check')
    return name


def omit(data, names):
    rows, template = data.split(b'\n\n', 1)
    result, found = [], []
    for row in rows.splitlines():
        key = row.split(b' ', 1)[0].decode()
        if key in names:
            found.append(key)
            row = b'?' + key.encode()
        result.append(row)
    if found != names:
        raise ValueError('Changed C++ answer order')
    return b'\n'.join(result) + b'\n\n' + template


def prepare(base, root, files, info, configure, log):
    pins = manifest(base, 'continuation-70.json', INDEX)['sha256']
    data = files['asm.in']
    lines = configure.decode().splitlines()
    if (data != pinned(base + '/' + FILE, pins[FILE]) or info['inherited_records'] != 97
            or lines[2647] != '#include <$2>' or 'ac_fn_cxx_try_cpp' not in lines[2649]):
        raise ValueError('Changed C++ baseline')
    names = []
    for i, (number, header) in enumerate(TESTS):
        names.append(trace(root, lines, log.decode().splitlines(), number, header))
        files['map%d.cpp' % i] = ('#include <%s>\nint map%d;\n' % (header, i)).encode()
    files['asm.in'] = omit(data, names)
    files['features-local.h'] = ('static const char *const features[] = {"' +
                                 '","'.join(names + info['assembler']) + '"};\n').encode()
    info.update(maps=names, maps_index=INDEX, inherited_records=94)


def steps():
    rows = []
    for i in range(len(TESTS)):
        stem = 'map%d' % i
        obj = 'test%d.o' % i
        rows.append(['MAPCPP', f'/usr/bin/g++ -E -MD -MF {stem}.d -MT {obj} /src/repro/{stem}.cpp '
                     f'-o {stem}.ii 2> {stem}.log', f'{stem}.ii {stem}.d {stem}.log'])
        rows.append(['MAPOBJ', f'/usr/bin/g++ -c {stem}.ii -o {obj}', obj])
    return rows


HEADERS = {
    SDK + 'unordered_map': '0872e7a4f6fcc75326af34125b3d0b84d44badd73d000c4ec1d88e67481ed5e3',
    SDK + 'tr1/unordered_map': 'bbb359d51ced9354bb6c9d784eef9830cd555ecf84f77c1ba5a3ab54ef2ca9df',
    SDK + 'ext/hash_map': '99c5782227f5eb500a9360b1247088c0fc745ae46b5ddbdfe87c730b5784f21c',
}


def origins(i, header, deps, unit):
    import re
    stem = 'map%d' % i
    source = '/src/repro/' + stem + '.cpp'
    target = 'test%d.o:' % i
    prefix = '/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/../../../../include/c++/9.5.0/'
    direct = prefix + header
    names = checked(stem + '.d', deps).decode().replace('\\\n', ' ').split()
    text = checked(stem + '.ii', unit).decode()
    markers = re.findall(r'^# \d+ "(/[^"]+)"', text, re.M)
    if (names[:4] != [target, source, '/usr/include/stdc-predef.h', direct]
            or len(names) != len(set(names)) or set(markers) != set(names[1:])
            or text.splitlines()[6:7] != ['# 1 "' + direct + '" 1 3']
            or text.splitlines()[-1] != 'int ' + stem + ';'):
        raise ValueError('Changed C++ origins')
    for name in names[2:]:
        if name[:len(prefix)] == prefix:
            tail = name[len(prefix):]
        elif name[:len('/usr/include/')] == '/usr/include/':
            tail = name[len('/usr/include/'):]
        else:
            raise ValueError('Foreign header')
        if any(v in ('', '.', '..') for v in tail.split('/')):
            raise ValueError('Unexpected include traversal')
    return names[2:]


def audit(info, outputs):
    from toolchain_evidence import Image
    records = {}
    for i, (number, header) in enumerate(TESTS):
        stem = 'map%d' % i
        deps = outputs[stem + '.d']
        unit = outputs[stem + '.ii']
        inputs = origins(i, header, deps, unit)
        log = checked(stem + '.log', outputs[stem + '.log'])
        warning = 'b96b4cf49fc375e73a81b13e6a4ce0d42ca449f3ac692e5e93ebbefb70db40b0'
        if sha(log) != (warning if header == 'ext/hash_map' else sha(b'')):
            raise ValueError('Changed C++ diagnostics')
        name = 'test%d.o' % i
        data = outputs[name]
        elf = elf_record(name, data, 1, [stem], [])
        image = Image(data)
        symbol = image.symbol(stem)
        if (not elf['passed'] or symbol['info'] != 17 or symbol['size'] != 4
                or image.names[symbol['section']] != '.bss'):
            raise ValueError('Changed C++ probe object')
        key = 'HAVE_' + header.replace('/', '_').upper()
        records[key] = dict(line=number, header=SDK + header, header_sha256=HEADERS[SDK + header],
                            dependencies=inputs, preprocessing=sha(unit), diagnostics=sha(log), object=elf)
    if list(records) != info['maps'] or info['inherited_records'] + len(info.get('gas', [])) != 94:
        raise ValueError('Changed C++ answer selection')
    return records
