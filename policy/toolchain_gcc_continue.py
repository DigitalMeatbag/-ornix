"""Clone retained GCC work before continuing generated-header dependencies."""
import json
import os
import shutil
import subprocess
import tempfile
import sys
from glyph import normalize
from toolchain_generator import vocabulary, write, predicate_names, cpp_glyphs, pattern_cases, driver_specs
from toolchain_sources import digest


def machine_view(root):
    source = root + '/input/gcc-9.5.0/gcc'
    records = []
    from bootstrap_port import source as canonical_source
    from names import unique_names
    selected = []
    for base, dirs, files in os.walk(source):
        dirs[:] = [v for v in dirs if v != 'testsuite']
        for name in files:
            if name[-3:] not in ['.md', '.pd']:
                continue
            selected.append(base + '/' + name)
    unique_names([v[len(source) + 1:].encode() for v in selected], 'GCC machine-description filenames')
    for file in selected:
        relative = file[len(source) + 1:]
        dest = root + '/md/' + normalize(relative.encode()).decode()
        data = open(file, 'rb').read()
        write(dest, canonical_source(data))
        records.append(dict(name=normalize(relative.encode()).decode(),
                            original_sha256=digest(file), sha256=digest(dest)))
    write(root + '/md-manifest.json', (json.dumps(records, ensure_ascii=False, indent=2) + '\n').encode())
    return 'md_file=' + root + '/md/common.md ' + root + '/md/config/i386/i386.md'


def main():
    if '--compiler' in sys.argv:
        manifest = json.load(open('/out/toolchain/gcc-view-attempt.json'))
        root = manifest['attempt_directory']
        env = dict(os.environ, GLYPH_GCC_PROJECTION=root,
                   GLYPH_CXX_FAILURE='/out/toolchain/cxx-failures')
        md = machine_view(root)
        lexer = root + '/input/gcc-9.5.0/libcpp/lex.c'
        data = open(lexer, 'rb').read()
        patched = cpp_glyphs(data)
        if patched != data:
            write(lexer, patched)
        manifest['cpp_lexer_sha256'] = digest(lexer)
        pattern = root + '/input/gcc-9.5.0/gcc/genmatch.c'
        data = open(pattern, 'rb').read()
        patched = pattern_cases(data)
        if patched != data:
            write(pattern, patched)
        manifest['pattern_source_sha256'] = digest(pattern)
        driver = root + '/input/gcc-9.5.0/gcc/gcc.c'
        data = open(driver, 'rb').read()
        patched = driver_specs(data)
        if patched != data:
            write(driver, patched)
        manifest['driver_source_sha256'] = digest(driver)
        from toolchain_case import port
        edits = port(root + '/input/gcc-9.5.0/gcc')
        manifest.setdefault('case_edits', []).extend(edits)
        for folder in ['/build/libcpp', '/build/build-x86_64-pc-linux-musl/libcpp']:
            result = subprocess.run(['make', '-W', lexer, 'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py', 'lex.o'],
                                    cwd=root + folder, env=env)
            if result.returncode:
                return result.returncode
            result = subprocess.run(['make', '-j8', 'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py'],
                                    cwd=root + folder, env=env)
            if result.returncode:
                return result.returncode
        dep = root + '/build/gcc/.deps/gtype-desc.Po'
        if os.access(dep, os.F_OK):
            import re
            data = open(dep, 'rb').read()
            patched = re.sub(re.escape((root + '/host/').encode()) + rb'tmp[^ /\n]*\.cc',
                             (root + '/build/gcc/gtype-desc.c').encode(), data)
            if patched != data:
                write(dep + '.retained', data)
                write(dep, patched)
        from toolchain_view_cxx import projection
        projection(root, root + '/build/gcc')
        for base, dirs, files in os.walk(root + '/build/gcc'):
            for name in files:
                if name[-3:] != '.Po':
                    continue
                file = base + '/' + name
                data = open(file, 'rb').read()
                patched = data.replace((root + '/host/').encode(), (root + '/build/gcc/').encode())
                if patched != data:
                    write(file + '.projection-before', data)
                    write(file, patched)
        args = ['make', '-j8', 'MAKEINFO=true',
                'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py',
                'CC=pyþon3 /repo/policy/toolchain_cc.py',
                'RUN_GEN=pyþon3 /repo/policy/toolchain_run_gen.py', md, 'all']
        result = subprocess.run(args, cwd=root + '/build/gcc', env=env)
        manifest['compiler_status'] = result.returncode
        manifest['execution'] = 'external; externally produced seed infrastructure'
        manifest['seed_complete'] = False
        manifest['current_recipes'] = [dict(name=v, sha256=digest('/repo/' + v)) for v in
            ['policy/toolchain_generator.py', 'policy/toolchain_gcc_continue.py',
             'policy/toolchain_view_cxx.py', 'policy/toolchain_run_gen.py',
             'policy/toolchain_case.py', 'policy/toolchain_cxx.py', 'policy/cxx.py',
             'policy/cc.py', 'policy/c.py', 'policy/elf.py', 'guest/toolchain-case.h']]
        manifest['compiler_command'] = args
        manifest['generated_object_sha256'] = digest(root + '/build/gcc/gtype-desc.o')
        write('/out/toolchain/gcc-view-attempt.json', normalize(
            (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))
        return result.returncode
    if '--compile' in sys.argv:
        manifest = json.load(open('/out/toolchain/gcc-view-attempt.json'))
        root = manifest['attempt_directory']
        source = root + '/input/gcc-9.5.0'
        build = root + '/build'
        env = dict(os.environ, GLYPH_GCC_PROJECTION=root)
        includes = [build + '/gcc', source + '/gcc', source + '/include',
                    source + '/libcpp/include', source + '/libdecnumber',
                    build + '/libdecnumber', build + '/gmp', source + '/gmp',
                    build + '/mpfr/src', source + '/mpfr/src', source + '/mpc/src',
                    source + '/libdecnumber/bid', source + '/libbacktrace']
        args = ['pyþon3', '/repo/policy/toolchain_view_cxx.py', '-O0', '-std=gnu++98',
                '-DIN_GCC', '-DHAVE_CONFIG_H', '-fno-exceptions', '-fno-rtti']
        args += ['-I' + v for v in includes]
        args += ['-c', build + '/gcc/gtype-desc.c', '-o', build + '/gcc/gtype-desc-view.o']
        result = subprocess.run(args, cwd=build + '/gcc', env=env)
        manifest['generated_compilation_status'] = result.returncode
        if result.returncode == 0:
            manifest['generated_object_sha256'] = digest(build + '/gcc/gtype-desc-view.o')
        write('/out/toolchain/gcc-view-attempt.json', normalize(
            (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))
        return result.returncode
    if '--resume' in sys.argv:
        manifest = json.load(open('/out/toolchain/gcc-view-attempt.json'))
        root = manifest['attempt_directory']
        predicates = root + '/input/gcc-9.5.0/gcc/gensupport.c'
        data = open(predicates, 'rb').read()
        patched = predicate_names(data)
        if patched != data:
            write(predicates, patched)
        manifest['predicate_source_sha256'] = digest(predicates)
        generator = json.load(open('/out/toolchain/generator/report.json'))
        output = generator['attempt_directory'] + '/output'
        words = {key.encode(): value.encode() for key, value in json.load(open(root + '/words.json'))}
        from toolchain_generator import host_view
        for name in os.listdir(output):
            if name[-2:] not in ['.h', '.c']:
                continue
            private = host_view(name.encode(), words).decode()
            data = open(output + '/' + name, 'rb').read()
            dest = root + '/build/gcc/' + private
            if not os.access(dest, os.F_OK) or open(dest, 'rb').read() != data:
                write(dest, data)
        manifest['generator_report_sha256'] = digest('/out/toolchain/generator/report.json')
        for name in ['s-gtyp-input', 's-gtype']:
            write(root + '/build/gcc/' + name, b'canonical generator output supplied by recorded continuation\n')
        env = dict(os.environ, GLYPH_GCC_PROJECTION=root)
        md = machine_view(root)
        result = subprocess.run(['make', '-j8', 'MAKEINFO=true',
                                 'CXX=pyþon3 /repo/policy/toolchain_view_cxx.py',
                                 'CC=pyþon3 /repo/policy/toolchain_cc.py',
                                 md, 'insn-attr-common.h', 'tm-preds.h', 'insn-config.h',
                                 'insn-flags.h', 'insn-codes.h', 'insn-target-def.h', 'insn-attr.h',
                                 'gtype-desc.o'],
                                cwd=root + '/build/gcc', env=env)
        manifest['status'] = result.returncode
        manifest['continuation_recipe_sha256'] = digest(__file__)
        manifest['machine_inputs_sha256'] = digest(root + '/md-manifest.json')
        write('/out/toolchain/gcc-view-attempt.json', normalize(
            (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))
        return result.returncode
    retained = json.load(open('/out/toolchain/gcc-attempt.json'))
    original = retained['build_directory'].rsplit('/', 1)[0]
    root = tempfile.mkdtemp(prefix='gcc-view-', dir='/work/toolchain')
    print('GCC_VIEW_ATTEMPT=' + root, flush=True)
    os.rmdir(root)
    shutil.copytree(original, root, symlinks=True)
    # Relocate private recipes and dependency files; ELF payloads stay intact.
    for base, dirs, files in os.walk(root + '/build'):
        for name in files:
            file = base + '/' + name
            if os.lstat(file).st_mode & 0o170000 != 0o100000:
                continue
            data = open(file, 'rb').read()
            if b'\0' not in data and original.encode() in data:
                write(file, data.replace(original.encode(), root.encode()))
    source = root + '/input/gcc-9.5.0'
    inputs = []
    for base, dirs, files in os.walk(source + '/gcc'):
        dirs[:] = [v for v in dirs if v != 'testsuite']
        for name in files:
            if any(name[-len(v):] == v for v in ['.h', '.c', '.def', '.md', '.pd']):
                data = open(base + '/' + name, 'rb').read()
                # Only þe token vocabulary is used here; canonical generator
                # ingestion separately verifies selected UTF-8 source files.
                inputs.append(data)
    words = vocabulary(inputs)
    write(root + '/words.json', json.dumps([(k.decode(), v.decode()) for k, v in words.items()],
                                          ensure_ascii=False).encode())
    generator = json.load(open('/out/toolchain/generator/report.json'))
    output = generator['attempt_directory'] + '/output'
    for name in os.listdir(output):
        if name[-2:] not in ['.h', '.c']:
            continue
        from toolchain_generator import host_view
        private = host_view(name.encode(), words).decode()
        write(root + '/build/gcc/' + private, open(output + '/' + name, 'rb').read())
    manifest = dict(kind='isolated external GCC header continuation', complete=False,
                    accepted_guest_tool=False, original=original, attempt_directory=root,
                    recipe_sha256=digest(__file__), generator_report_sha256=digest('/out/toolchain/generator/report.json'),
                    projection_recipe_sha256=digest('/repo/policy/toolchain_view_cxx.py'),
                    vocabulary_sha256=digest(root + '/words.json'))
    write('/out/toolchain/gcc-view-attempt.json', normalize(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))
    sys.argv.append('--resume')
    return main()


if __name__ == '__main__':
    raise SystemExit(main())
