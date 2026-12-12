"""Inventory inherited compiler archives and retain unclassified data evidence."""
import json
import os
from elf import canonical_archive, canonical_elf
from toolchain_audit import data_candidates
from toolchain_evidence import sha


def main():
    attempt = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    folder = attempt['attempt_directory'] + '/libs'
    records = []
    for name in ['libstdc++.a', 'libgcc.a', 'libgcc_eh.a']:
        data = open(folder + '/' + name, 'rb').read()
        if canonical_archive(data) != data:
            raise ValueError('Archive metadata changed: ' + name)
        members = []
        pos, long_names = 8, b''
        while pos < len(data):
            member = data[pos:pos + 16].strip()
            size = int(data[pos + 48:pos + 58])
            payload = data[pos + 60:pos + 60 + size]
            if member == b'//':
                long_names = payload
            elif member != b'/':
                if member[:1] == b'/':
                    at = int(member[1:])
                    member = long_names[at:long_names.index(b'/\n', at)]
                else:
                    member = member.rstrip(b'/')
                candidates = data_candidates(payload)
                if canonical_elf(payload) != payload:
                    raise ValueError('Member metadata changed')
                members.append(dict(name=member.decode(), sha256=sha(payload), candidates=candidates))
            pos += 60 + size + (size & 1)
        records.append(dict(name=name, sha256=sha(data), members=members,
                            unclassified_count=sum(len(v['candidates']) for v in members)))
    report = dict(kind='inherited static compiler-library audit', complete=False,
                  accepted_guest_tool=False, outputs=records)
    stream = open('/out/toolchain/inherited-library-audit.json', 'w')
    stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    stream.close()
    for record in records:
        print(record['name'], len(record['members']), record['unclassified_count'])
    return 2 if any(v['unclassified_count'] for v in records) else 0


if __name__ == '__main__':
    raise SystemExit(main())
