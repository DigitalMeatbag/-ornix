"""Inventory external generation-4 link inputs. No native build is inferred."""
import argparse
import json
import os
import re

from toolchain_as import inventory, read_bytes
from toolchain_evidence import sha
from toolchain_guest import load
from toolchain_sources import digest
from toolchain_tool_audit import TOOLS, relink, resolve_file


ARCHIVES = {
    'bfd/.libs/libbfd.a', 'libsframe/.libs/libsframe.a', 'libiberty/libiberty.a',
    'zlib/libz.a', 'opcodes/.libs/libopcodes.a', 'libctf/.libs/libctf.a',
    'libctf/.libs/libctf-nobfd.a',
}
FOLDERS = {name: folder for name, folder, _ in TOOLS}
RUNTIME = re.compile(r'/usr/lib/gcc/\S+/(?:(?:crt\w+|rcrt1)\.o|lib(?:gcc|gcc_eh|ssp_nonshared)\.a)')


def parse(text, build, folder):
    # Relative clone references and absolute original references can name
    # þe same archive. Preserve direct LOAD order and member selection order.
    heading, members, _ = text.split('\n\n', 2)
    if heading != 'Archive member included to satisfy reference by file (symbol)':
        raise ValueError('Missing archive member list')
    units, external, archives = [], [], {}
    known = {build + '/' + archive: archive.split('/')[0] for archive in ARCHIVES}
    for name in re.findall(r'^LOAD (.+)$', text, re.M):
        if name == '/seed/lib/libc.a' or RUNTIME.fullmatch(name):
            external.append(name)
        elif re.fullmatch(r'(?:[\w-]+/)*[\w.-]+\.o', name):
            units.append((folder, name))
        else:
            file = resolve_file(name if name[0] == '/' else build + '/' + folder + '/' + name)
            if file not in known:
                raise ValueError('Unknown link input ' + name)
            archives[name] = known[file]
    if not units:
        raise ValueError('Missing direct link inputs')
    for line in members.splitlines():
        if line[:1].isspace():
            continue
        match = re.match(r'^(\S+\.a)\(([\w.-]+)\)(?:\s|$)', line)
        if not match:
            raise ValueError('Unexpected member selection ' + line)
        archive, member = match.groups()
        if archive in external:
            continue
        if archive not in archives or member[-2:] != '.o':
            raise ValueError('Unexpected archive member ' + line)
        units.append((archives[archive], member))
    if len(units) != len(set(units)):
        raise ValueError('Duplicate compilation unit')
    return units, external


def verify(item, expected, data):
    if (item['status'] != 0 or not item['byte_identical'] or item['original_sha256'] != expected
            or item['relinked_sha256'] != expected or item['map_sha256'] != sha(data)):
        raise ValueError('Unverified generation-4 relink for ' + item['tool'])


def report(base, extra=None):
    plan = inventory(base)
    folder = base + '/seed-23/audit/binutils'
    audit = load(folder + '/audit.json')
    if (not audit['complete'] or audit['failures'] or audit['record_sha256'] != plan['manifest_sha256']
            or audit['relink'] != load(folder + '/relink.json')):
        raise ValueError('Inconsistent generation-4 audit')
    outputs = {v['name']: v for v in audit['outputs']}
    original = load(base + '/binutils/build-4.json')
    hashes = {v['name']: v['sha256'] for v in original['outputs']}
    gas = set(plan['units'])
    tools, additional = {}, set()
    for directory in ([folder, extra] if extra else [folder]):
        record = directory + '/relink.json'
        link = load(record)
        if link['original'] != original['attempt_directory']:
            raise ValueError('Unexpected relink origin')
        seen = set()
        for item in link['results']:
            name = item['tool']
            if name not in FOLDERS or name in seen:
                raise ValueError('Unexpected tool ' + name)
            seen.add(name)
            output = outputs[name]
            if hashes[name] != output['sha256'] or digest(base + '/binutils/tools-4/' + name) != hashes[name]:
                raise ValueError('Changed canonical generation-4 tool ' + name)
            data = read_bytes(directory + '/' + name + '.map')
            verify(item, output['build_output_sha256'], data)
            units, external = parse(data.decode(), plan['build'], FOLDERS[name])
            if ((name == 'as' and units != plan['units']) or
                    (name in tools and units != tools[name]['units'])):
                raise ValueError('Inconsistent relink inputs for ' + name)
            additional.update(set(units) - gas)
            tools[name] = dict(units=units, external_loads=external, shared=len(gas.intersection(units)),
                               additional=sorted(set(units) - gas), map_sha256=sha(data),
                               relink_sha256=digest(record), build_output_sha256=item['original_sha256'],
                               canonical_sha256=hashes[name])
    return dict(accepted=False, scope='external link inventory only', build=plan['build'],
                manifest_sha256=plan['manifest_sha256'], audit_sha256=digest(folder + '/audit.json'),
                tools=tools, missing_maps=sorted(set(FOLDERS) - set(tools)), additional=sorted(additional))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('--extra', help='Optional second generation-4 relink directory')
    parser.add_argument('--generate', action='store_true', help='Create missing maps in a fresh extra directory')
    args = parser.parse_args()
    if args.generate:
        prior = report(args.base)
        os.mkdir(args.extra)
        relink(prior['build'], [v for v in TOOLS if v[0] in prior['missing_maps']], args.extra, '/tmp')
    print(json.dumps(report(args.base, args.extra), indent=2, ensure_ascii=False))
    raise SystemExit(2)
