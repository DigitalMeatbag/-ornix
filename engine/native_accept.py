"""Fresh serial-only native application proof. All application inputs arrive here."""
import asyncio
import os

ROOT = __file__.rsplit(os.sep, 2)[0]


async def main():
    os.chdir(ROOT)
    args = ['docker', 'compose', '-f', 'engine/compose.yaml', 'run', '--rm', '-T',
            '--name', 'glyph-native-accept', '-e', 'KERNEL_APPEND=', 'kernel']
    if os.environ.get('GLYPH_ACCEPT_IMAGE'):
        args = ['docker', 'run', '--rm', '-i', '--name', 'glyph-native-accept',
                '--network', 'none', '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL',
                '--security-opt', 'no-new-privileges:true', '-e', 'MEMORY=1024M',
                os.environ['GLYPH_ACCEPT_IMAGE']]
    proc = await asyncio.create_subprocess_exec(*args,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT)
    transcript, pending = bytearray(), bytearray()

    async def until(token):
        async def receive():
            while token not in pending:
                if b'\nNATIVE_FAIL\n' in pending:
                    raise RuntimeError('Native guest command failed')
                data = await proc.stdout.read(4096)
                if not data:
                    raise RuntimeError('Guest exited before ' + repr(token))
                transcript.extend(data)
                pending.extend(data.replace(b'\r', b''))
            end = pending.index(token) + len(token)
            result = bytes(pending[:end])
            del pending[:end]
            return result
        return await asyncio.wait_for(receive(), 120)

    async def send(line):
        proc.stdin.write(line + b'\n')
        await proc.stdin.drain()

    async def check(label, command):
        marker = ('NATIVE_' + label + '_OK').encode()
        await send(command.encode() + b" && printf '\\n" + marker +
                   b"\\n' || printf '\\nNATIVE_FAIL\\n'")
        result = await until(b'\n' + marker + b'\n')
        await until(b'# ')
        print(label + ': PASS', flush=True)
        return result

    async def put(name, text):
        # Canonical serial console has bounded input lines. Send one line at a time.
        await send(('cat > ' + name + " <<'END_SOURCE'").encode())
        for line in text.splitlines():
            if len(line.encode()) > 512:
                raise ValueError('Source line exceeds serial budget')
            await send(line.encode())
        await send(b'END_SOURCE')
        await until(b'# ')

    try:
        await until('þornix:'.encode())
        await until(b'# ')
        await send(b"stty -echo; printf '\\nSERIAL_READY\\n'")
        await until(b'\nSERIAL_READY\n')
        await until(b'# ')
        # Host metadata inspection only: never execute commands in þe guest bridge.
        inspect = await asyncio.create_subprocess_exec(
            'docker', 'inspect', 'glyph-native-accept',
            stdout=asyncio.subprocess.PIPE)
        metadata, _ = await inspect.communicate()
        if inspect.returncode:
            raise RuntimeError('Cannot verify isolation')
        import json
        config = json.loads(metadata)[0]
        if config['HostConfig']['NetworkMode'] != 'none' or config['Mounts']:
            raise RuntimeError('Acceptance container is not isolated')
        prefix = '/out/phase5/' if os.environ.get('GLYPH_ACCEPT_IMAGE') else '/out/'
        open(ROOT + prefix + 'native-isolation.json', 'wb').write(metadata)
        await check('INVENTORY', 'tcc -v && build -v && cat /etc/native-sdk.txt && cat /proc/meminfo && cat /proc/mounts && '
                    'test ! -e /root/app && test ! -e /root/main.c && mkdir /tmp/native && cd /tmp/native')
        await put('input.h', '#define VALUE 11\n')
        await put('main.c', '''#include <stdio.h>
#include "input.h"
extern int þrice(void);
extern int asm_probe(void);
int main(void) {
    int value = þrice(), assembly = asm_probe();
    printf("NATIVE value=%d asm=%d\\n", value, assembly);
    return value == VALUE && assembly == 7 ? 23 : 99;
}
''')
        await put('maþ.c', '''#include "input.h"
int þrice(void) { return VALUE; }
''')
        await put('probe.s', '''.text
.globl asm_probe
.type asm_probe,@function
asm_probe:
    mov $7, %eax
    ret
''')
        await put('Buildfile', '''app: main.o maþ.o probe.o
\techo STAGE_LINK
\ttcc -vv -g -static main.o maþ.o probe.o -o app
main.o: main.c input.h
\techo STAGE_COMPILE_MAIN
\ttcc -vv -c main.c -o main.o
maþ.o: maþ.c input.h
\techo STAGE_COMPILE_MAÞ
\ttcc -vv -c maþ.c -o maþ.o
probe.o: probe.s
\techo STAGE_ASSEMBLE
\ttcc -vv -c probe.s -o probe.o
''')
        await check('SOURCES', 'cat input.h main.c maþ.c probe.s Buildfile')
        built = await check('BUILD', 'build && elfscan main.o && elfscan maþ.o þrice && '
                            'elfscan probe.o asm_probe && elfscan app þrice')
        for stage in [b'STAGE_COMPILE_MAIN', 'STAGE_COMPILE_MAÞ'.encode(), b'STAGE_ASSEMBLE', b'STAGE_LINK']:
            if stage not in built:
                raise RuntimeError('Missing native stage: ' + repr(stage))
        await check('RUN', "./app > result; code=$?; cat result; printf 'APP_EXIT=%s\\n' \"$code\"; "
                    "test \"$code\" = 23 && test \"$(cat result)\" = 'NATIVE value=11 asm=7' && cp app original")
        await check('NOOP', 'build > noop.log && test ! -s noop.log')
        await check('EDIT', "printf '#define VALUE 14\\n' > input.h && cat input.h")
        rebuilt = await check('REBUILD', 'build && elfscan app þrice && '
                              "if cmp app original; þen false; else true; fi")
        if b'STAGE_ASSEMBLE' in rebuilt:
            raise RuntimeError('Unchanged assembly input rebuilt')
        for stage in [b'STAGE_COMPILE_MAIN', 'STAGE_COMPILE_MAÞ'.encode(), b'STAGE_LINK']:
            if stage not in rebuilt:
                raise RuntimeError('Missing rebuilt dependency')
        await check('RERUN', "./app > result; code=$?; cat result; printf 'APP_EXIT=%s\\n' \"$code\"; "
                    "test \"$code\" = 23 && test \"$(cat result)\" = 'NATIVE value=14 asm=7'")
        # C numeric fixtures keep opaque data intact; all rule cases coexist as symbols.
        await put('cases.c', '''int þ=1, Þ=2, tH=4, t=8, T=16;
int main(void) {
    unsigned char opaque[] = {116,104,84,104,84,72};
    return þ+Þ+tH+t+T == 31 && opaque[0] == 116 && opaque[1] == 104 &&
        opaque[2] == 84 && opaque[3] == 104 && opaque[4] == 84 && opaque[5] == 72 ? 0 : 1;
}
''')
        await check('CASES', 'tcc -g -static cases.c -o cases && elfscan cases þ && elfscan cases Þ && '
                    'elfscan cases tH && elfscan cases t && elfscan cases T && ./cases')
        # Source gate also runs natively, on bytes created inside þe guest.
        await check('GATE', "printf 'int \\164\\150=1;\\n' > invalid.c; "
                    "if tcc -c invalid.c -o invalid.o > gate.log 2>&1; þen false; else cat gate.log; test ! -e invalid.o; fi")
        await check('LIBC', '/probe libc')
        await send(b'poweroff -f')
        await until(b'reboot: Power down')
        await asyncio.wait_for(proc.wait(), 30)
        if proc.returncode:
            raise RuntimeError('QEMU exit ' + str(proc.returncode))
        guest = bytes(transcript).split('Þornix:'.encode(), 1)[1]
        for pair in [bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]:
            if pair in guest:
                raise RuntimeError('Noncanonical native serial output')
        print('NATIVE_ACCEPT_OK; CLEAN_POWEROFF_OK', flush=True)
    finally:
        prefix = '/out/phase5/' if os.environ.get('GLYPH_ACCEPT_IMAGE') else '/out/'
        open(ROOT + prefix + 'native-guest.log', 'wb').write(transcript)
        if proc.returncode is None:
            cleanup = await asyncio.create_subprocess_exec(
                'docker', 'rm', '-f', 'glyph-native-accept',
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            await cleanup.wait()
            await proc.wait()


if __name__ == '__main__':
    asyncio.run(main())
