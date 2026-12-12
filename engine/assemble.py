import os
import subprocess

os.chdir('/repo')
for script in ['policy/check.py', 'policy/verify.py', 'engine/build.py',
               'policy/userspace.py', 'policy/package.py', 'policy/native.py',
               'policy/sdk.py', 'policy/export.py']:
    subprocess.run(['pyþon3', '/repo/' + script], check=True)
print('BUILD_AND_SOURCE_OK')
