"""Exercise and audit native GCC C/C++ applications over þe guest serial port."""
import argparse
import asyncio
import json
import os
import site
import time
import uuid

site.addsitedir(os.sep.join(__file__.split(os.sep)[:-2]) + '/policy')
from bootstrap_evidence import extract_files
from elf import canonical_archive
from glyph import normalize
from toolchain_evidence import Image, sha
from toolchain_proof import archive_members
from toolchain_repro import REBUILD_SYMBOLS
from toolchain_seed_scan import inspect
from toolchain_target import elf_programs, write


SOURCES = {
    'maþ.c': 'int þrice(int x) { return x * 3; }\n',
    'main.c': '''#include <netdb.h>
#include <stdio.h>
#include <string.h>
extern int þrice(int);
int main(void)
{
    const char *msg = gai_strerror(EAI_FAMILY);
    if (strcmp(msg, "Unrecognized address family or invalid lengþ") || þrice(14) != 42)
        return 1;
    puts("NATIVE C 42");
    puts(msg);
    return 0;
}
''',
    'main.cc': '''#include <cstdio>
#include <string>
#include <typeinfo>
extern "C" int þrice(int);
struct Aþena { virtual ~Aþena() {} };
int main()
{
    const std::type_info *volatile saved = &typeid(Aþena);
    std::string name = saved->name();
    if (name.find("Aþena") == std::string::npos)
        return 1;
    try { þrow þrice(14); }
    catch (int value) {
        if (value != 42)
            return 2;
        std::printf("NATIVE CXX %d %s\\n", value, name.c_str());
        return 0;
    }
}
''',
}
NAMES = {'maþ.o', 'main.o', 'main-cxx.o', 'libprobe.a', 'probe-c', 'probe-cxx', 'gate.log'}
GATE = b'gcc: error: noncanonical declared text, malformed input, or unsupported mode\n'
REBUILD_UNITS = {
    'gas-driver.i': ('gcc', '-std=gnu99'),
    'gas-i386.i': ('gcc', '-std=gnu99'),
    'gcc-driver.ii': ('g++', '-std=gnu++98 -fno-exceptions -fno-rtti'),
    'gcc-ggc-none.ii': ('g++', '-std=gnu++98 -fno-exceptions -fno-rtti'),
}


async def rebuild_units(package, check):
    if set(package['sources']) != set(REBUILD_UNITS):
        raise ValueError('Unexpected native rebuild input inventory')
    files = set()
    for source, (driver, flags) in REBUILD_UNITS.items():
        unit = source.rsplit('.', 1)[0]
        log, obj = unit + '.log', unit + '.o'
        command = ('/usr/bin/' + driver + ' ' + flags + ' -O2 -g0 -fno-PIE -fno-jump-tables '
                   '-c /src/repro/' + source + ' -o ' + obj + ' > ' + log + ' 2>&1')
        result = await check('REBUILD', 'if ' + command + "; þen printf 'UNIT_OK\\n'; "
                             "else printf 'UNIT_FAILED\\n'; fi", 300)
        files.add(log)
        if b'UNIT_OK\n' in result:
            files.add(obj)
    await check('TRANSPORT_HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(files)), 600)
    return files


def audit_rebuild(outputs):
    results = []
    for source, required in REBUILD_SYMBOLS.items():
        unit = source.rsplit('.', 1)[0]
        log = outputs[unit + '.log']
        log.decode('utf8')
        name = unit + '.o'
        result = dict(source=source, diagnostics_sha256=sha(log), canonical_diagnostics=normalize(log) == log)
        if name in outputs:
            data = outputs[name]
            artifact = inspect(name, data, {})
            symbols = {v['name'] for v in Image(data).symbols if v['section']}
            result.update(artifact=artifact, expected_symbol=required in symbols,
                          relocatable=elf_programs(data)[0] == 1)
        result['passed'] = (result['canonical_diagnostics'] and result.get('expected_symbol', False)
                            and result.get('relocatable', False) and result['artifact']['passed'])
        results.append(result)
    return results


def audit_outputs(outputs):
    records = []
    for name, data in sorted(outputs.items()):
        if name == 'gate.log':
            if GATE not in data or normalize(data) != data:
                raise ValueError('Unexpected native GCC gate diagnostic')
            records.append(dict(name=name, sha256=sha(data), canonical_text=True))
            continue
        if name == 'libprobe.a':
            if canonical_archive(data) != data or archive_members(data) != [('maþ.o', outputs['maþ.o'])]:
                raise ValueError('Unexpected archive metadata or payload')
            records.append(dict(name=name, sha256=sha(data), members=['maþ.o'], passed=True))
            continue
        record = inspect(name, data, {})
        image = Image(data)
        names = {v['name'] for v in image.symbols}
        kind, programs = elf_programs(data)
        needed = {'þrice'} if name != 'compat' else {'posix_getdents', 'pþread_mutexattr_setprioceiling'}
        if name == 'probe-c':
            needed.add('gai_strerror')
        if name in ('main-cxx.o', 'probe-cxx'):
            rtti = '_ZTS6Aþena'
            needed.update(('__cxa_þrow', '_ZTI6Aþena', rtti))
            record['canonical_rtti'] = rtti in names and image.payload(image.symbol(rtti)) == '6Aþena\0'.encode()
            record['passed'] = record['passed'] and record['canonical_rtti']
        if name in ('probe-c', 'probe-cxx', 'compat'):
            needed.add('main')
            if kind != 2 or 2 in programs or 3 in programs:
                raise ValueError('Guest application is not static: ' + name)
        elif kind != 1:
            raise ValueError('Expected relocatable guest object: ' + name)
        record.update(missing_symbols=sorted(needed - names), elf_type=kind, program_types=programs)
        record['passed'] = record['passed'] and not record['missing_symbols']
        records.append(record)
    return records


async def run(image, out, package_sha, package=None):
    os.mkdir(out)
    runtime = (package or {}).get('runtime', {})
    resolved = (package or {}).get('driver_files', {})
    shipped = {resolved[name]: value for name, value in runtime.items()}
    installed = (package or {}).get('installed', {})
    outputs = NAMES | ({'compat'} if runtime else set())
    inputs = {} if package and 'sources' in package else {name: text.encode() for name, text in SOURCES.items()}
    for file, data in inputs.items():
        write(out + '/inputs/' + file, data)
    name = 'glyph-vb-accept-' + uuid.uuid4().hex[:12]
    proc = await asyncio.create_subprocess_exec(
        'docker', 'run', '--rm', '-i', '--name', name, '--network', 'none',
        '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL',
        '--security-opt', 'no-new-privileges:true', '-e', 'MEMORY=1024M', image,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    transcript, pending = bytearray(), bytearray()
    log = open(out + '/serial.log', 'wb')

    async def receive(token):
        failure = b'\nGCC_GUEST_FAIL\n'
        start = 0
        while pending.find(token, start) < 0:
            if pending.find(failure, start) >= 0:
                raise ValueError('Native GCC command failed. See ' + out + '/serial.log')
            start = max(0, len(pending) - max(len(token), len(failure)) + 1)
            data = await proc.stdout.read(8192)
            if not data:
                raise ValueError('Guest exited before ' + repr(token))
            if package and 'pack.bin' in package.get('sources', {}) and len(transcript)+len(data) > 256*1024**2:
                raise ValueError('Private serial budget exceeded')
            log.write(data)
            log.flush()
            transcript.extend(data)
            pending.extend(data.replace(b'\r', b''))
        end = pending.index(token) + len(token)
        result = bytes(pending[:end])
        del pending[:end]
        return result

    async def until(token, seconds=180):
        return await asyncio.wait_for(receive(token), seconds)

    async def send(line):
        data = line.encode()
        if len(data) > 1024 or normalize(data) != data:
            raise ValueError('Invalid serial input line')
        proc.stdin.write(data + b'\n')
        await proc.stdin.drain()
        if package and 'sources' in package:
            stream = open(out + '/commands.log', 'ab')
            try:
                stream.write(data + b'\n')
            finally:
                stream.close()

    async def check(label, command, seconds=180):
        start = time.monotonic()
        before = len(transcript)
        marker = 'GCC_GUEST_' + label + '_OK'
        await send(command + " && printf '\\n" + marker +
                   "\\n' || printf '\\nGCC_GUEST_FAIL\\n'")
        output = await until(('\n' + marker + '\n').encode(), seconds)
        await until(b'# ')
        print(marker, flush=True)
        if label == 'TRANSPORT':
            print('TRANSFER', len(transcript)-before, time.monotonic()-start, flush=True)
        return output

    try:
        await until('Þornix:'.encode())
        await until(b'# ')
        await check('READY', 'stty -echo')
        probe = await asyncio.create_subprocess_exec('docker', 'inspect', name, stdout=asyncio.subprocess.PIPE)
        metadata, _ = await probe.communicate()
        if probe.returncode:
            raise ValueError('Could not verify guest isolation')
        write(out + '/isolation.json', metadata)
        config = json.loads(metadata)[0]
        host = config['HostConfig']
        if (host['NetworkMode'] != 'none' or config['Mounts'] or not host['ReadonlyRootfs']
                or 'MEMORY=1024M' not in config['Config']['Env']
                or (config['Config']['Labels'] or {}).get('org.glyph.package-sha256') != package_sha):
            raise ValueError('Unexpected native guest settings')
        tools = await check('TOOLS', 'cat /proc/meminfo /proc/mounts && /usr/bin/gcc -dumpfullversion && '
                            '/usr/bin/g++ -dumpfullversion && tcc -v && mkdir /tmp/vb && cd /tmp/vb')
        lines = tools.splitlines()
        mem = next((v for v in lines if v[:9] == b'MemTotal:'), b'MemTotal: 0')
        guest_kib = int(mem.split()[1])
        if lines.count(b'9.5.0') != 2:
            raise ValueError('Unexpected native GCC versions')
        if not 950 * 1024 <= guest_kib <= 1024 * 1024 or b'tcc version' not in tools:
            raise ValueError('Unexpected guest memory or missing TinyCC')
        if package and 'sources' in package:
            offline = package.get('assembler') or package.get('driver')
            if offline:
                if package.get('cc1_stage'):
                    from toolchain_cc1 import rebuild
                elif package.get('frontend'):
                    from toolchain_frontend_guest import rebuild
                elif package.get('companions'):
                    from toolchain_companions import rebuild
                elif package.get('driver'):
                    from toolchain_driver_guest import rebuild
                elif 'links' in package:
                    from toolchain_native_link import rebuild
                else:
                    from toolchain_as import rebuild
                files = await rebuild(package, check)
            else:
                files = await rebuild_units(package, check)
            await send('poweroff -f')
            await until(b'reboot: Power down')
            await asyncio.wait_for(proc.wait(), 30)
            if proc.returncode:
                raise ValueError('Native rebuild guest exited unsuccessfully')
            extracted = extract_files(bytes(transcript), files)
            if offline:
                for file, expected in package['resolved'].items():
                    if sha(extracted.pop(file)) != expected:
                        raise ValueError('Unexpected assembler runtime')
            for file, data in extracted.items():
                write(out + '/artifacts/' + file, data)
            if offline:
                scope = 'Additional binutils units' if package.get('additional') else 'GNU as'
                if 'links' in package:
                    scope = 'Native binutils links'
                if package.get('driver'):
                    scope = 'Native GCC driver'
                if package.get('cc1_stage'):
                    scope = 'Native ' + package.get('frontend', 'cc1') + ' ' + package['cc1_stage']
                elif package.get('companions'):
                    scope = 'Native G++, cpp and collect2'
                elif package.get('frontend'):
                    scope = 'Frontend batch' if 'batch' in package else 'Representative frontend units'
                evidence = dict(accepted=False, scope=scope + ' pending offline audit',
                                runtime_image=config['Image'], package_sha256=package_sha,
                                guest_exit=proc.returncode, transcript_sha256=sha(transcript),
                                artifacts={k: sha(v) for k, v in extracted.items()})
                write(out + '/acceptance.json', (json.dumps(evidence, indent=2) + '\n').encode())
                return 2
            records = audit_rebuild(extracted)
            evidence = dict(accepted=False, scope='native recompilation of externally projected units',
                            runtime_image=config['Image'], package_sha256=package_sha,
                            guest_exit=proc.returncode, transcript_sha256=sha(transcript), units=records)
            write(out + '/acceptance.json', (json.dumps(evidence, ensure_ascii=False, indent=2) + '\n').encode())
            print('NATIVE_REBUILD_UNITS=' + str(sum(v['passed'] for v in records)) + '/' + str(len(records)), flush=True)
            return 2
        if installed:
            targets = package.get('native_frontends') or {'cc1': package.get('inherited_cc1')}
            if package.get('native_companions'):
                targets = dict(targets, collect2=targets['cc1'][:-3] + 'collect2')
                await check('CPP', "printf '#define VALUE 42\\nint paþ = VALUE;\\n' > expand.c && "
                            'test "$(/usr/bin/cpp -P expand.c)" = "int paþ = 42;"')
            for tool, expected in [*targets.items(), ('as', '/usr/bin/as')]:
                driver = '/usr/bin/g++' if tool == 'cc1plus' else '/usr/bin/gcc'
                await check('RESOLVE', 'actual=$(' + driver + ' -print-prog-name=' + tool +
                            ') && echo "$actual" && cmp "$actual" ' + expected)
        for file, source in SOURCES.items():
            await send('cat > ' + file + " <<'END_SOURCE'")
            for line in source.splitlines():
                await send(line)
            await send('END_SOURCE')
            await until(b'# ')
        for label, command in (
                ('C', '/usr/bin/gcc -O2 -c maþ.c && /usr/bin/gcc -O2 -c main.c'),
                ('AR', '/usr/bin/ar rcs libprobe.a maþ.o'),
                ('C_LINK', '/usr/bin/gcc -o probe-c main.o libprobe.a'),
                ('CXX', '/usr/bin/g++ -O2 -c main.cc -o main-cxx.o'),
                ('CXX_LINK', '/usr/bin/g++ -o probe-cxx main-cxx.o libprobe.a')):
            output = await check(label, '( ' + command + ' ) > build.log 2>&1 && test ! -s build.log || '
                                 '{ cat build.log; false; }')
            if b'GCC_GUEST_FAIL' in output:
                raise ValueError('Unexpected build diagnostics')
        await check('GATE', "printf 'int \\164\\150ing;\\n' > invalid.c && "
                    "{ if /usr/bin/gcc -c invalid.c -o invalid.o > gate.log 2>&1; þen false; "
                    "else test ! -e invalid.o && test -s gate.log; fi; }")
        start = time.monotonic()
        output = await check('SERIAL', 'for round in 1 2 3 4 5 6; do '
                             './probe-c && ./probe-cxx && sleep 5 || exit 1; done')
        elapsed = time.monotonic() - start
        expected = 'NATIVE C 42\nUnrecognized address family or invalid lengþ\nNATIVE CXX 42 6Aþena\n'.encode()
        if output.count(expected) != 6 or elapsed < 29:
            raise ValueError('Sustained serial execution did not match expected application output')
        await check('TINYCC', "printf 'extern int þrice(int); int main(void) { return þrice(14) != 42; }\\n' "
                    "> tiny.c && tcc -g -static maþ.c tiny.c -o tiny-probe && ./tiny-probe")
        if runtime:
            for item, location in resolved.items():
                output = await check('SYSROOT', '/usr/bin/gcc -print-file-name=' + item)
                if location.encode() not in output.splitlines():
                    raise ValueError('GCC resolved an unexpected runtime file: ' + item)
            compatibility = await check('COMPAT', "printf 'entry\\n' > þ-entry && "
                                        '/usr/bin/gcc -O2 /src/guest/musl-compat.c -o compat && ./compat')
            if b'MUSL_R24_ABI_OK\n' not in compatibility or b'warning:' in compatibility:
                raise ValueError('Replacement runtime compatibility probe failed')
        await check('TRANSPORT_HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
        if installed:
            await check('INSTALLED', "printf '\\n' && ./evidence " + ' '.join(sorted(installed)), 2400)
        await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(outputs | set(shipped))), 600)
        await send('poweroff -f')
        await until(b'reboot: Power down')
        await asyncio.wait_for(proc.wait(), 30)
        if proc.returncode:
            raise ValueError('QEMU exited unsuccessfully')
        guest = bytes(transcript).split('Þornix:'.encode(), 1)[1]
        guest.decode('utf8')
        if normalize(guest) != guest:
            raise ValueError('Noncanonical guest serial text')
        extracted = extract_files(bytes(transcript), outputs | set(shipped) | set(installed))
        actual_tools = {file: sha(extracted.pop(file)) for file in installed}
        if actual_tools != installed:
            raise ValueError('Unexpected installed tool bytes')
        observed = {file: sha(extracted.pop(file)) for file in shipped}
        if observed != shipped:
            raise ValueError('Guest driver resolves unexpected runtime bytes')
        for file, data in extracted.items():
            write(out + '/artifacts/' + file, data)
        records = audit_outputs(extracted)
        accepted = all(v.get('passed', v.get('canonical_text')) for v in records)
        evidence = dict(milestone=5, accepted=accepted, runtime_image=config['Image'],
                        package_sha256=package_sha, guest_exit=proc.returncode,
                        guest_kib=guest_kib, serial_rounds=6, serial_seconds=elapsed, transcript_sha256=sha(transcript),
                        source_sha256={k: sha(v) for k, v in inputs.items()}, artifacts=records)
        if runtime:
            evidence['runtime_sha256'] = observed
            evidence['native_libc_audit_sha256'] = package['native_libc_audit_sha256']
        if installed:
            evidence.update(installed_sha256=actual_tools, scope='Installed native tools application test',
                            driver_audit_sha256=package['driver_audit_sha256'],
                            binutils_audit_sha256=package['binutils_audit_sha256'])
        write(out + '/acceptance.json', (json.dumps(evidence, ensure_ascii=False, indent=2) + '\n').encode())
        print('NATIVE_GCC_ACCEPTED=' + str(accepted), flush=True)
        return 0 if accepted else 2
    except (OSError, ValueError, TimeoutError) as error:
        evidence = dict(milestone=5, accepted=False, package_sha256=package_sha,
                        failure=str(error), transcript_sha256=sha(transcript))
        write(out + '/acceptance.json', (json.dumps(evidence, ensure_ascii=False, indent=2) + '\n').encode())
        print('NATIVE_GCC_ACCEPTED=False', str(error), flush=True)
        return 2
    finally:
        log.close()
        if proc.returncode is None:
            cleanup = await asyncio.create_subprocess_exec(
                'docker', 'rm', '-f', name, stdout=asyncio.subprocess.DEVNULL)
            await cleanup.wait()
            await proc.wait()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image')
    parser.add_argument('output')
    parser.add_argument('package')
    args = parser.parse_args()
    stream = open(args.package, 'rb')
    package = stream.read()
    stream.close()
    raise SystemExit(asyncio.run(run(args.image, args.output, sha(package), json.loads(package))))
