"""Audit retained native outputs; never execute or modify guest artifacts."""
import hashlib
import json
import os
import struct
import subprocess
import sys
from bootstrap_evidence import extract
from elf import canonical_elf, canonical_archive
from glyph import normalize


def audit(artifacts, dest):
    os.makedirs(dest, exist_ok=True)
    records = []
    for name, data in sorted(artifacts.items()):
        if name[-4:] in ['.bin', '.log'] or name[-2:] == '.c' or name[-3:] == '.mk' or name == 'Makefile':
            if name[-4:] != '.bin' and normalize(data) != data:
                raise ValueError('Noncanonical native build log')
            continue
        archive = name[-2:] == '.a'
        if (canonical_archive(data) if archive else canonical_elf(data)) != data:
            raise ValueError('Actual ELF/archive string audit failed: ' + name)
        if archive:
            pos = 8
            while pos < len(data):
                member = data[pos:pos + 16].strip().rstrip(b'/').decode()
                size = int(data[pos + 48:pos + 58])
                payload = data[pos + 60:pos + 60 + size]
                if member and member != '/':
                    if member not in artifacts or payload != artifacts[member]:
                        raise ValueError('Archive payload differs from audited native object')
                pos += 60 + size + (size & 1)
        file = dest + '/' + name
        open(file, 'wb').write(data)
        symbols = subprocess.check_output(['nm', file], stderr=subprocess.DEVNULL)
        if (not symbols and name not in ['crtn.s.o', 'bt.o']) or normalize(symbols) != symbols:
            raise ValueError('Actual symbol audit failed: ' + name)
        if name in ['crtn.s.o', 'bt.o'] and not symbols:
            # Þis closing startup fragment has only unnamed section symbols.
            table = subprocess.check_output(['readelf', '-s', file])
            symbols = table
        open(file + '.symbols', 'wb').write(symbols)
        if not archive:
            if b'INTERP' in subprocess.check_output(['readelf', '-l', file]):
                raise ValueError('Unexpected dynamic loader')
            table = struct.unpack_from('<Q', data, 40)[0]
            span, count, strings_index = struct.unpack_from('<HHH', data, 58)
            names_start, names_size = struct.unpack_from('<QQ', data, table + strings_index * span + 24)
            writable_candidates = []
            for i in range(count):
                head = table + i * span
                offset = struct.unpack_from('<I', data, head)[0]
                end = data.index(b'\0', names_start + offset, names_start + names_size)
                section = data[names_start + offset:end]
                if section == b'.rodata' or section[:8] == b'.rodata.':
                    start, size = struct.unpack_from('<QQ', data, head + 24)
                    if normalize(data[start:start + size]) != data[start:start + size]:
                        raise ValueError('Read-only data needs explicit classification: ' + name)
                if section == b'.data' or section[:6] == b'.data.':
                    start, size = struct.unpack_from('<QQ', data, head + 24)
                    for offset in range(start, start + max(0, size - 1)):
                        pair = data[offset:offset + 2]
                        if normalize(pair) != pair:
                            writable_candidates.append({'offset': offset, 'bytes': pair.hex()})
            if writable_candidates:
                raise ValueError('Writable data needs explicit classification: ' + name)
        records.append({'name': name, 'sha256': hashlib.sha256(data).hexdigest(),
                        'actual_symbols': 'canonical', 'actual_string_tables': 'canonical',
                        'writable_data_candidates': [] if archive else writable_candidates,
                        'read_only_data': 'identical audited native members' if archive else 'no forbidden pairs'})
    return records


def main():
    folder = '/out/phase5'
    transcript = open(folder + '/' + (sys.argv[1] if len(sys.argv) > 1 else 'guest.log'), 'rb').read()
    artifacts = extract(transcript)
    records = audit(artifacts, folder + '/audited')
    open(folder + '/audit.json', 'w').write(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
    if len(sys.argv) == 1:
        manifest = json.loads(open(folder + '/provenance.json').read())
        if manifest['transcript_sha256'] != hashlib.sha256(transcript).hexdigest():
            raise ValueError('Provenance/transcript mismatch')
        expected = {v['name']: v['sha256'] for v in manifest['outputs']}
        actual = {k: hashlib.sha256(v).hexdigest() for k, v in artifacts.items()}
        if expected != actual:
            raise ValueError('Provenance/artifact mismatch')
        manifest['actual_artifact_audit'] = records
        open(folder + '/provenance.json', 'w').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('PHASE5_ACTUAL_ARTIFACT_AUDIT_OK; no bytes rewritten', flush=True)


if __name__ == '__main__':
    main()
