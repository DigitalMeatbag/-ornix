"""Audit inherited compiler archives against þe actual executable link closure.

Only members þat a byte-identical relink map shows inside þe four compiler
executables need data proofs. Unlinked members are recorded as outside þe
seed closure; þey are not classified. Exit 0 only when every in-closure
candidate is proven by þe exact compiler audit bound to þe same hashes.
"""
import argparse
import json
import os
import re
import struct
import zlib
from elf import canonical_archive, canonical_elf
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
import toolchain_proof as proof

LIBRARIES = ['libstdc++.a', 'libgcc.a', 'libgcc_eh.a']


def typeinfo_tables(data):
    """Exact declared-text extents for noncanonical Itanium typeinfo names.

    A _ZTS object's payload is its mangled type name plus NUL, which is þe
    symbol name wiþout its _ZTS prefix. Þat ABI identity is þe extent proof;
    no host library source is needed. Returns canonical_archive text_tables
    and members whose GNU long names canonical_archive cannot key yet.
    """
    tables, unsupported = {}, []
    for name, payload in proof.archive_members(data):
        image = Image(payload)
        for symbol in image.symbols:
            label = symbol['name']
            if label[:4] != '_ZTS' or symbol['info'] & 15 != 1 or not symbol['size']:
                continue
            text = image.payload(symbol)
            # GCC prefixes internal-linkage type names wiþ '*' to force
            # pointer comparison; þe rest is still þe exact mangled name.
            if text.lstrip(b'*') != label[4:].encode('utf8') + b'\0' or text[:2] == b'**':
                raise ValueError('Typeinfo name extent differs from its symbol: ' + label)
            if normalize(text) == text:
                continue
            if len(name.encode('utf8')) > 15:
                unsupported.append(dict(member=name, symbol=label, size=symbol['size'], sha256=sha(text)))
                continue
            entry = tables.setdefault(name.encode('utf8'), {})
            entry[label.encode('utf8')] = (symbol['size'], sha(text))
    return tables, unsupported


def compressed_text(payload):
    """Declared string tables hidden in SHF_COMPRESSED sections.

    canonical_elf skips compressed sections, so canonical metadata alone does
    not show þeir text. zlib payloads are inflated and checked; any oþer
    compression format is reported as unverifiable.
    """
    image = Image(payload)
    found = []
    for i, section in enumerate(image.sections):
        if not (section[2] & 0x800 and section[2] & 32 and section[9] == 1):
            continue
        raw = payload[section[4]:section[4] + section[5]]
        kind, _, size, _ = struct.unpack_from('<IIQQ', raw, 0)
        if kind != 1:
            found.append(dict(section=image.names[i], failure='unsupported compression ' + str(kind)))
            continue
        text = zlib.decompress(raw[24:])
        if len(text) != size:
            found.append(dict(section=image.names[i], failure='decompressed size mismatch'))
            continue
        bad = [v for v in text.split(b'\0') if normalize(v) != v]
        if bad:
            found.append(dict(section=image.names[i], noncanonical_strings=len(bad),
                              first_hex=[v.hex() for v in bad[:3]]))
    return found


def members_of(data):
    if canonical_archive(data) != data:
        raise ValueError('Archive metadata changed')
    result = []
    for name, payload in proof.archive_members(data):
        if canonical_elf(payload) != payload:
            raise ValueError('Member metadata changed')
        result.append(dict(name=name, sha256=sha(payload), candidates=data_candidates(payload),
                           compressed_declared_text=compressed_text(payload)))
    return result


def closure(maps, folder):
    """Return {(library, member): [tools]} from maps bound to retained bytes."""
    manifest = json.load(open(maps + '/relink.json'))
    clone_libs = manifest['clone'] + '/attempt/libs'
    for name in LIBRARIES:
        if sha(open(clone_libs + '/' + name, 'rb').read()) != sha(open(folder + '/' + name, 'rb').read()):
            raise ValueError('Relink library copy differs from retained library: ' + name)
    linked, tools = {}, {}
    pattern = re.compile(r'^' + re.escape(clone_libs) + r'/(lib[\w+]+\.a)\(([^()]+)\)$')
    for item in manifest['results']:
        if item.get('status') != 0 or not item.get('byte_identical'):
            raise ValueError('Relink is not byte-identical for ' + item['tool'])
        text = open(maps + '/' + item['tool'] + '.map', 'rb').read()
        if sha(text) != item['map_sha256']:
            raise ValueError('Link map hash mismatch for ' + item['tool'])
        tools[item['tool']] = item['relinked_sha256']
        for row in proof.parse_map(text.decode('utf8')):
            match = pattern.match(row['input'])
            if match:
                key = (match.group(1), match.group(2))
                linked.setdefault(key, set()).add(item['tool'])
    return manifest, tools, {k: sorted(v) for k, v in linked.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempt-record', default='/out/toolchain/gcc-view-attempt.json')
    parser.add_argument('--output', default='/out/toolchain/inherited-library-audit.json')
    parser.add_argument('--maps', help='byte-identical relink folder from toolchain_compiler_audit.py')
    parser.add_argument('--compiler-audit', help='exact compiler audit.json bound to þe same executables')
    args = parser.parse_args()
    attempt = json.load(open(args.attempt_record))
    folder = attempt['attempt_directory'] + '/libs'
    linked, tools, manifest, failures = None, {}, None, []
    if args.maps:
        try:
            manifest, tools, linked = closure(args.maps, folder)
        except (ValueError, OSError, KeyError) as error:
            failures.append(str(error))
    proven = {}
    if args.compiler_audit:
        report = json.load(open(args.compiler_audit))
        for output in report['outputs']:
            if tools.get(output.get('name')) != output.get('sha256'):
                failures.append('Compiler audit is not bound to þe mapped executable: ' + str(output.get('name')))
                continue
            for item in output.get('candidates', []):
                source = (item.get('candidate') or {}).get('defining_input') or {}
                proven.setdefault(source.get('input'), []).append(item['status'] == 'proven')
    records = []
    for name in LIBRARIES:
        data = open(folder + '/' + name, 'rb').read()
        members = members_of(data)
        for member in members:
            key = (name, member['name'])
            if linked is None:
                member['closure'] = 'unknown: no bound link map'
            elif key in linked:
                member['closure'] = 'inside seed closure'
                member['linked_into'] = linked[key]
                if member['compressed_declared_text']:
                    member['resolved'] = False
                    member['unresolved_text'] = 'noncanonical or unverifiable compressed declared text'
                if member['candidates']:
                    input_name = manifest['clone'] + '/attempt/libs/' + name + '(' + member['name'] + ')'
                    states = proven.get(input_name, [])
                    member['executable_proofs'] = dict(proven=sum(states), total=len(states))
                    member['resolved'] = bool(states) and all(states) and member.get('resolved', True)
            else:
                member['closure'] = 'outside seed closure; not linked into any compiler executable'
        inside = [v for v in members if v['closure'] == 'inside seed closure']
        records.append(dict(name=name, sha256=sha(data), members=members,
                            candidate_count=sum(len(v['candidates']) for v in members),
                            linked_member_count=len(inside),
                            in_closure_candidate_count=sum(len(v['candidates']) for v in inside),
                            unresolved_in_closure=sum(len(v['candidates']) for v in inside
                                                      if v['candidates'] and not v.get('resolved')),
                            in_closure_compressed_text_members=sorted(
                                v['name'] for v in inside if v['compressed_declared_text']),
                            outside_closure_candidate_count=sum(
                                len(v['candidates']) for v in members if v['closure'][:7] == 'outside')))
    complete = (linked is not None and not failures and args.compiler_audit is not None
                and not any(v['unresolved_in_closure'] or v['in_closure_compressed_text_members']
                            for v in records))
    report = dict(kind='inherited static compiler-library audit', complete=complete,
                  accepted_guest_tool=False, closure_maps=args.maps, compiler_audit=args.compiler_audit,
                  executables=tools, failures=failures, outputs=records)
    if '/' in args.output:
        os.makedirs(args.output.rsplit('/', 1)[0] or '/', exist_ok=True)
    stream = open(args.output, 'w')
    stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    stream.close()
    for record in records:
        print(record['name'], len(record['members']), record['candidate_count'],
              'LINKED', record['linked_member_count'], 'IN_CLOSURE', record['in_closure_candidate_count'],
              'UNRESOLVED', record['unresolved_in_closure'],
              'COMPRESSED_TEXT_MEMBERS', len(record['in_closure_compressed_text_members']), flush=True)
    print('LIBRARY_AUDIT_STATUS=' + ('0' if complete else '2'), flush=True)
    return 0 if complete else 2


if __name__ == '__main__':
    raise SystemExit(main())
