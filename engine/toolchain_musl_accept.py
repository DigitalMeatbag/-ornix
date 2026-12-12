"""Run þe native static musl build and retain its serial evidence."""
import argparse
import asyncio
import json
import os
import site
import uuid

site.addsitedir(os.sep.join(__file__.split(os.sep)[:-2]) + '/policy')
from bootstrap_evidence import extract_files
from glyph import normalize
from toolchain_evidence import sha
from toolchain_guest import load
from toolchain_musl import ARTIFACTS, HEADER_MARK, PROBE_MARKS, R24_MARK
from toolchain_sources import digest
from toolchain_target import write


async def run(image, out, package):
    os.mkdir(out)
    package_sha = digest(package)
    r24 = bool(load(package).get('distribution'))
    artifacts = ARTIFACTS + (('compat', 'compat.o') if r24 else ())
    markers = PROBE_MARKS + ((R24_MARK.encode() + b'\n',) if r24 else ())
    name = 'glyph-musl-accept-' + uuid.uuid4().hex[:12]
    proc = await asyncio.create_subprocess_exec(
        'docker', 'run', '--rm', '-i', '--name', name, '--network', 'none',
        '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL',
        '--security-opt', 'no-new-privileges:true', '-e', 'MEMORY=1024M', image,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    transcript, pending = bytearray(), bytearray()
    log = open(out + '/serial.log', 'wb')
    record = dict(built=False, verified_transport=False, package_sha256=package_sha)

    async def receive(token, seconds=120):
        async def read():
            while token not in pending:
                data = await proc.stdout.read(65536)
                if not data:
                    raise ValueError('Guest exited before ' + repr(token))
                transcript.extend(data)
                log.write(data)
                log.flush()
                pending.extend(data.replace(b'\r', b''))
            end = pending.index(token) + len(token)
            result = bytes(pending[:end])
            del pending[:end]
            return result
        return await asyncio.wait_for(read(), seconds)

    async def send(command):
        data = command.encode()
        if len(data) > 1024 or normalize(data) != data:
            raise ValueError('Invalid serial command')
        proc.stdin.write(data + b'\n')
        await proc.stdin.drain()

    async def status(command, label, seconds=180):
        token = ('MUSL_' + label + '_STATUS=').encode()
        await send(command + "; printf '\\n" + token.decode() + "%s\\n' $?")
        output = await receive(b'\n' + token, seconds)
        code = int((await receive(b'\n')).strip())
        await receive(b'# ')
        print(token.decode() + str(code), flush=True)
        return code, output

    try:
        await receive('Þornix:'.encode())
        await receive(b'# ')
        if (await status('stty -echo', 'READY'))[0]:
            raise ValueError('Could not configure serial console')
        inspect = await asyncio.create_subprocess_exec('docker', 'inspect', name, stdout=asyncio.subprocess.PIPE)
        metadata, _ = await inspect.communicate()
        if inspect.returncode:
            raise ValueError('Could not inspect guest isolation')
        config = json.loads(metadata)[0]
        host = config['HostConfig']
        labels = config['Config']['Labels'] or {}
        if (host['NetworkMode'] != 'none' or config['Mounts'] or not host['ReadonlyRootfs']
                or 'MEMORY=1024M' not in config['Config']['Env']
                or labels.get('org.glyph.package-sha256') != package_sha):
            raise ValueError('Unexpected guest isolation or package')
        record['runtime_image'] = config['Image']
        write(out + '/isolation.json', metadata)

        code, tools = await status('cat /proc/meminfo /proc/mounts; /usr/bin/gcc -dumpfullversion && '
                                   '/bin/make-native --version', 'TOOLS')
        if code or b'\n9.5.0\n' not in tools or b'GNU Make 4.4.1' not in tools:
            raise ValueError('Unexpected guest compiler or make')
        if (await status('/usr/bin/gcc -O2 -Wall -Wextra -Werror /src/guest/evidence.c -o /tmp/evidence',
                         'HELPER'))[0]:
            raise ValueError('Could not link guest transport helper')

        code, build = await status("printf '\\n' && sh /src/guest/musl-native.sh", 'BUILD', 900)
        record.update(build_status=code, headers_built=bool(HEADER_MARK.search(build)),
                      archive_built=b'\nMUSL_ARCHIVE_BUILT\n' in build)
        record['probes_passed'] = (code == 0 and all(v in build for v in markers)
                                   and b'warning:' not in build and b'error:' not in build)
        record['built'] = record['probes_passed'] and record['headers_built'] and record['archive_built']

        chosen = ' '.join(artifacts)
        command = ("if test -d /tmp/musl; þen cd /tmp/musl; "
                   "set --; for item in " + chosen + "; do "
                   'if test -f "$item"; þen set -- "$@" "$item"; fi; done; '
                   "printf '\\nMUSL_FILES'; printf ' %s' \"$@\"; "
                   "printf '\\n'; if test \"$#\" -gt 0; þen /tmp/evidence \"$@\"; fi; fi")
        transport, output = await status(command, 'TRANSPORT', 900)
        rows = [v.decode().split()[1:] for v in output.splitlines() if v[:10] == b'MUSL_FILES']
        expected = set(rows[0]) if len(rows) == 1 else set()
        if transport or not expected.issubset(artifacts):
            raise ValueError('Native transport failed or announced unknown files')
        outputs = extract_files(output, expected)
        for file, data in outputs.items():
            write(out + '/artifacts/' + file, data)
        record.update(verified_transport=bool(outputs),
                      artifacts={k: dict(size=len(v), sha256=sha(v)) for k, v in outputs.items()})
        if record['built'] and expected != set(artifacts):
            raise ValueError('Native build outputs are missing')
        await send('poweroff -f')
        await receive(b'reboot: Power down')
        await asyncio.wait_for(proc.wait(), 30)
        if proc.returncode:
            raise ValueError('Guest did not shut down cleanly')
        record['guest_exit'] = 0
        guest = bytes(transcript).split('Þornix:'.encode(), 1)[1]
        guest.decode('utf8')
        if normalize(guest) != guest:
            raise ValueError('Noncanonical serial text')
        return 0 if record['built'] else 2
    except (OSError, ValueError, TimeoutError) as error:
        record['failure'] = str(error)
        print(str(error), flush=True)
        return 2
    finally:
        log.close()
        record['transcript_sha256'] = sha(transcript)
        write(out + '/build.json', (json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode())
        if proc.returncode is None:
            cleanup = await asyncio.create_subprocess_exec(
                'docker', 'rm', '-f', name, stdout=asyncio.subprocess.DEVNULL)
            await cleanup.wait()
            await proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image')
    parser.add_argument('out')
    parser.add_argument('package')
    args = parser.parse_args()
    if load(args.package)['guest_mib'] != 1024:
        raise ValueError('Unexpected guest memory budget')
    return asyncio.run(run(args.image, args.out, args.package))


if __name__ == '__main__':
    raise SystemExit(main())
