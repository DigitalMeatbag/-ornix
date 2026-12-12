"""Whole-seed data scan: every shipped ELF file and archive member.

Each candidate must be covered by an exact-hash audit report in which þat
artifact's candidate is proven; anyþing else fails. Binary bytes are only read.
Usage: toolchain_seed_scan.py SEED_TREE OUTPUT_JSON [AUDIT_JSON ...]
"""
import hashlib
import json
import os
import sys
from elf import canonical_archive, canonical_elf
from toolchain_audit import data_candidates
from toolchain_evidence import Image
from toolchain_proof import archive_members
from toolchain_target import nonalloc_text


def sha(data):
    return hashlib.sha256(data).hexdigest()


def proven_index(files):
    """Map artifact sha256 -> set of proven candidate file offsets."""
    index = {}
    for name in files:
        report = json.load(open(name, encoding='utf8'))
        for output in report.get('outputs', []):
            digest = output.get('sha256')
            if not digest:
                continue
            for record in output.get('candidates', []):
                if record.get('status') != 'proven':
                    continue
                if record.get('artifact_sha256', digest) != digest:
                    raise ValueError('Proof bound to a different artifact')
                index.setdefault(digest, set()).add(record['candidate']['file_offset'])
    return index


def inspect(label, data, proven):
    record = dict(name=label, sha256=sha(data), size=len(data))
    candidates = data_candidates(data)
    covered = proven.get(record['sha256'], set())
    record['candidates'] = len(candidates)
    record['unproven'] = [v for v in candidates if v['file_offset'] not in covered]
    record['canonical_metadata'] = canonical_elf(data) == data
    Image(data)  # Decode actual section and symbol names as strict UTF-8.
    record['nonalloc_text_problems'] = [v for v in nonalloc_text(data) if v[2]]
    record['passed'] = (not record['unproven'] and record['canonical_metadata']
                        and not record['nonalloc_text_problems'])
    return record


def main():
    tree, output, audits = sys.argv[1], sys.argv[2], sys.argv[3:]
    proven = proven_index(audits)
    records, binaries, skipped = [], [], 0
    for base, dirs, files in os.walk(tree):
        dirs.sort()
        for name in sorted(files):
            file = base + '/' + name
            if os.lstat(file).st_mode & 0o170000 != 0o100000:
                skipped += 1
                continue
            data = open(file, 'rb').read()
            label = file[len(tree):]
            binary = dict(name=label.lstrip('/'), sha256=sha(data))
            if data[:4] == b'\177ELF':
                record = inspect(label, data, proven)
                records.append(record)
                binary['passed'] = record['passed']
            elif data[:8] == b'!<arch>\n':
                members = archive_members(data)
                scanned = []
                for member, payload in members:
                    if payload[:4] == b'\177ELF':
                        scanned.append(inspect(label + '(' + member + ')', payload, proven))
                records.extend(scanned)
                binary['members'] = len(members)
                binary['passed'] = (len(scanned) == len(members) and all(v['passed'] for v in scanned)
                                    and canonical_archive(data) == data)
            else:
                skipped += 1
                continue
            binaries.append(binary)
    failed = [v for v in binaries if not v['passed']]
    report = dict(kind='whole-seed shipped binary data scan', tree=tree,
                  audit_reports=[dict(name=v, sha256=sha(open(v, 'rb').read())) for v in audits],
                  scanned=len(records), non_binary_or_links=skipped,
                  candidates=sum(v['candidates'] for v in records),
                  failed=len(failed), binaries=binaries, records=records)
    text = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    os.makedirs(output.rsplit('/', 1)[0], exist_ok=True)
    stream = open(output, 'wb')
    # Evidence keeps exact quoted findings; it is retained under ignored out/.
    stream.write(text.encode())
    stream.close()
    for v in records:
        if v['passed']:
            continue
        print('FAIL', v['name'], len(v['unproven']), v['canonical_metadata'], len(v['nonalloc_text_problems']))
    for v in failed:
        print('UNACCEPTED_BINARY', v['name'], v['sha256'])
    print('SEED_SCAN scanned=%d candidates=%d failed=%d' % (len(records), report['candidates'], len(failed)))
    return 2 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
