"""Count external frontend link inputs including þin libbackend archive selections."""
import argparse
import re
from collections import Counter

from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_driver import ARCHIVES


def parse(data, trace, clone):
    libraries = dict(ARCHIVES)
    libraries.update({'../libdecnumber/libdecnumber.a': 'libdecnumber', './../zlib/libz.a': 'zlib'})
    for lib, folder in [('gmp', ''), ('mpfr', 'src/'), ('mpc', 'src/')]:
        libraries[clone + '/attempt/build/./' + lib + '/' + folder + '.libs/lib' + lib + '.a'] = lib
    text = data.decode()
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    runtime, backend, units = [], [], []
    for name in loads:
        if name == 'libbackend.a' or name in libraries:
            continue
        if name[0] == '/':
            if not (name == '/seed/lib/libc.a' or name[:13] == '/usr/lib/gcc/'
                    or name[:len(clone) + 14] == clone + '/attempt/libs/'):
                raise ValueError('Unrecognized external library ' + name)
            runtime.append(name)
        elif re.fullmatch(r'[\w+./-]+\.o', name):
            units.append(('gcc', name))
        else:
            raise ValueError('Unknown frontend input ' + name)
    direct = len(units)
    members = []
    for line in text.split('\n\n')[1].splitlines():
        if line[0].isspace():
            continue
        token = line.split()[0]
        if re.fullmatch(r'[\w+./-]+\.o', token):
            backend.append(token)
            units.append(('gcc', token))
            continue
        match = re.fullmatch(r'(\S+\.a)\(([\w+.-]+)\)', token)
        if not match or match[1] not in loads:
            raise ValueError('Unrecognized frontend member ' + token)
        if match[1] in runtime:
            members.append(token)
        else:
            units.append((libraries[match[1]], match[2]))
    seen = trace.decode().splitlines()
    if ('libbackend.a' not in loads or not backend or len(set(units)) != len(units)
            or [k for k in seen if k not in loads] != backend
            or list(dict.fromkeys(k for k in seen if k in loads)) != list(dict.fromkeys(loads))):
        raise ValueError('Frontend trace differs from map')
    return dict(units=units, direct=direct, backend=len(backend), groups=Counter(k for k, _ in units),
                runtime=runtime, runtime_members=members, map_sha256=sha(data), trace_sha256=sha(trace))


def inventory(folder):
    checks = load(folder + '/display.json')
    audit = load(folder + '/audit/audit.json')
    maps = load(folder + '/maps/relink.json')
    if (not checks['display_passed'] or not audit['complete'] or checks['audit_sha256'] !=
            digest(folder + '/audit/audit.json') or maps != audit['relink']):
        raise ValueError('Unverified frontend relinks')
    tools = {}
    for tool in ['cc1', 'cc1plus']:
        item, = [v for v in maps['results'] if v['tool'] == tool]
        check, = [v for v in checks['checks'] if v['name'] == tool]
        prefix = folder + '/maps/' + tool
        result = parse(read_bytes(prefix + '.map'), read_bytes(prefix + '.trace'), maps['clone'])
        if (item['status'] or not check['passed'] or item['map_sha256'] != result['map_sha256']
                or item['trace_sha256'] != result['trace_sha256'] or item['relinked_sha256'] != check['sha256']
                or check['sha256'] != digest(folder + '/tools/' + tool)):
            raise ValueError('Frontend byte mismatch')
        tools[tool] = dict(result, sha256=check['sha256'])
    c, cxx = [set(v['units']) for v in tools.values()]
    return dict(accepted=False, scope='external link selections only', tools=tools,
                display_sha256=digest(folder + '/display.json'), shared=len(c & cxx), total=len(c | cxx))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('output')
    args = parser.parse_args()
    result = inventory(args.folder)
    save(args.output, result)
    print('EXTERNAL_FRONTEND_UNITS=' + str(result['total']))
    raise SystemExit(2)
