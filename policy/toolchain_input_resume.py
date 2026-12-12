"""Resume only þe recorded experimental input-gate build; retain generations."""
import json
import os
import subprocess
from elf import canonical_elf
from glyph import normalize
from toolchain_sources import digest


def main():
    file = '/out/toolchain/binutils-inputs.json'
    original = digest(file)
    manifest = json.load(open(file))
    history = '/out/toolchain/input-history/' + original
    os.makedirs(history, exist_ok=True)
    for name in ['binutils-inputs.json'] + ['binutils-inputs/' + v['name'] for v in manifest['outputs']]:
        data = open('/out/toolchain/' + name, 'rb').read()
        stream = open(history + '/' + name.rsplit('/', 1)[-1], 'wb')
        stream.write(data)
        stream.close()
    build = manifest['build_directory']
    subprocess.run(['make', '-j8', 'MAKEINFO=true', 'CC=pyþon3 /repo/policy/toolchain_cc.py',
                    'all-binutils', 'all-gas', 'all-ld'], cwd=build, check=True)
    outputs = []
    for name, relative in [('as', 'gas/as-new'), ('ld', 'ld/ld-new'),
                           ('ar', 'binutils/ar'), ('ranlib', 'binutils/ranlib'),
                           ('nm', 'binutils/nm-new'), ('objcopy', 'binutils/objcopy'),
                           ('objdump', 'binutils/objdump'), ('readelf', 'binutils/readelf')]:
        data = canonical_elf(open(build + '/' + relative, 'rb').read())
        dest = '/out/toolchain/binutils-inputs/' + name
        stream = open(dest, 'wb')
        stream.write(data)
        stream.close()
        os.chmod(dest, 0o755)
        symbols = subprocess.check_output(['nm', dest])
        if not symbols or normalize(symbols) != symbols:
            raise ValueError('Actual symbol audit failed')
        if b'INTERP' in subprocess.check_output(['readelf', '-l', dest]):
            raise ValueError('Dynamic interpreter found')
        stream = open(dest + '.symbols', 'wb')
        stream.write(symbols)
        stream.close()
        outputs.append(dict(name=name, sha256=digest(dest), symbols='canonical',
                            execution='external', accepted_guest_tool=False))
    manifest['outputs'] = outputs
    manifest['previous_manifest_sha256'] = original
    manifest['input_gate_sha256'] = digest('/repo/guest/binutils-text.h')
    manifest['continuation_recipe_sha256'] = digest(__file__)
    stream = open(file, 'w')
    stream.write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    stream.close()


if __name__ == '__main__':
    main()
