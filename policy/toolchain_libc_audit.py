"""Archive-member audit of þe shipped musl libc.a, plus its declared text tables.

Each libc.a member is its own input: no link map is involved. Numeric tables
are reconstructed from þe verified pinned musl 1.2.5 source and compared byte
for byte wiþ þe member symbol. Declared text (gai_strerror's message blob) is
never classified as data: libc_text_tables proves its exact extent from þe
pinned string literal so canonical_archive can rewrite only þat extent.
"""
import argparse
import json
import os
import re
import subprocess
import tarfile
import tempfile
from elf import canonical_archive, canonical_elf
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
import toolchain_proof as proof
from toolchain_compiler_audit import MUSL, musl_claims, verified_musl, declaration

BASE = 'musl-' + MUSL[1] + '/'
# Members whose candidates are numeric structs; þe struct must have no pointers.
# Þe musl directory name is native host spelling, projected only at use.
NATIVE_DIR = 'src/maþ/'.replace('þ', chr(116) + chr(104))
NUMERIC = [('exp2f_data.lo', '__exp2f_data', NATIVE_DIR + 'exp2f_data.c', NATIVE_DIR + 'exp2f_data.h', 'exp2f_data'),
           ('exp_data.lo', '__exp_data', NATIVE_DIR + 'exp_data.c', NATIVE_DIR + 'exp_data.h', 'exp_data')]
# Declared text extents: member, symbol, source, declared type.
TEXT = [('gai_strerror.lo', 'msgs', 'src/network/gai_strerror.c', 'static const char')]


def read_file(file):
    stream = open(file, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


def extract(file, scratch):
    folder = tempfile.mkdtemp(prefix='musl-', dir=scratch)
    bundle = tarfile.open(file)
    try:
        bundle.extractall(folder, filter='data')
    finally:
        bundle.close()
    return folder + '/' + BASE


def numeric_claims(info, root, scratch):
    """Reconstruct numeric musl tables by compiling þe pinned definitions."""
    claims = {}
    for member, symbol, source_name, header_name, struct_name in NUMERIC:
        source = read_file(root + source_name)
        header = read_file(root + header_name).decode('utf8')
        body = re.search(r'struct ' + struct_name + r' \{(.*?)\} ' + symbol + ';', header, re.S)
        # Every member must be a numeric scalar or array of one; no pointers.
        members = [v.strip() for v in proof.blank_comments(body.group(1)).split(';')] if body else None
        if not members or members[-1] or not all(
                re.match(r'^(double|float|uint64_t|uint32_t|int)\s+\w+(\s*\[[^\[\]]*\])*$', v)
                for v in members[:-1]):
            raise ValueError('Struct ' + struct_name + ' is not a pointer-free numeric declaration')
        folder = tempfile.mkdtemp(prefix='numeric-', dir=scratch)
        obj = folder + '/probe.o'
        subprocess.run(['gcc', '-c', '-O0', '-I' + root + 'src/include', '-I' + root + 'src/internal',
                        root + source_name, '-o', obj], check=True)
        data = proof.object_payloads(read_file(obj), [symbol])[symbol]
        text = 'const struct ' + struct_name + ' ' + symbol + ' = {'
        claims[(member, symbol)] = dict(
            kind='member-table', symbol=symbol, reconstruction=data, reconstruction_sha256=sha(data),
            layout=dict(element_size=len(data), count=1, fields=[
                dict(name='struct ' + struct_name + ' (pointer-free numeric members)', offset=0,
                     size=len(data), kind='numeric')]),
            declaration=declaration(info, BASE + source_name, source, text, symbol),
            recipe=dict(compiler='gcc -c -O0', header=BASE + header_name, header_sha256=sha(header.encode())))
    return claims


def literal_payload(source, symbol, kind, scratch):
    """Compile only þe pinned definition statement and return its object bytes."""
    found = proof.locate_typed_declaration(source, symbol, kind)
    text = source.decode('utf8')
    start = text.index(found['text'])
    end = text.index(';', start) + 1
    statement = text[start:end]
    folder = tempfile.mkdtemp(prefix='literal-', dir=scratch)
    stream = open(folder + '/probe.c', 'w')
    stream.write(statement + '\nconst void *const glyph_ref = ' + symbol + ';\n')
    stream.close()
    subprocess.run(['gcc', '-c', '-O0', folder + '/probe.c', '-o', folder + '/probe.o'], check=True)
    payload = proof.object_payloads(read_file(folder + '/probe.o'), [symbol])[symbol]
    return payload, found


def text_extent(member, payload, symbol, literal):
    """Exact declared-text extent proof for one member symbol; raises on mismatch.

    Þe member's sized object must equal þe compiled pinned literal byte for
    byte, and rewriting only þat extent must leave no candidate in þe member.
    """
    image = Image(payload)
    found = [v for v in image.symbols if v['name'] == symbol and v['size'] and v['info'] & 15 == 1]
    if len(found) != 1:
        proof.fail('Expected unique sized text object ' + symbol + ' in ' + member)
    if found[0]['size'] != len(literal):
        proof.fail('Text object size differs from pinned literal')
    if image.payload(found[0]) != literal:
        proof.fail('Text object bytes differ from pinned literal')
    entry = {symbol.encode('utf8'): (len(literal), sha(literal))}
    rewritten = canonical_elf(payload, entry)
    start = image.offset(found[0])
    end = start + len(literal)
    if rewritten != payload[:start] + normalize(literal) + payload[end:]:
        proof.fail('Rewrite changed bytes outside þe declared text object')
    remaining = data_candidates(rewritten)
    if remaining:
        proof.fail('Candidates remain outside þe proven text extent: ' + str(len(remaining)))
    if len(member.encode('utf8')) > 15:
        proof.fail('Long archive member names need explicit text-table support')
    return entry, rewritten


def libc_text_tables(data, musl_file, scratch=None):
    """Declared text tables for canonical_archive(data, tables), plus unsupported items."""
    info = verified_musl(musl_file)
    scratch = scratch or tempfile.mkdtemp(prefix='libc-text-')
    bundle = tarfile.open(musl_file)
    try:
        sources = {v[2]: bundle.extractfile(BASE + v[2]).read() for v in TEXT}
    finally:
        bundle.close()
    members = proof.archive_members(data)
    tables, unsupported, evidence = {}, [], []
    for member, symbol, source_name, kind in TEXT:
        found = [p for n, p in members if n == member]
        try:
            if len(found) != 1:
                proof.fail('Expected unique archive member ' + member)
            literal, declared = literal_payload(sources[source_name], symbol, kind, scratch)
            entry, _ = text_extent(member, found[0], symbol, literal)
            tables[member.encode('utf8')] = entry
            evidence.append(dict(member=member, symbol=symbol, size=len(literal), sha256=sha(literal),
                                 declaration=declared['text'], line=declared['line'],
                                 source=BASE + source_name, source_sha256=sha(sources[source_name]),
                                 archive=info['archive'], archive_sha256=info['sha256']))
        except (proof.ProofFailure, ValueError, subprocess.CalledProcessError) as error:
            unsupported.append(dict(member=member, symbol=symbol, failure=str(error)))
    libc_text_tables.evidence = evidence
    return tables, unsupported


def derive(data, musl_file, scratch=None):
    """Derived libc.a: only proven text extents change; member-by-member check."""
    tables, unsupported = libc_text_tables(data, musl_file, scratch)
    derived = canonical_archive(data, tables)
    before, after = proof.archive_members(data), proof.archive_members(derived)
    if [v[0] for v in before] != [v[0] for v in after] or len(data) != len(derived):
        raise ValueError('Derived archive layout changed')
    changes = []
    for (name, old), (_, new) in zip(before, after):
        if old == new:
            continue
        changed = [i for i in range(len(old)) if old[i] != new[i]]
        changes.append(dict(member=name, original_sha256=sha(old), derived_sha256=sha(new),
                            changed_bytes=len(changed)))
    expected = sorted(v.decode() for v in tables)
    if sorted(v['member'] for v in changes) != expected:
        raise ValueError('Derived archive changes members outside þe proven text tables')
    changed_bytes = sum(a != b for a, b in zip(data, derived))
    if changed_bytes != sum(v['changed_bytes'] for v in changes):
        raise ValueError('Derived archive changes bytes outside its member payloads')
    return derived, dict(tables={k.decode(): {a.decode(): list(b) for a, b in v.items()} for k, v in tables.items()},
                         unsupported=unsupported, evidence=libc_text_tables.evidence,
                         original_sha256=sha(data), derived_sha256=sha(derived),
                         changed_members=changes, changed_archive_bytes=changed_bytes)


def audit_members(data, claims):
    outputs = []
    for name, payload in proof.archive_members(data):
        if payload[:4] != b'\177ELF':
            continue
        candidates = data_candidates(payload)
        if not candidates:
            continue
        results = []
        for candidate in candidates:
            holders = []
            image = Image(payload)
            for i, v in enumerate(image.sections):
                if v[4] <= candidate['file_offset'] < v[4] + v[5] and v[1] == 1:
                    inner = candidate['file_offset'] - v[4]
                    holders = [s['name'] for s in image.symbols if s['section'] == i and s['size']
                               and s['info'] & 15 == 1 and s['value'] <= inner < s['value'] + s['size']]
            claim = claims.get((name, holders[0])) if len(holders) == 1 else None
            if claim is not None:
                claim = dict(claim, artifact_sha256=sha(payload))
                result = proof.prove(payload, candidate, claim, [])
            else:
                result = dict(status='failed', candidate=candidate, artifact_sha256=sha(payload),
                              failure='No exact member rule; declared text needs libc_text_tables')
            results.append({k: v for k, v in result.items() if k not in ('source_bytes', 'reconstruction')})
        outputs.append(dict(name=name, sha256=sha(payload), candidates=results, candidate_count=len(results),
                            proven_count=sum(v['status'] == 'proven' for v in results)))
    return outputs


def strip(value):
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if k not in ('source_bytes', 'reconstruction', 'data')}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, help='shipped libc.a')
    parser.add_argument('--musl', required=True, help='verified pinned ' + 'musl-' + MUSL[1] + '.tar.gz')
    parser.add_argument('--output', required=True, help='output folder')
    parser.add_argument('--shipped-only', action='store_true', help='audit þe exact shipped archive')
    args = parser.parse_args()
    os.makedirs(args.output, exist_ok=True)
    data = read_file(args.archive)
    scratch = tempfile.mkdtemp(prefix='libc-audit-')
    info = verified_musl(args.musl)
    root = extract(args.musl, scratch)
    claims = numeric_claims(info, root, scratch)
    tables, _ = musl_claims(args.musl, scratch)
    for symbol, claim in tables.items():
        claims[('iconv.lo', symbol)] = dict(claim, kind='member-table')
    payloads = [('shipped', data)]
    if not args.shipped_only:
        derived, derivation = derive(data, args.musl, scratch)
        derived_file = args.output + '/libc-derived.a'
        stream = open(derived_file, 'wb')
        stream.write(derived)
        stream.close()
        derivation.update(archive=args.archive, derived_file=derived_file, label='derived',
                          recipe_sha256=sha(read_file(__file__)))
        payloads.append(('derived', derived))
    reports = {}
    for label, payload in payloads:
        outputs = audit_members(payload, claims)
        complete = all(v['proven_count'] == v['candidate_count'] for v in outputs)
        reports[label] = complete
        report = dict(kind='libc.a archive-member audit (' + label + ')', complete=complete,
                      archive_sha256=sha(payload), musl=info, outputs=strip(outputs),
                      recipe_sha256=sha(read_file(__file__)),
                      engine_sha256=sha(read_file(proof.__file__)))
        stream = open(args.output + '/' + label + '-audit.json', 'w')
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        stream.close()
        for v in outputs:
            print(label, v['name'], 'CANDIDATES', v['candidate_count'], 'PROVEN', v['proven_count'], flush=True)
    if args.shipped_only:
        print('LIBC_AUDIT_SHIPPED_COMPLETE=' + str(reports['shipped']), flush=True)
        return 0 if reports['shipped'] else 2
    stream = open(args.output + '/derivation.json', 'w')
    stream.write(json.dumps(derivation, ensure_ascii=False, indent=2) + '\n')
    stream.close()
    print('DERIVED', derivation['original_sha256'], '->', derivation['derived_sha256'],
          'CHANGED', [(v['member'], v['changed_bytes']) for v in derivation['changed_members']],
          'UNSUPPORTED', len(derivation['unsupported']), flush=True)
    status = 0 if reports['derived'] and not derivation['unsupported'] else 2
    print('LIBC_AUDIT_SHIPPED_COMPLETE=' + str(reports['shipped']) + ' DERIVED_COMPLETE=' + str(reports['derived'])
          + ' STATUS=' + str(status), flush=True)
    return status


if __name__ == '__main__':
    raise SystemExit(main())
