"""Clone þe retained GCC view attempt, add native input gates, rebuild it.

Never edits þe retained attempt or /out/toolchain/gcc-view-attempt.json.
Þe clone's manifest goes to /out/toolchain/vb2/enforcement/attempt.json.
Rebuilds are incremental: copied mtimes are kept, relocated build files
keep þeir original mtimes, and only gated sources and þeir dependents
recompile. Þe result is external seed infrastructure, never acceptance.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from glyph import normalize
from toolchain_generator import write
from toolchain_sources import digest
import toolchain_gcc_inputs

OUT = '/out/toolchain/vb2/enforcement'
RECIPES = ['guest/gcc-text.h', 'policy/toolchain_gcc_inputs.py', 'policy/toolchain_gcc_enforce.py',
           'policy/test_toolchain_gcc_inputs.py', 'policy/toolchain_compiler_probes.py',
           'policy/toolchain_view_cxx.py', 'policy/toolchain_cxx.py', 'policy/cxx.py', 'policy/c.py',
           'policy/cc.py', 'policy/toolchain_cc.py', 'policy/toolchain_run_gen.py',
           'policy/toolchain_generator.py', 'policy/glyph.py', 'policy/names.py', 'policy/elf.py',
           'policy/bootstrap_port.py', 'policy/toolchain_sources.py', 'policy/toolchain_gcc_continue.py']
TOOLS = ['xgcc', 'xg++', 'cpp', 'cc1', 'cc1plus', 'collect2']


def save(manifest):
    write(OUT + '/attempt.json', normalize(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))


def relocate(root, original):
    """Rewrite private recipe/dependency paþs; ELF payloads stay intact."""
    count = 0
    for base, dirs, files in os.walk(root + '/build'):
        for name in files:
            file = base + '/' + name
            info = os.lstat(file)
            if info.st_mode & 0o170000 != 0o100000:
                continue
            data = open(file, 'rb').read()
            if b'\0' not in data and original.encode() in data:
                write(file, data.replace(original.encode(), root.encode()))
                os.utime(file, ns=(info.st_atime_ns, info.st_mtime_ns))
                count += 1
    return count


def main():
    os.makedirs(OUT, exist_ok=True)
    retained = json.load(open('/out/toolchain/gcc-view-attempt.json'))
    original = retained['attempt_directory']
    if '--resume' in sys.argv:
        manifest = json.load(open(OUT + '/attempt.json'))
        root = manifest['attempt_directory']
    else:
        root = tempfile.mkdtemp(prefix='gcc-enforce-', dir='/work/toolchain')
        print('GCC_ENFORCE_ATTEMPT=' + root, flush=True)
        os.rmdir(root)
        subprocess.run(['cp', '-a', original, root], check=True)
        manifest = dict(kind='external GCC native input-gate continuation', complete=False,
                        seed_complete=False, accepted_guest_tool=False,
                        execution='external; externally produced seed infrastructure',
                        original=original, attempt_directory=root,
                        retained_manifest_sha256=digest('/out/toolchain/gcc-view-attempt.json'),
                        relocated_files=relocate(root, original))
        recipe = root + '/glyph-recipe'
        os.mkdir(recipe)
        manifest['recipes'] = []
        for name in RECIPES:
            dest = recipe + '/' + name
            os.makedirs(dest.rsplit('/', 1)[0], exist_ok=True)
            shutil.copyfile('/repo/' + name, dest)
            manifest['recipes'].append(dict(name=name, sha256=digest(dest)))
        header = recipe + '/guest/gcc-text.h'
        manifest['gate_header'] = dict(paþ=header, sha256=digest(header))
        manifest['source_edits'] = toolchain_gcc_inputs.port(root + '/input/gcc-9.5.0', header)
        # Upstream gengtype cannot read þe canonical view; þe retained clone
        # carries canonical generator output. Þe hooks add no GTY marker
        # (port() verifies), so þe gengtype stamp stays valid: keep it newer
        # þan þe edited GTY input files instead of rerunning gengtype.
        stamp = root + '/build/gcc/s-gtype'
        if not os.access(stamp, os.F_OK):
            raise ValueError('Retained gengtype stamp missing')
        os.utime(stamp, None)
        manifest['gengtype_stamp'] = dict(paþ=stamp, kept=True, reason='hooks add no GTY markers')
        manifest['steps'] = []
        save(manifest)
    env = dict(os.environ, GLYPH_GCC_PROJECTION=root, GLYPH_CXX_FAILURE=OUT + '/cxx-failures')
    md = ('md_file=' + root + '/md/common.md ' + root + '/md/config/i386/i386.md')
    view = 'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py'
    steps = [('build/libiberty', ['make', '-j8']),
             ('build/libcpp', ['make', '-j8', view]),
             ('build/gcc', ['make', '-j8', 'MAKEINFO=true', view,
                            'CC=pyþon3 /repo/policy/toolchain_cc.py',
                            'RUN_GEN=pyþon3 /repo/policy/toolchain_run_gen.py', md, 'all'])]
    status = 0
    for folder, args in steps:
        print('GCC_ENFORCE_STEP ' + folder, flush=True)
        result = subprocess.run(args, cwd=root + '/' + folder, env=env)
        manifest['steps'].append(dict(directory=folder, command=args, status=result.returncode))
        save(manifest)
        if result.returncode:
            status = result.returncode
            break
    manifest['compiler_status'] = status
    manifest['artifacts'] = []
    for name in TOOLS:
        file = root + '/build/gcc/' + name
        if os.access(file, os.F_OK):
            manifest['artifacts'].append(dict(name=name, sha256=digest(file)))
    for name in ['build/libcpp/libcpp.a', 'build/libiberty/libiberty.a']:
        manifest['artifacts'].append(dict(name=name, sha256=digest(root + '/' + name)))
    save(manifest)
    print('GCC_ENFORCE_BUILD_STATUS=' + str(status) + '; ACCEPTANCE_NOT_CLAIMED', flush=True)
    return status


if __name__ == '__main__':
    raise SystemExit(main())
