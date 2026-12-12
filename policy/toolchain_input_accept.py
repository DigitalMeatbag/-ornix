"""Execute experimental static binutils against actual boundary fixtures."""
import hashlib
import json
import os
import subprocess
import tempfile
from elf import canonical_elf
from toolchain_evidence import Image


def main():
    tools = '/out/toolchain/binutils-inputs/'
    dest = '/out/toolchain/input-checks'
    os.makedirs(dest, exist_ok=True)
    records = []
    folder = tempfile.mkdtemp(prefix='binutils-input-checks-')

    def put(name, data):
        stream = open(folder + '/' + name, 'wb')
        stream.write(data)
        stream.close()

    def run(name, args, valid=True, input_data=None, argv0=None):
        result = subprocess.run([argv0 or tools + name] + args, executable=tools + name, cwd=folder,
                                input=input_data, capture_output=True)
        record = dict(tool=name, args=args, expected='accept' if valid else 'reject',
                      invocation_name=argv0 or tools + name, executable=tools + name,
                      status=result.returncode, stdout_hex=result.stdout.hex(),
                      stderr_hex=result.stderr.hex())
        records.append(record)
        if valid and result.returncode:
            raise ValueError('Canonical operation failed: ' + name + ': ' + result.stderr.decode(errors='replace'))
        if not valid and (not result.returncode or b'binutils:' not in result.stderr):
            raise ValueError('Missing input rejection: ' + name + ': ' + result.stderr.decode(errors='replace'))
        return result

    def inspect(name):
        data = open(folder + '/' + name, 'rb').read()
        if canonical_elf(data) != data:
            raise ValueError('Noncanonical actual output metadata: ' + name)
        image = Image(data)
        names = [v['name'] for v in image.symbols]
        if 'paþ' not in names:
            raise ValueError('Missing actual canonical symbol')
        return data

    success = False
    failure = None
    try:
        payload = bytes([116, 104, 84, 72, 255, 0, 195, 128])
        put('opaque.bin', payload)
        put('include.s', '.globl paþ\npaþ: ret\n'.encode())
        put('probe.s', b'.include "include.s"\n.text\n.globl start\nstart:\n'
                       b'mov $60, %rax\nxor %rdi, %rdi\nsyscall\n'
                       b'.section .opaque,"a"\n.incbin "opaque.bin"\n')
        run('as', ['probe.s', '-o', 'probe.o'])
        inspect('probe.o')
        run('ld', ['-static', '-e', 'start', 'probe.o', '-o', 'app'])
        inspect('app')
        result = subprocess.run([folder + '/app'], capture_output=True)
        if result.returncode:
            raise ValueError('Linked application failed')
        run('ar', ['rcs', 'probe.a', 'probe.o'])
        run('ranlib', ['probe.a'])
        run('nm', ['probe.a'])
        run('objdump', ['-t', 'probe.o'])
        run('readelf', ['-s', '-S', 'probe.o'])
        put('long-canonical-þ-member.o', open(folder + '/probe.o', 'rb').read())
        run('ar', ['rcs', 'long.a', 'long-canonical-þ-member.o'])
        run('ranlib', ['long.a'])
        run('readelf', ['-s', 'long.a'])
        run('objcopy', ['--dump-section', '.opaque=payload.bin', 'probe.o', 'copy.o'])
        inspect('copy.o')
        if open(folder + '/payload.bin', 'rb').read() != payload:
            raise ValueError('Opaque payload changed')
        put('good.rsp', '"probe.s" -o "response.o"\n'.encode())
        run('as', ['@good.rsp'])
        inspect('response.o')
        put('script.ld', b'SECTIONS { . = 0x400000; .text : { *(.text) } .opaque : { *(.opaque) } }\n')
        run('ld', ['-T', 'script.ld', 'probe.o', '-o', 'script-app'])
        inspect('script-app')
        for prefix in [0, 4095, 32767]:
            put('bad.s', b' ' * prefix + bytes([116, 104]) + b': ret\n')
            run('as', ['bad.s', '-o', 'bad.o'], False)
        for bad in [bytes([255]), b'a\0b', bytes([195]), bytes([237, 160, 128])]:
            put('bad.s', bad)
            run('as', ['bad.s', '-o', 'bad.o'], False)
        put('include.s', bytes([116, 104]) + b': ret\n')
        run('as', ['probe.s', '-o', 'bad.o'], False)
        put((bytes([116, 104]) + b'.s').decode(), b'nop\n')
        put('escaped-include.s', b'.include "\\164\\150.s"\n')
        run('as', ['escaped-include.s', '-o', 'bad.o'], False)
        put('macro.s', b'.macro probe a,b\n.globl \\a\\b\n\\a\\b:\n.byte 0\n.endm\nprobe t,h\n')
        run('as', ['macro.s', '-o', 'bad.o'], False)
        put('bad.rsp', b'"t""h"\n')
        run('as', ['@bad.rsp'], False)
        for raw in [b' ' * 4095 + bytes([116, 104]), bytes([255]), b'a\0b']:
            put('bad.rsp', raw)
            run('as', ['@bad.rsp'], False)
        put('bad.ld', b' ' * 4095 + bytes([84, 72]) + b' = 7;\n')
        run('ld', ['-T', 'bad.ld', 'probe.o', '-o', 'bad-app'], False)
        put('outer.ld', b'INCLUDE bad.ld\n')
        run('ld', ['-T', 'outer.ld', 'probe.o', '-o', 'bad-app'], False)
        data = open(folder + '/probe.o', 'rb').read()
        # Preserve size and offsets: mutate only a declared symbol string.
        bad = data.replace('paþ'.encode() + b'\0', bytes([116, 104, 120, 120, 0]))
        if bad == data:
            raise ValueError('Fixture symbol was not found')
        put('bad.o', bad)
        for name, args in [('ld', ['bad.o', '-o', 'bad-app']), ('ar', ['rcs', 'bad.a', 'bad.o']),
                           ('nm', ['bad.o']), ('objcopy', ['bad.o', 'bad-copy.o']),
                           ('objdump', ['-t', 'bad.o']), ('readelf', ['-s', 'bad.o'])]:
            run(name, args, False)
        archive = open(folder + '/probe.a', 'rb').read()
        put('bad.a', archive.replace(b'probe.o/', bytes([116, 104, 111, 98, 101, 46, 111, 47])))
        for name, args in [('ar', ['t', 'bad.a']), ('ranlib', ['bad.a']), ('nm', ['bad.a']),
                           ('ld', ['bad.a', '-o', 'bad-app']), ('objcopy', ['bad.a', 'bad-copy.a']),
                           ('objdump', ['-t', 'bad.a']), ('readelf', ['-s', 'bad.a'])]:
            run(name, args, False)
        put('index.a', archive.replace('paþ'.encode() + b'\0', bytes([116, 104, 120, 120, 0]), 1))
        run('ranlib', ['index.a'], False)
        run('ar', ['-M'], False, b'END\n')
        run('objcopy', ['-I', 'binary', 'opaque.bin', 'bad.o'], False)
        run('objcopy', ['--redefine-syms', 'bad.rsp', 'probe.o', 'bad.o'], False)
        run('objdump', ['--dwarf', 'probe.o'], False)
        run('readelf', ['--debug-dump', 'probe.o'], False)
        run('ar', ['rcs', 'opaque.a', 'opaque.bin'], False)
        run('objcopy', ['--redefine-syms', 'bad.rsp', 'probe.o', 'bad.o'], False, argv0='nm')
        run('objdump', ['-g', 'probe.o'], False, argv0='nm')
        run('ar', ['-D', 'rcs', 'opaque.a', 'opaque.bin'], False, argv0='ranlib')
        put('alternate.ld', b'OUTPUT_FORMAT(elf32-i386)\nSECTIONS { .text : { *(.text) } }\n')
        run('ld', ['-T', 'alternate.ld', 'probe.o', '-o', 'bad-app'], False)
        # Binary input enforcement does not normalize collision candidates.
        put('collision.s', '.globl paþ\npaþ: ret\n'.encode() + b'.globl pa' + bytes([116, 104]) + b'\n')
        run('as', ['collision.s', '-o', 'collision.o'], False)
        success = True
    except Exception as error:
        failure = str(error)
        raise
    finally:
        files = []
        for name in sorted(os.listdir(folder)):
            data = open(folder + '/' + name, 'rb').read()
            stream = open(dest + '/' + name, 'wb')
            stream.write(data)
            stream.close()
            files.append(dict(name=name, sha256=hashlib.sha256(data).hexdigest()))
        report = dict(kind='external static binutils input checks', success=success,
                      accepted_guest_tool=False, failure=failure, records=records, files=files)
        stream = open(dest + '/report.json', 'w')
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        stream.close()
    print('BINUTILS_INPUT_CHECKS_OK; EXTERNAL_EXPERIMENT_ONLY')


if __name__ == '__main__':
    main()
