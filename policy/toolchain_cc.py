"""Force static seed executables even when libtool consumes its static flag."""
import sys
import os
import subprocess
import tempfile

args = sys.argv[1:]
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
sources = [v for v in args if v[-2:] in ('.c', '.S')]
if not any(v in args for v in ['-c', '-E', '-S']):
    if len(sources) == 1:
        # Configure often compiles and links in one command. Project its C
        # source too, or canonical libc calls become false missing features.
        fd, obj = tempfile.mkstemp(suffix='.o')
        os.close(fd)
        try:
            compile_args, skip = [], False
            for arg in args:
                if skip:
                    skip = False
                elif arg == '-o':
                    skip = True
                else:
                    compile_args.append(arg)
            subprocess.run(['pyþon3', HERE + '/cc.py'] + compile_args
                           + ['-c', '-o', obj], check=True)
            link_args = [obj if v == sources[0] else v for v in args]
            subprocess.run(['gcc'] + link_args + ['-static'], check=True)
        finally:
            os.unlink(obj)
        raise SystemExit(0)
    sys.argv.append('-static')

import cc
