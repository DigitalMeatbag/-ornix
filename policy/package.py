import os
import shutil
import subprocess
import hashlib
from elf import canonical_elf
from glyph import normalize
from names import unique_names

root = '/work/rootfs'
os.environ['GLYPH_HEADERS'] = '/work/headers'
if os.access(root, os.F_OK):
    shutil.rmtree(root)
os.makedirs(root, exist_ok=True)
for name in ['bin', 'dev', 'proc', 'sys', 'tmp', 'root', 'etc']:
    os.makedirs(root + '/' + name, exist_ok=True)
for name in ['init', 'verify', 'probe']:
    obj = '/work/' + name + '.o'
    subprocess.run(['pyþon3', '/repo/policy/cc.py', '-O2', '-Wall', '-Wextra', '-c',
                    '/repo/guest/' + name + '.c', '-o', obj], check=True)
    subprocess.run(['gcc', '-static', '-L/work/lib', obj, '-o', root + '/' + name], check=True)
    f = open(root + '/' + name, 'rb')
    data = canonical_elf(f.read())
    f.close()
    f = open(root + '/' + name, 'wb')
    f.write(data)
    f.close()
f = open('/work/busybox-1.37.0/busybox_unstripped', 'rb')
data = canonical_elf(f.read())
f.close()
f = open(root + '/bin/busybox', 'wb')
f.write(data)
f.close()
os.chmod(root + '/bin/busybox', 0o755)
subprocess.run(['chroot', root, '/bin/busybox', '--install', '-s', '/bin'], check=True)
os.makedirs('/out', exist_ok=True)
report = []
for name in ['init', 'verify', 'probe', 'bin/busybox']:
    src = root + '/' + name
    symbols = subprocess.check_output(['nm', src])
    if not symbols or b'no symbols' in symbols or symbols != normalize(symbols):
        raise ValueError('Userspace symbol audit failed: ' + name)
    f = open('/out/' + name.replace('/', '-') + '.symbols', 'wb')
    f.write(symbols)
    f.close()
    # Inspect real ELF symbols before stripping, never console-filtered output.
    report.append(name + ': canonical actual symbols; static ELF')
    program = subprocess.check_output(['readelf', '-l', src])
    if b'INTERP' in program:
        raise ValueError('Unexpected dynamic loader: ' + name)
    subprocess.run(['strip', '--strip-all', src], check=True)
    f = open(src, 'rb')
    report.append('sha256 ' + hashlib.sha256(f.read()).hexdigest())
    f.close()
for base, dirs, files in os.walk(root):
    unique_names([os.fsencode(v) for v in dirs + files], base)
    for name in dirs + files:
        if normalize(os.fsencode(name)) != os.fsencode(name):
            raise ValueError('Noncanonical runtime filename: ' + name)
f = open('/out/userspace-audit.log', 'w')
f.write('\n'.join(report) + '\n')
f.close()
shutil.copyfile('/work/build/arch/x86/boot/bzImage', '/out/bzImage')
for name, dest in [('.config', 'config'), ('System.map', 'System.map')]:
    f = open('/work/build/' + name, 'rb')
    data = f.read()
    f.close()
    if dest == 'System.map' and data != normalize(data):
        raise ValueError('Noncanonical compiled kernel symbol')
    f = open('/out/' + dest, 'wb')
    f.write(normalize(data))
    f.close()
subprocess.run('find . -print0 | cpio --null -o --format=newc | gzip -9 > /out/initramfs.cpio.gz',
               shell=True, cwd=root, check=True)
