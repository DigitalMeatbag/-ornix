"""Exercise external compiler frontends; never claim guest execution or a seed."""
import json
import os
import subprocess
from toolchain_generator import write
from toolchain_sources import digest
from glyph import normalize
from elf import canonical_elf
from toolchain_audit import data_candidates


def main():
    manifest = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    build = manifest['attempt_directory'] + '/build/gcc'
    dest = '/out/toolchain/compiler-probes'
    os.makedirs(dest, exist_ok=True)
    inputs = [
        ('c-probe.c', 'int paþ(int x) { return x + 7; }\n', ['-std=gnu99', '-O2']),
        ('cxx-probe.cc', 'struct Aþena { int lengþ; int meþod() { return þis->lengþ; } };\n'
         'int paþ() { Aþena a = {7}; try { if (a.meþod() != 7) þrow 3; } catch (int x) { return x; } return 0; }\n',
         ['-std=gnu++98', '-O2']),
        ('kernel-probe.c', 'int paþ(int x) { __asm__ goto ("jmp %l0" : : : : done); done: return x; }\n'
         'char paþ_state[8]; void *paþ_address(void) { return paþ_state; }\n'
         'int paþ_stack(int x) { volatile char local[32]; local[x & 31] = 1; return local[0]; }\n',
         ['-O2', '-ffreestanding', '-fno-pie', '-mno-red-zone', '-mcmodel=kernel',
          '-fno-stack-protector', '-fno-asynchronous-unwind-tables', '-Werror'])]
    records = []
    for name, source, flags in inputs:
        file = dest + '/' + name
        write(file, source.encode())
        output = file + '.s'
        args = [build + '/xgcc', '-B' + build + '/', '-S'] + flags + [file, '-o', output]
        result = subprocess.run(args, capture_output=True)
        write(file + '.stdout', result.stdout)
        write(file + '.stderr', result.stderr)
        record = dict(name=name, input_sha256=digest(file), command=args,
                      status=result.returncode, diagnostics_canonical=normalize(result.stderr) == result.stderr,
                      no_diagnostics=not result.stderr)
        if os.access(output, os.F_OK):
            data = open(output, 'rb').read()
            data.decode('utf8')
            record.update(output_sha256=digest(output), canonical_output=normalize(data) == data)
        records.append(record)
        print(name, result.returncode, result.stderr[-300:].decode(errors='replace'))
    tools = '/out/toolchain/binutils-inputs/'
    assembled = []
    for record in records:
        if record['status']:
            continue
        file = dest + '/' + record['name']
        obj = file + '.o'
        result = subprocess.run([tools + 'as', file + '.s', '-o', obj], capture_output=True)
        write(file + '.as-stderr', result.stderr)
        entry = dict(name=record['name'], status=result.returncode, diagnostics_hex=result.stderr.hex())
        if result.returncode == 0:
            data = open(obj, 'rb').read()
            entry.update(sha256=digest(obj), canonical_metadata=canonical_elf(data) == data,
                         candidates=data_candidates(data))
            if record['name'] == 'kernel-probe.c':
                relocs = subprocess.check_output(['readelf', '-r', obj])
                write(file + '.relocations', relocs)
                assembly = open(file + '.s', 'rb').read()
                entry['kernel_model_sign_extended_relocation'] = b'R_X86_64_32S' in relocs
                entry['stack_adjustment_present'] = b'subq' in assembly and b'%rsp' in assembly
        assembled.append(entry)
    negative = dest + '/noncanonical.c'
    write(negative, b'int legacy_' + bytes([116, 104]) + b'(void) { return 0; }\n')
    result = subprocess.run([build + '/xgcc', '-B' + build + '/', '-S', negative,
                             '-o', negative + '.s'], capture_output=True)
    write(negative + '.stderr', result.stderr)
    negative_rejected = result.returncode != 0
    report = dict(kind='external compiler frontend probes', accepted_guest_tool=False,
                  seed_complete=False, compile_and_link_verified=False, records=records)
    report['assembled_outputs'] = assembled
    report['noncanonical_source_rejected'] = negative_rejected
    report['noncanonical_source_status'] = result.returncode
    report['noncanonical_input_sha256'] = digest(negative)
    write(dest + '/report.json', normalize((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    return 0 if negative_rejected and all(v['status'] == 0 and v['no_diagnostics']
                                          and v.get('canonical_output') for v in records) else 2


if __name__ == '__main__':
    raise SystemExit(main())
