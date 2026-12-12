"""Build an external Phase V seed kernel in a separate work volume."""
import os
import shutil
import subprocess
from glyph import normalize


def main():
    for name in ['linux-6.18.67', 'pristine', 'build']:
        if not os.access('/work/' + name, os.F_OK):
            shutil.copytree('/seed/' + name, '/work/' + name, symlinks=True)
    for name in ['linux-6.18.67.tar.xz', 'build-id']:
        if not os.access('/work/' + name, os.F_OK):
            shutil.copyfile('/seed/' + name, '/work/' + name)
    os.chdir('/repo')
    for script in ['policy/check.py', 'policy/verify.py', 'engine/build.py']:
        subprocess.run(['pyþon3', '/repo/' + script], check=True)
    symbols = subprocess.check_output(['nm', '/work/build/vmlinux'])
    if not symbols or symbols != normalize(symbols):
        raise ValueError('Seed kernel actual symbol audit failed')
    os.makedirs('/out/phase5', exist_ok=True)
    open('/out/phase5/kernel.symbols', 'wb').write(symbols)
    print('PHASE5_EXTERNAL_SEED_KERNEL_OK', flush=True)


if __name__ == '__main__':
    main()
