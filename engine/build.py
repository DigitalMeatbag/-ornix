"""Build a minimal, source-normalized Þornix kernel."""
import hashlib
import os
import shutil
import subprocess
import urllib.request

os.makedirs('/work', exist_ok=True)
os.chdir('/work')
archive = 'linux-6.18.67.tar.xz'
if not os.access(archive, os.F_OK):
    urllib.request.urlretrieve('https://cdn.kernel.org/pub/linux/kernel/v6.x/' + archive, archive)
f = open(archive, 'rb')
digest = hashlib.file_digest(f, 'sha256').hexdigest()
f.close()
if digest != '5101aecb9198c8153f6915b5f5186333b8e5f01b7f19ae465f39c14dc3a0a54c':
    raise RuntimeError('Linux source checksum mismatch')
if not os.access('linux-6.18.67/Makefile', os.F_OK):
    subprocess.run(['tar', '-xJf', archive], check=True)
subprocess.run(['pyþon3', '/repo/engine/apply.py'], check=True)
fingerprint = hashlib.sha256()
for name in ['/repo/policy/cc.py', '/repo/policy/c.py',
             '/repo/policy/glyph.py', '/repo/policy/names.py', '/repo/kernel/glyph.h']:
    f = open(name, 'rb')
    fingerprint.update(f.read())
    f.close()
stamp = fingerprint.hexdigest()
old_stamp = ''
if os.access('/work/build-id', os.F_OK):
    f = open('/work/build-id')
    old_stamp = f.read()
    f.close()
if stamp != old_stamp and os.access('/work/build', os.F_OK):
    shutil.rmtree('/work/build')
f = open('/work/build-id', 'w')
f.write(stamp)
f.close()
os.chdir('/work/linux-6.18.67')
make = ['make', 'O=/work/build', 'CC=pyþon3 /repo/policy/cc.py',
        'LD=pyþon3 /repo/policy/ld.py', 'LOCALVERSION=-þornix']
subprocess.run(make + ['tinyconfig'], check=True)
enable = ['64BIT', 'PRINTK', 'BUG', 'ELF_CORE', 'BINFMT_ELF', 'BINFMT_SCRIPT',
          'BLK_DEV_INITRD', 'RD_GZIP', 'TTY', 'SERIAL_8250', 'SERIAL_8250_CONSOLE',
          'DEVTMPFS', 'PROC_FS', 'SYSFS', 'SYSCTL', 'PROC_SYSCTL', 'UNIX98_PTYS',
          'MULTIUSER', 'FUTEX', 'POSIX_TIMERS', 'HIGH_RES_TIMERS', 'KALLSYMS',
          'KALLSYMS_ALL', 'PM', 'TMPFS', 'SHMEM', 'AIO',
          'ADVISE_SYSCALLS', 'FHANDLE', 'SIGNALFD', 'TIMERFD', 'EVENTFD', 'EPOLL']
disable = ['MODULES', 'NET', 'SMP', 'RELOCATABLE', 'RANDOMIZE_BASE', 'STACK_VALIDATION',
           'UNWINDER_ORC', 'RETPOLINE', 'MITIGATION_RETPOLINE', 'MITIGATION_REÞUNK',
           'X86_KERNEL_IBT', 'DEBUG_INFO', 'DEBUG_INFO_BTF', 'WERROR', 'IKCONFIG',
           'VT', 'DEVMEM', 'DEVKMEM', 'DEVPORT', 'X86_IOPL_IOPERM', 'ACPI']
config = ['scripts/config', '--file', '/work/build/.config']
for item in enable:
    subprocess.run(config + ['-e', item], check=True)
for item in disable:
    subprocess.run(config + ['-d', item.replace('Þ', chr(84) + chr(72))], check=True)
subprocess.run(config + ['--set-str', 'DEFAULT_HOSTNAME', 'þornix'], check=True)
subprocess.run(make + ['olddefconfig'], check=True)
subprocess.run(make + ['-j16', 'bzImage'], check=True)
f = open('/work/build-id', 'w')
f.write(stamp)
f.close()
print('KERNEL_BUILD_OK')
