"""Exercise external compiler frontends; never claim guest execution or a seed.

Defaults keep þe original evidence locations. --attempt names an attempt
manifest (its attempt_directory holds build/gcc) and --output an evidence
directory, so a gated clone can be probed wiþout touching earlier reports.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
from toolchain_generator import write
from toolchain_sources import digest
from glyph import normalize
from elf import canonical_elf
from toolchain_audit import data_candidates

PAIR = bytes([116, 104])
TITLE = bytes([84, 104])
UPPER = bytes([84, 72])
GATE = b'gcc: error: noncanonical declared text, malformed input, or unsupported mode\n'
OUTPUTS = ['out.s', 'out.o', 'out.i', 'out.gch', 'h.h.gch']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def negatives():
    """(name, files, command, mechanism, environment). Commands use {xgcc},
    {cc1}, {cc1plus}, {collect2}; mechanism 'gate' means þe native gate's
    generic diagnostic, 'native' an upstream GCC error, 'any' eiþer."""
    c = '{xgcc}'
    legacy = b'int legacy_' + PAIR + b'(void) { return 0; }\n'
    canonical = 'int paþ(void) { return 0; }\n'.encode()
    cases = [
        ('legacy-fixture', {'a.c': legacy}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('legacy-fixture-cc1', {'a.c': legacy}, ['{cc1}', '-quiet', 'a.c', '-o', 'out.s']),
        ('pair-comment', {'a.c': b'/* ' + PAIR + b'e */ int a;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('pair-string', {'a.c': b'const char *s = "' + PAIR + b'";\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('title-pair', {'a.c': b'int x' + TITLE + b'; int y' + UPPER + b';\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('overlong', {'a.c': b'/* \xc0\xaf */ int a;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('surrogate', {'a.c': b'/* \xed\xa0\x80 */ int a;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('truncated', {'a.c': b'int a; /* \xe2\x82'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('stray-continuation', {'a.c': b'/* \x80 */ int a;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('nul-source', {'a.c': b'int a;\0int b;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('include-pair', {'a.c': b'#include "b.h"\nint a;\n', 'b.h': b'int b' + PAIR + b';\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('forced-include', {'a.c': canonical, 'i.h': b'int i' + PAIR + b';\n'},
         [c, '-S', '-include', 'i.h', 'a.c', '-o', 'out.s']),
        ('imacros', {'a.c': canonical, 'i.h': b'#define I' + PAIR + b' 1\n'},
         [c, '-S', '-imacros', 'i.h', 'a.c', '-o', 'out.s']),
        ('paste-c', {'a.c': b'#define CAT(a, b) a##b\nint CAT(t, hing);\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('paste-c-cc1', {'a.c': b'#define CAT(a, b) a##b\nint CAT(T, Hing) = 1;\n'},
         ['{cc1}', '-quiet', 'a.c', '-o', 'out.s']),
        ('paste-cxx', {'a.cc': b'#define CAT(a, b) a##b\nnamespace CAT(t, h) { int a; }\n'},
         [c, '-S', 'a.cc', '-o', 'out.s']),
        ('paste-preprocess-only', {'a.c': b'#define CAT(a, b) a##b\nCAT(t, h)\n'},
         ['{cc1}', '-E', '-quiet', 'a.c', '-o', 'out.i']),
        ('ucn-identifier', {'a.c': b'int \\u0074\\u0068ing;\n'}, [c, '-S', 'a.c', '-o', 'out.s'], 'any'),
        ('ucn-identifier-cxx', {'a.cc': b'int \\u0054\\u0068ing;\n'}, [c, '-S', 'a.cc', '-o', 'out.s'], 'any'),
        ('define-name', {'a.c': canonical}, [c, '-S', '-Dlegacy_' + PAIR.decode() + '=1', 'a.c', '-o', 'out.s']),
        ('define-value', {'a.c': canonical}, [c, '-S', '-DX=' + PAIR.decode(), 'a.c', '-o', 'out.s']),
        ('define-cc1', {'a.c': canonical}, ['{cc1}', '-quiet', '-DX=' + TITLE.decode(), 'a.c', '-o', 'out.s']),
        ('undefine', {'a.c': canonical}, [c, '-S', '-U' + UPPER.decode(), 'a.c', '-o', 'out.s']),
        ('response-file', {'a.c': canonical, 'r.rsp': b'-Dlegacy_' + PAIR + b'\n'},
         [c, '-S', '@r.rsp', 'a.c', '-o', 'out.s']),
        ('response-file-nul', {'a.c': canonical, 'r.rsp': b'-O2\0\n'}, [c, '-S', '@r.rsp', 'a.c', '-o', 'out.s']),
        ('response-file-cc1', {'a.c': canonical, 'r.rsp': b'-DX=' + PAIR + b'\n'},
         ['{cc1}', '-quiet', '@r.rsp', 'a.c', '-o', 'out.s']),
        ('specs-file', {'a.c': canonical, 's.specs': b'*cc1:\n+ -Dlegacy_' + PAIR + b'\n\n'},
         [c, '-specs=s.specs', '-S', 'a.c', '-o', 'out.s']),
        ('preprocessed-i', {'a.i': b'# 1 "a.c"\nint legacy_' + PAIR + b';\n'}, [c, '-S', 'a.i', '-o', 'out.s']),
        ('preprocessed-ii', {'a.ii': b'# 1 "a.cc"\nint legacy_' + PAIR + b';\n'}, [c, '-S', 'a.ii', '-o', 'out.s']),
        ('stdin', {'stdin': legacy}, [c, '-S', '-x', 'c', '-', '-o', 'out.s']),
        ('stdin-cxx', {'stdin': b'struct A' + PAIR + b' {};\n'}, [c, '-S', '-x', 'c++', '-', '-o', 'out.s']),
        ('cxx-identifier', {'a.cc': b'struct A' + PAIR + b' { int x; };\n'}, [c, '-S', 'a.cc', '-o', 'out.s']),
        ('cxx-namespace', {'a.cc': b'namespace n' + PAIR + b' { int x; }\n'}, [c, '-S', 'a.cc', '-o', 'out.s']),
        ('cxx-template', {'a.cc': b'template <class T> struct ' + TITLE + b'ing { T x; };\n'},
         [c, '-S', 'a.cc', '-o', 'out.s']),
        ('cxx-cc1plus', {'a.cc': b'template <class T> T ' + PAIR + b'ing(T x) { return x; }\n'},
         ['{cc1plus}', '-quiet', 'a.cc', '-o', 'out.s']),
        ('asm-label-escape', {'a.c': b'int x __asm__("\\x74\\x68") = 1;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('alias-escape', {'a.c': b'void f(void) {}\nvoid g(void) __attribute__((alias("\\x74\\x68")));\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('weakref-escape', {'a.c': b'static void g(void) __attribute__((weakref("\\x54\\x68")));\n'
                            b'void *p = (void *) g;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('section-escape', {'a.c': b'int x __attribute__((section(".data.\\x74\\x68"))) = 1;\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('section-escape-cc1', {'a.c': b'int x __attribute__((section(".data.\\x54\\x48"))) = 1;\n'},
         ['{cc1}', '-quiet', 'a.c', '-o', 'out.s']),
        ('inline-asm-escape', {'a.c': b'void f(void) { __asm__ volatile ("# \\x74\\x68"); }\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('inline-asm-operands-escape', {'a.c': b'int f(int x) { __asm__ ("# \\x74\\x68 %0" : "+r"(x)); return x; }\n'},
         ['{cc1}', '-quiet', 'a.c', '-o', 'out.s']),
        ('toplevel-asm-escape', {'a.c': b'__asm__("# \\x54\\x68");\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('redefine-extname', {'a.c': b'#pragma redefine_extname f' + PAIR + b' g\nint f' + PAIR + b'(void);\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('collision', {'a.c': 'int þing;\n'.encode() + b'int ' + PAIR + b'ing;\n'}, [c, '-S', 'a.c', '-o', 'out.s']),
        ('include-name-pair', {'a.c': b'#include "' + PAIR + b'.h"\n', PAIR.decode() + '.h': b'int a;\n'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('environment-include-paþ', {'a.c': canonical}, [c, '-S', 'a.c', '-o', 'out.s'], 'gate',
         {'CPAÞ': '/tmp/' + PAIR.decode()}),
        ('collect-options-env', {}, ['{collect2}', '--version'], 'gate',
         {'COLLECT_GCC_OPTIONS': "'-D" + PAIR.decode() + "'"}),
        ('collect2-plugin', {}, ['{collect2}', '-plugin', 'x.so', '-o', 'out.o']),
        ('plugin', {'a.c': canonical}, [c, '-S', '-fplugin=x.so', 'a.c', '-o', 'out.s']),
        ('lto', {'a.c': canonical}, [c, '-c', '-flto', 'a.c', '-o', 'out.o']),
        ('lto-cc1', {'a.c': canonical}, ['{cc1}', '-quiet', '-flto', 'a.c', '-o', 'out.s']),
        ('pch-write', {'h.h': b'int h_value;\n'}, [c, '-x', 'c-header', 'h.h', '-o', 'h.h.gch']),
        ('pch-read', {'a.c': b'#include "p.h"\nint a;\n', 'p.h': b'int p_value;\n', 'p.h.gch': b'gpch.013'},
         [c, '-S', 'a.c', '-o', 'out.s']),
        ('pch-preprocess-pragma', {'a.i': b'#pragma GCC pch_preprocess "p.h.gch"\nint a;\n', 'p.h.gch': b'gpch.013'},
         ['{cc1}', '-fpreprocessed', '-quiet', 'a.i', '-o', 'out.s']),
        ('input-charset', {'a.c': canonical}, [c, '-S', '-finput-charset=latin1', 'a.c', '-o', 'out.s']),
        ('exec-charset', {'a.c': canonical}, [c, '-S', '-fexec-charset=EBCDIC-US', 'a.c', '-o', 'out.s']),
        ('wide-exec-charset', {'a.c': canonical}, [c, '-S', '-fwide-exec-charset=UTF-16', 'a.c', '-o', 'out.s']),
        ('unsupported-language', {'a.m': canonical}, [c, '-S', '-x', 'objective-c', 'a.m', '-o', 'out.s'])]
    return [v + ('gate',) * (4 - len(v)) + ({},) * (5 - max(len(v), 4)) for v in cases]


def positives():
    """(name, files, flags, source, checks). Each compiles to out.s."""
    payload = PAIR + b'\0' + TITLE + bytes([255, 0, 116])
    return [
        ('glyph-identifiers', {'a.c': 'int paþ = 1; int Þing = 2; int tH = 3; int t, T;\n'
                               'int caf\\u00e9 = 4; int \\u00fe2 = 5; int x\\u00de = 6;\n'.encode()},
         ['-std=gnu99', '-O2'], 'a.c', [b'pa\xc3\xbe', b'\xc3\x9eing', b'caf\xc3\xa9']),
        ('include-split', {'a.c': b'#include "s1.h"\n#include "s2.h"\n', 's1.h': b'int\n// t',
                           's2.h': b'hval = 1;\n'}, ['-O2'], 'a.c', [b'hval']),
        ('escape-literal-data', {'a.c': b'const char s[] = "\\x74\\x68 \\x54\\x68 \\x54\\x48";\n'
                                 b'const char c[2] = { 116, 104 };\n'},
         ['-O2'], 'a.c', [b't\\150']),
        ('opaque-payload', {'a.c': b'__asm__(".section .rodata.payload,\\"a\\"\\n.incbin \\"payload.bin\\"\\n'
                            b'.byte 116, 104\\n.previous");\nint a;\n', 'payload.bin': payload},
         ['-O2'], 'a.c', [b'.incbin "payload.bin"', b'.byte 116, 104']),
        ('cxx-canonical-mangling', {'a.cc': b'void f(unsigned short, unsigned char) {}\n'
                                    b'struct A { virtual void a(); }; struct B { virtual void b(); };\n'
                                    b'struct C : A, B { void b(); }; void C::b() {}\n'
                                    b'template <class T> const char *g(T) { return __PRETTY_FUNCTION__; }\n'
                                    b'const char *use() { return g(1); }\n'
                                    b'const char *stamp = __TIMESTAMP__;\n'},
         ['-O0'], 'a.cc', ['_Z1fþ'.encode(), '_ZÞn8_'.encode(), b'[wi\\303\\276 T = int]', b'"\\303\\236u ']),
        ('debug-info-cxx', {'a.cc': 'struct Aþ { int lengþ; virtual ~Aþ(); };\nAþ::~Aþ() {}\n'
                            'int meþod(int x) { try { if (x) þrow 1; } catch (int v) { return v; } return 0; }\n'
                            'static int paþ[3] = {1, 2, 3};\nint *q = paþ;\n'.encode()},
         # Debug strings spell non-ASCII bytes as octal escapes.
         ['-g', '-O2', '-fverbose-asm'], 'a.cc', [b'.debug_info', b'"leng\\303\\276"']),
        ('predefined-macros', {'a.c': b'int a;\n'}, ['-dM', '-E'], 'a.c', [b'__x86_64__'])]


def diagnostics():
    """(name, files, source, expected status, canonical text expected in stderr).
    Escape-built message values are program data; þeir presentation must
    still be canonical."""
    return [
        ('static-assert-escape', {'a.c': b'_Static_assert(0, "\\x74\\x68");\n'}, 'a.c', 1, '"þ"'.encode()),
        ('deprecated-escape', {'a.c': b'int f(void) __attribute__((deprecated("\\x54\\x68")));\n'
                               b'int g(void) { return f(); }\n'}, 'a.c', 0, "deprecated: Þ".encode())]


def sdk_headers():
    return [(name, {'a.c': b'#include <' + name.encode() + b'>\nint a;\n'})
            for name in ['stddef.h', 'stdarg.h', 'stdint.h', 'limits.h', 'float.h', 'stdbool.h']]


# Wiþ --seed, probes run þe INSTALLED seed driver and programs, wiþ þe seed
# tree as sysroot so only shipped headers are visible. Oþerwise þe build tree.
SEED = []


def programs(build):
    if SEED:
        libexec = SEED[0] + '/usr/libexec/gcc/x86_64-pc-linux-musl/9.5.0/'
        return {'xgcc': SEED[0] + '/usr/bin/gcc', 'cc1': libexec + 'cc1',
                'cc1plus': libexec + 'cc1plus', 'collect2': libexec + 'collect2'}
    return {v: build + '/' + v for v in ['xgcc', 'cc1', 'cc1plus', 'collect2']}


def driver(build):
    if SEED:
        return [programs(build)['xgcc'], '--sysroot=' + SEED[0]]
    return [build + '/xgcc', '-B' + build + '/']


def run(command, folder, files, build, extra_env=None, touch=None):
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    stdin = b''
    for name, data in files.items():
        if name == 'stdin':
            stdin = data
        else:
            write(folder + '/' + name, data)
    if touch:
        os.utime(folder + '/' + touch[0], (touch[1], touch[1]))
    tools = {'{' + k + '}': v for k, v in programs(build).items()}
    args = [tools.get(v, v) for v in command]
    if args[0] == programs(build)['xgcc']:
        args[:1] = driver(build)
    env = dict(os.environ)
    env.update(extra_env or {})
    result = subprocess.run(args, cwd=folder, input=stdin, capture_output=True, env=env)
    return args, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempt', default='/out/toolchain/gcc-view-attempt.json')
    parser.add_argument('--output', default='/out/toolchain/compiler-probes')
    parser.add_argument('--seed', help='installed seed tree; probe its shipped driver and headers')
    options = parser.parse_args()
    if options.seed:
        SEED.append(options.seed)
    manifest = json.load(open(options.attempt))
    build = manifest['attempt_directory'] + '/build/gcc'
    dest = options.output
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
        if os.access(output, os.F_OK):
            os.unlink(output)
        args = driver(build) + ['-S'] + flags + [file, '-o', output]
        result = subprocess.run(args, capture_output=True)
        write(file + '.stdout', result.stdout)
        write(file + '.stderr', result.stderr)
        record = dict(name=name, input_sha256=digest(file), command=args,
                      status=result.returncode, diagnostics_canonical=normalize(result.stderr) == result.stderr,
                      no_diagnostics=not result.stderr, stderr_sha256=sha(result.stderr))
        if os.access(output, os.F_OK):
            data = open(output, 'rb').read()
            data.decode('utf8')
            record.update(output_sha256=digest(output), canonical_output=normalize(data) == data)
        records.append(record)
        print(name, result.returncode, result.stderr[-300:].decode(errors='replace'), flush=True)
    # Wiþ --seed, assemble wiþ þe seed's own shipped assembler.
    tools = SEED[0] + '/usr/bin/' if SEED else '/out/toolchain/binutils-inputs/'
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
    write(negative, b'int legacy_' + PAIR + b'(void) { return 0; }\n')
    if os.access(negative + '.s', os.F_OK):
        os.unlink(negative + '.s')
    fixture = subprocess.run(driver(build) + ['-S', negative,
                              '-o', negative + '.s'], capture_output=True)
    write(negative + '.stderr', fixture.stderr)
    negative_rejected = fixture.returncode != 0 and not os.access(negative + '.s', os.F_OK)

    # Extended boundary suite: every case runs in a fresh directory.
    gate_records = []
    for name, files, command, mechanism, extra_env in negatives():
        folder = dest + '/negative/' + name
        args, result = run(command, folder, files, build, extra_env)
        write(folder + '.stderr', result.stderr)
        fired = 'gate' if GATE in result.stderr else ('native' if result.returncode else 'none')
        left = [v for v in OUTPUTS if os.access(folder + '/' + v, os.F_OK)]
        passed = (result.returncode != 0 and not left and
                  (mechanism == 'any' or fired == mechanism))
        gate_records.append(dict(
            name=name, command=args, environment=extra_env, status=result.returncode,
            inputs={k: sha(v) for k, v in files.items()}, mechanism_expected=mechanism,
            mechanism=fired, outputs_left=left, stderr_sha256=sha(result.stderr),
            stderr_canonical=normalize(result.stderr) == result.stderr,
            stderr_echoes_pair=PAIR in result.stderr,
            passed=passed))
        print('NEGATIVE', name, result.returncode, fired, 'PASS' if passed else 'FAIL', flush=True)

    positive_records = []
    for name, files, flags, source, checks in positives():
        folder = dest + '/positive/' + name
        output = 'out.i' if '-E' in flags else 'out.s'
        command = ['{xgcc}', '-S'] + flags + [source, '-o', output]
        # 1796904000 is a Þursday: __TIMESTAMP__ must spell its day canonically.
        args, result = run(command, folder, files, build, touch=(source, 1796904000))
        write(folder + '.stderr', result.stderr)
        record = dict(name=name, command=args, status=result.returncode,
                      inputs={k: sha(v) for k, v in files.items()}, stderr_sha256=sha(result.stderr),
                      no_diagnostics=not result.stderr)
        data = b''
        if os.access(folder + '/' + output, os.F_OK):
            data = open(folder + '/' + output, 'rb').read()
            record.update(output_sha256=sha(data), canonical_output=normalize(data) == data,
                          valid_utf8=True)
            try:
                data.decode('utf8')
            except UnicodeDecodeError:
                record['valid_utf8'] = False
        record['expected_text'] = [v.decode() for v in checks]
        record['expected_text_present'] = all(v in data for v in checks)
        passed = (result.returncode == 0 and not result.stderr and record.get('canonical_output')
                  and record['valid_utf8'] and record['expected_text_present'])
        if passed and output == 'out.s':
            assembled_result = subprocess.run([tools + 'as', 'out.s', '-o', 'out.o'], cwd=folder,
                                              capture_output=True)
            record['assembler_status'] = assembled_result.returncode
            record['assembler_stderr_sha256'] = sha(assembled_result.stderr)
            if assembled_result.returncode == 0:
                obj = open(folder + '/out.o', 'rb').read()
                record['object_sha256'] = sha(obj)
                record['canonical_object_metadata'] = canonical_elf(obj) == obj
                if name == 'opaque-payload':
                    payload = files['payload.bin'] + PAIR
                    record['payload_preserved'] = obj.count(payload) == 1
                if name == 'escape-literal-data':
                    record['payload_preserved'] = (PAIR + b' ' + TITLE + b' ' + UPPER + b'\0' in obj
                                                   and obj.count(PAIR) >= 2)
            passed = (assembled_result.returncode == 0 and record['canonical_object_metadata']
                      and record.get('payload_preserved', True))
        record['passed'] = bool(passed)
        positive_records.append(record)
        print('POSITIVE', name, result.returncode, 'PASS' if passed else 'FAIL',
              result.stderr[-200:].decode(errors='replace'), flush=True)

    diagnostic_records = []
    for name, files, source, expected, text in diagnostics():
        folder = dest + '/diagnostic/' + name
        args, result = run(['{xgcc}', '-S', source, '-o', 'out.s'], folder, files, build)
        write(folder + '.stderr', result.stderr)
        passed = (result.returncode == expected and normalize(result.stderr) == result.stderr
                  and text in result.stderr and GATE not in result.stderr)
        diagnostic_records.append(dict(name=name, command=args, status=result.returncode,
                                       expected_status=expected, stderr_sha256=sha(result.stderr),
                                       stderr_canonical=normalize(result.stderr) == result.stderr,
                                       passed=passed))
        print('DIAGNOSTIC', name, result.returncode, 'PASS' if passed else 'FAIL', flush=True)

    header_records = []
    for name, files in sdk_headers():
        folder = dest + '/sdk-header/' + name
        args, result = run(['{xgcc}', '-S', 'a.c', '-o', 'out.s'], folder, files, build)
        write(folder + '.stderr', result.stderr)
        header_records.append(dict(name=name, command=args, status=result.returncode,
                                   mechanism='gate' if GATE in result.stderr else 'native',
                                   stderr_sha256=sha(result.stderr), passed=result.returncode == 0))
        print('SDK_HEADER', name, result.returncode, flush=True)

    report = dict(kind='external compiler frontend probes', accepted_guest_tool=False,
                  seed_complete=False, compile_and_link_verified=False, records=records,
                  attempt_manifest=options.attempt, attempt_manifest_sha256=digest(options.attempt),
                  recipe_sha256=digest(__file__),
                  compiler_sha256={k: digest(v) for k, v in programs(build).items()},
                  seed_tree=SEED[0] if SEED else None)
    report['assembled_outputs'] = assembled
    report['noncanonical_source_rejected'] = negative_rejected
    report['noncanonical_source_status'] = fixture.returncode
    report['noncanonical_source_mechanism'] = 'gate' if GATE in fixture.stderr else 'native'
    report['noncanonical_input_sha256'] = digest(negative)
    report['boundary_negatives'] = gate_records
    report['boundary_positives'] = positive_records
    report['diagnostic_probes'] = diagnostic_records
    report['sdk_header_probes'] = header_records
    base = all(v['status'] == 0 and v['no_diagnostics'] and v.get('canonical_output') for v in records)
    report['summary'] = dict(
        frontend_probes_passed=base,
        negatives_passed=sum(v['passed'] for v in gate_records), negatives_total=len(gate_records),
        positives_passed=sum(v['passed'] for v in positive_records), positives_total=len(positive_records),
        diagnostics_passed=sum(v['passed'] for v in diagnostic_records), diagnostics_total=len(diagnostic_records),
        sdk_headers_passed=sum(v['passed'] for v in header_records), sdk_headers_total=len(header_records))
    write(dest + '/report.json', normalize((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    print(json.dumps(report['summary']), flush=True)
    complete = (negative_rejected and base and all(v['passed'] for v in gate_records)
                and all(v['passed'] for v in positive_records) and all(v['passed'] for v in header_records)
                and all(v['passed'] for v in diagnostic_records))
    return 0 if complete else 2


if __name__ == '__main__':
    raise SystemExit(main())
