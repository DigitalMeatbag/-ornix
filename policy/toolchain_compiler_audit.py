"""Read-only diagnostics for compiler outputs; no accepted seed is produced."""
import json
import os
import subprocess
from elf import canonical_elf
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_sources import digest
from toolchain_evidence import Image


def main():
    retained = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    root = retained['attempt_directory']
    build = root + '/build/gcc'
    dest = '/out/toolchain/gcc-diagnostic'
    os.makedirs(dest, exist_ok=True)
    records = []
    for name in ['xgcc', 'cc1', 'cc1plus', 'collect2']:
        file = build + '/' + name
        if not os.access(file, os.F_OK):
            records.append(dict(name=name, present=False))
            continue
        data = open(file, 'rb').read()
        stream = open(dest + '/' + name, 'wb')
        stream.write(data)
        stream.close()
        os.chmod(dest + '/' + name, 0o755)
        symbols = subprocess.check_output(['nm', file])
        program = subprocess.check_output(['readelf', '-l', file])
        dynamic = subprocess.check_output(['readelf', '-d', file])
        candidates = data_candidates(data)
        image = Image(data)
        noncanonical = []
        for i, section in enumerate(image.sections):
            if section[1] != 3 and not (section[2] & 32 and section[9] == 1):
                continue
            offset, amount = section[4:6]
            cursor = offset
            for value in data[offset:offset + amount].split(b'\0'):
                if normalize(value) != value:
                    noncanonical.append(dict(section=image.names[i], file_offset=cursor,
                                             payload_hex=value.hex()))
                cursor += len(value) + 1
        records.append(dict(name=name, present=True, sha256=digest(file),
                            canonical_metadata=canonical_elf(data) == data,
                            canonical_symbols=normalize(symbols) == symbols,
                            no_interpreter=b'INTERP' not in program,
                            no_needed_libraries=b'NEEDED' not in dynamic,
                            noncanonical_declared_tables=noncanonical,
                            candidates=candidates, accepted_guest_tool=False))
        for suffix, value in [('symbols', symbols), ('program', program), ('dynamic', dynamic)]:
            stream = open(dest + '/' + name + '.' + suffix, 'wb')
            stream.write(value)
            stream.close()
        print(name, len(candidates), flush=True)
    report = dict(kind='external compiler output diagnostic', complete=False,
                  seed_complete=False, accepted_guest_tool=False, outputs=records)
    stream = open(dest + '/audit.json', 'w')
    stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    stream.close()
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
