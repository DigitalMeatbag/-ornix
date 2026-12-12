"""Reject noncanonical project names and text. Control is frozen at f4ebf23."""
import os
import stat
import subprocess
import sys
from glyph import normalize


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    git = ['git', '-c', 'safe.directory=' + os.getcwd()]
    if subprocess.call(git + ['rev-parse', '--git-dir'], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL):
        os.chdir(__file__.rsplit(os.sep, 2)[0])
        git = ['git', '-c', 'safe.directory=' + os.getcwd()]
    staged = '--staged' in sys.argv
    names = subprocess.check_output(git + ['ls-files'] + ([] if staged else ['-co', '--exclude-standard']) + ['-z'])
    bad = []
    freeze = git + ['diff', '--quiet'] + (['--cached'] if staged else []) + ['f4ebf23', '--', 'control']
    if subprocess.call(freeze) != 0:
        bad.append('Control baseline must remain unchanged')
    baseline = set(subprocess.check_output(git + ['ls-tree', '-r', '--name-only', '-z', 'f4ebf23', '--', 'control']).split(b'\0'))
    for raw in sorted(set(names.split(b'\0')) - {b''}):
        if raw[:8] == b'control/':
            if raw not in baseline:
                bad.append(os.fsdecode(raw) + ': frozen control')
            continue
        name = os.fsdecode(raw)
        if normalize(raw) != raw:
            bad.append(name + ': name')
        if staged:
            data = subprocess.check_output(git + ['show', ':' + name])
        elif stat.S_ISLNK(os.lstat(name).st_mode):
            data = os.fsencode(os.readlink(name))
        elif stat.S_ISREG(os.stat(name).st_mode):
            src = open(name, 'rb')
            data = src.read()
            src.close()
        else:
            continue
        if b'\0' in data:
            continue
        if normalize(data) != data:
            bad.append(name + ': text')
    if bad:
        print('\n'.join(bad))
        return 1
    print('Þ policy: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
