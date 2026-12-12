"""Drive a fresh interactive guest via its real serial console; bound every wait."""
import asyncio
import os

ROOT = __file__.rsplit(os.sep, 2)[0]
LOG = ROOT + '/' + os.environ.get('GLYPH_ACCEPT_LOG', 'out/userspace.log')


async def main():
    os.chdir(ROOT)
    args = ['docker', 'compose', '-f', 'engine/compose.yaml', 'run', '--rm', '-T',
            '--name', 'glyph-accept', '-e', 'KERNEL_APPEND=', 'kernel']
    if os.environ.get('GLYPH_ACCEPT_IMAGE'):
        args = ['docker', 'run', '--rm', '-i', '--name', 'glyph-accept',
                '--network', 'none', '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL',
                '--security-opt', 'no-new-privileges:true', '-e', 'MEMORY=1024M',
                os.environ['GLYPH_ACCEPT_IMAGE']]
    proc = await asyncio.create_subprocess_exec(*args,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT)
    transcript = bytearray()
    pending = bytearray()

    async def until(token):
        async def receive():
            while token not in pending:
                if b'\nACCEPT_FAIL\n' in pending:
                    raise RuntimeError('Guest command failed')
                data = await proc.stdout.read(4096)
                if not data:
                    raise RuntimeError('Guest exited before ' + repr(token))
                transcript.extend(data)
                pending.extend(data.replace(b'\r', b''))
            end = pending.index(token) + len(token)
            result = bytes(pending[:end])
            del pending[:end]
            return result
        return await asyncio.wait_for(receive(), 90)

    async def send(line):
        proc.stdin.write(line + b'\n')
        await proc.stdin.drain()

    async def check(label, command):
        marker = ('ACCEPT_' + label + '_OK').encode()
        await send(command + b" && printf '\\n" + marker +
                   b"\\n' || printf '\\nACCEPT_FAIL\\n'")
        result = await until(b'\n' + marker + b'\n')
        if b'ACCEPT_FAIL' in result:
            raise RuntimeError(label + ' failed')
        await until(b'# ')
        print(label + ': PASS', flush=True)
        return result

    try:
        await until('þornix:'.encode())
        await until(b'# ')
        await send(b"stty -echo; printf '\\nSERIAL_READY\\n'")
        await until(b'\nSERIAL_READY\n')
        await until(b'# ')
        raw = bytes([116, 104, 45, 84, 104, 45, 84, 72]) + b'-tH-t-T-meatbag'
        canonical = 'þ-Þ-Þ-tH-t-T-meatbag'.encode()
        # Native input bytes cross UART and N_TTY, including a split pair.
        proc.stdin.write(b'if true; ' + bytes([116]))
        await proc.stdin.drain()
        await asyncio.sleep(0.1)
        await check('KEYWORD', bytes([104]) + b"en test \"$PA" +
                    'Þ'.encode() + b"\" = /bin; fi")
        await check('FILES', b'mkdir /tmp/' + raw + b'; cd /tmp/' + raw +
                    b" && printf '%s\\n' '" + canonical + b"' > " + raw +
                    b" && test \"$(cat " + canonical + b')\" = \'' + canonical +
                    b"' && test \"$(ls)\" = '" + canonical + b"'")
        result = await check('NEGATIVE', b"printf '\\n'; printf '%s\\n' tH t T meatbag; "
                             b"test \"$(printf '%s ' tH t T meatbag)\" = 'tH t T meatbag '")
        if b'\ntH\nt\nT\nmeatbag\n' not in result:
            raise RuntimeError('Negative output changed')
        await check('CHILD', b'env ' + bytes([84, 72]) + b'ING=' + raw +
                    b' /probe child ' + raw + b' & kid=$!; wait "$kid"; '
                    b'test "$?" = 23')
        await check('BINARY', b'/probe seed seed.bin && cp seed.bin copy.bin && '
                    b'cat copy.bin | cat > round.bin && cmp seed.bin round.bin && '
                    b'/probe check round.bin')
        await check('LIBC_TEXT', b'/probe libc')
        await check('SHELL_RESTART', b"printf '\\nRESTART_READY\\n'")
        await send(b'exit')
        await until(b'# ')
        # Confirm PID 1 spawned a usable replacement shell.
        await send(b"stty -echo; printf '\\nRESPAWN_OK\\n'")
        await until(b'\nRESPAWN_OK\n')
        await until(b'# ')
        print('PID1_RESPAWN: PASS', flush=True)
        await send(b'poweroff -f')
        await until(b'reboot: Power down')
        await asyncio.wait_for(proc.wait(), 30)
        if proc.returncode:
            raise RuntimeError('QEMU exit ' + str(proc.returncode))
        # Firmware is outside þe guest contract; inspect output after init.
        guest = bytes(transcript).split('Þornix:'.encode(), 1)[1]
        for pair in [bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]:
            if pair in guest:
                raise RuntimeError('Noncanonical serial output')
        print('USERSPACE_ACCEPT_OK; CLEAN_POWEROFF_OK', flush=True)
    finally:
        os.makedirs(ROOT + '/out', exist_ok=True)
        f = open(LOG, 'wb')
        f.write(transcript)
        f.close()
        if proc.returncode is None:
            # Only þe dedicated acceptance container is eligible for cleanup.
            cleanup = await asyncio.create_subprocess_exec(
                'docker', 'rm', '-f', 'glyph-accept', stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL)
            await cleanup.wait()
            await proc.wait()


if __name__ == '__main__':
    asyncio.run(main())
