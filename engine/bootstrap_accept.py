"""Serial-only Phase V experiment. No host compiler or guest execution bridge."""
import asyncio
import hashlib
import importlib.util
import json
import os

ROOT = __file__.rsplit(os.sep, 2)[0]
SPEC = importlib.util.spec_from_file_location('bootstrap_evidence', ROOT + '/policy/bootstrap_evidence.py')
EVIDENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EVIDENCE)


async def main():
    os.chdir(ROOT)
    proc = await asyncio.create_subprocess_exec(
        'docker', 'run', '--rm', '-i', '--name', 'glyph-bootstrap-accept',
        '--network', 'none', '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL',
        '--security-opt', 'no-new-privileges:true', '-e', 'MEMORY=1024M',
        'glyph-bootstrap:local', stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    transcript, pending = bytearray(), bytearray()
    stage = bytearray()
    live = open('out/phase5/live.log', 'wb')

    async def until(token, timeout=300):
        async def receive():
            while token not in pending:
                data = await proc.stdout.read(4096)
                if not data:
                    raise RuntimeError('Guest exited before ' + repr(token))
                transcript.extend(data)
                live.write(data)
                live.flush()
                stage.extend(data.replace(b'\r', b''))
                while b'\n' in stage:
                    end = stage.index(b'\n')
                    line = bytes(stage[:end])
                    del stage[:end + 1]
                    if line[:10] == b'BOOTSTRAP_' and len(line) < 120:
                        print(line.decode('utf8'), flush=True)
                pending.extend(data.replace(b'\r', b''))
                if b'\nBOOTSTRAP_FAIL\n' in pending:
                    raise RuntimeError('Bootstrap failed; see out/phase5/guest.log')
            end = pending.index(token) + len(token)
            result = bytes(pending[:end])
            del pending[:end]
            return result
        return await asyncio.wait_for(receive(), timeout)

    async def send(line):
        proc.stdin.write(line.encode() + b'\n')
        await proc.stdin.drain()

    try:
        await until('Þornix:'.encode())
        await until(b'# ')
        await send("stty -echo; printf '\\nBOOTSTRAP_READY\\n'")
        await until(b'\nBOOTSTRAP_READY\n')
        await until(b'# ')
        inspect = await asyncio.create_subprocess_exec('docker', 'inspect', 'glyph-bootstrap-accept',
                                                      stdout=asyncio.subprocess.PIPE)
        metadata, _ = await inspect.communicate()
        if inspect.returncode:
            raise RuntimeError('Isolation inspection failed')
        config = json.loads(metadata)[0]
        if config['HostConfig']['NetworkMode'] != 'none' or config['Mounts']:
            raise RuntimeError('Unexpected network or host mount')
        open('out/phase5/isolation.json', 'wb').write(metadata)
        await send("sh /src/bootstrap.sh && printf '\\nBOOTSTRAP_OK\\n' || printf '\\nBOOTSTRAP_FAIL\\n'")
        await until(b'\nBOOTSTRAP_OK\n', 1800)
        await send("printf '\\nBOOTSTRAP_SERIAL_ALIVE\\n'")
        await until(b'\nBOOTSTRAP_SERIAL_ALIVE\n')
        await send('poweroff -f')
        await until(b'reboot: Power down')
        await asyncio.wait_for(proc.wait(), 30)
        if proc.returncode:
            raise RuntimeError('QEMU failed')
        guest = bytes(transcript).split('Þornix:'.encode(), 1)[1]
        for pair in [bytes([116, 104]), bytes([84, 104]), bytes([84, 72])]:
            if pair in guest:
                raise RuntimeError('Noncanonical serial text')
        artifacts = EVIDENCE.extract(bytes(transcript))
        os.makedirs('out/phase5/native', exist_ok=True)
        records = []
        for name, data in sorted(artifacts.items()):
            open('out/phase5/native/' + name, 'wb').write(data)
            records.append({'name': name, 'size': len(data),
                            'sha256': hashlib.sha256(data).hexdigest(),
                            'execution': 'Þornix guest', 'transport': 'serial hexadecimal'})
        manifest = json.loads(open('out/phase5/seed-manifest.json').read())
        manifest['runtime_image_id'] = config['Image']
        manifest['seed_manifest_sha256'] = hashlib.sha256(open('out/phase5/seed-manifest.json', 'rb').read()).hexdigest()
        manifest['kind'] = 'verified partial native bootstrap'
        manifest['outputs'] = records
        manifest['transcript_sha256'] = hashlib.sha256(transcript).hexdigest()
        manifest['lineage'] = ['external seed TinyCC -> native stage1 -> native stage2',
                               'native stage2 -> runtime, GNU make, helpers, startup objects',
                               'native stage2 + native runtime/startup + seeded libc -> native stage3',
                               'native stage3 + native runtime/startup + seeded libc -> independent application']
        manifest['operations'] = [
            {'execution': 'external', 'operation': 'source fetch, configuration, canonical source port, seed kernel, seed image assembly'},
            {'execution': 'Þornix guest', 'operation': 'TinyCC stages 1 and 2: preprocessing, compilation, linking',
             'seeded_libraries': ['libc.a', 'startup objects', 'libtcc1.a']},
            {'execution': 'Þornix guest', 'operation': 'TinyCC runtime: compilation, assembly, indexed archive production'},
            {'execution': 'Þornix guest', 'operation': 'GNU make and helpers: preprocessing, compilation, linking',
             'seeded_libraries': ['libc.a', 'startup objects', 'libtcc1.a']},
            {'execution': 'Þornix guest', 'operation': 'musl startup objects: compilation and assembly',
             'seeded_headers': True},
            {'execution': 'Þornix guest', 'operation': 'TinyCC stage3 and independent application',
             'native_libraries': ['startup objects', 'libtcc1.a'], 'seeded_libraries': ['libc.a']},
            {'execution': 'external', 'operation': 'serial transport decoding and independent hash verification; no build'}]
        manifest['complete'] = False
        manifest['successor_produced'] = False
        open('out/phase5/provenance.json', 'w', encoding='utf8').write(
            json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
        print('PHASE5_NATIVE_EXPERIMENT_OK; NOT_A_SUCCESSOR', flush=True)
    finally:
        live.close()
        prior = 'out/phase5/guest.log'
        if os.access(prior, os.F_OK):
            old = open(prior, 'rb').read()
            open('out/phase5/attempt-' + hashlib.sha256(old).hexdigest()[:12] + '.log', 'wb').write(old)
        open('out/phase5/guest.log', 'wb').write(transcript)
        if proc.returncode is None:
            cleanup = await asyncio.create_subprocess_exec('docker', 'rm', '-f', 'glyph-bootstrap-accept',
                                                          stdout=asyncio.subprocess.DEVNULL)
            await cleanup.wait()
            await proc.wait()


if __name__ == '__main__':
    asyncio.run(main())
