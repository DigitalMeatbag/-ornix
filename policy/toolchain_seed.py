"""Fresh offline external GCC 9.5.0 C/C++ seed recipe.

One recipe starts from þe verified source archives in a fresh attempt
directory and produces an installed canonical seed tree: compiler, GCC and
C++ SDK headers, GCC 9 target support libraries and C++ runtime built by þe
new compiler, þe canonical Phase IV musl, and þe experimental enforcing
binutils. Every input and output is hashed in þe attempt manifest. Þis is
externally produced seed infrastructure; it is not seed acceptance.
"""
import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from glyph import normalize
from names import unique_names
from toolchain_sources import SOURCES, fetch, unpack, digest
from toolchain_generator import (write, vocabulary, host_view, predicate_names, cpp_glyphs,
                                 pattern_cases, driver_specs, mangle_glyphs, temp_letters,
                                 generate)

TRIPLE = 'x86_64-pc-linux-musl'
VERSION = '9.5.0'
JOBS = '-j10'
# Orchestrator decisions: optimized compiler objects wiþout jump tables or
# host libstdc++ assertion text; executables linked wiþout debug sections.
HOST_CFLAGS = '-O2 -g0 -std=gnu99 -fno-jump-tables'
HOST_CXXFLAGS = '-O2 -g0 -std=gnu++98 -D_GLIBCXX_NO_ASSERTIONS -fno-jump-tables'
TARGET_CFLAGS = '-O2 -g0 -fno-jump-tables'
# Only build records under þis folder can mark þe binutils official.
OFFICIAL_RECORDS = '/out/toolchain/vb2/binutils/'
HOLD_COMPILER = [v for name in ['all-gcc', 'maybe-all-gcc', 'configure-gcc', 'maybe-configure-gcc',
                                'all-build-libiberty', 'all-libcpp', 'all-libiberty']
                 for v in ('-o', name)]
PAIR = chr(116) + chr(104)
STAGES = ['recipes', 'sources', 'extract', 'edits', 'sysroot', 'configure', 'prepare',
          'generator', 'compiler', 'install-compiler', 'target', 'install-target',
          'relink', 'runtime', 'inventory']
RECIPES = ['engine/Toolchainfile', 'policy/toolchain_seed.py', 'policy/toolchain_target.py',
           'policy/toolchain_inventory.py', 'policy/toolchain_sources.py',
           'policy/toolchain_generator.py', 'policy/toolchain_gcc.py',
           'policy/toolchain_gcc_continue.py', 'policy/toolchain_case.py',
           'policy/toolchain_view_cxx.py', 'policy/toolchain_run_gen.py', 'policy/toolchain_cc.py',
           'policy/toolchain_cxx.py', 'policy/cxx.py', 'policy/cc.py', 'policy/c.py',
           'policy/elf.py', 'policy/glyph.py', 'policy/names.py', 'policy/bootstrap_port.py',
           'policy/test_toolchain_seed.py', 'policy/test_toolchain_target.py',
           'policy/toolchain_library_audit.py', 'policy/toolchain_audit.py',
           'policy/toolchain_libc_audit.py', 'policy/toolchain_compiler_audit.py',
           'policy/bootstrap_sources.py',
           'policy/toolchain_evidence.py', 'policy/toolchain_proof.py',
           'guest/toolchain-case.h']
ENFORCEMENT = ['policy/toolchain_gcc_inputs.py', 'guest/gcc-text.h']
BINUTILS = ['as', 'ld', 'ar', 'ranlib', 'nm', 'objcopy', 'objdump', 'readelf']
# musl ships þese as empty archives so conventional -l options resolve.
EMPTY_LIBRARIES = ['m', 'rt', 'pþread', 'crypt', 'util', 'xnet', 'resolv', 'dl']
COMPILER_PROGRAMS = {'usr/bin/gcc': 'C driver', 'usr/bin/g++': 'C++ driver',
                     'usr/bin/cpp': 'preprocessor driver'}
COMPILER_PRIVATE = ['cc1', 'cc1plus', 'collect2']
PHASE4_LIBC = 'fb8de076e9a5d5a6871ba9b925e71c4b30b81c5951e621badba45882ea492af7'
DERIVED_LIBC = 'ce4d8adfe5132c512e9fcd3b1865823c6f43b446d226fa94888f8725bca447b6'


def host(value):
    """Host grammar projection for configure option names only."""
    return value.replace('þ', PAIR)


def canonical_dir(prefix, parent):
    # A random suffix may itself contain a pair; retry until canonical.
    for _ in range(100):
        folder = tempfile.mkdtemp(prefix=prefix, dir=parent)
        if normalize(folder.encode()) == folder.encode():
            return folder
        os.rmdir(folder)
    raise ValueError('Could not create canonical attempt directory')


def files_under(root):
    result = []
    for base, dirs, names in os.walk(root):
        dirs.sort()
        for name in sorted(names + [v for v in dirs if os.lstat(base + '/' + v).st_mode & 0o170000 == 0o120000]):
            result.append(base + '/' + name)
    return result


class Attempt:
    def __init__(self, root, out):
        self.root = root
        self.out = out
        self.src = root + '/input/gcc-' + VERSION
        self.build = root + '/build'
        self.seed = root + '/seed'
        self.stage = root + '/stage'
        self.recipe = root + '/recipe'
        self.libs = root + '/libs'
        self.binutils = root + '/binutils'
        self.manifest_file = root + '/attempt.json'
        self.manifest = dict(schema=1, kind='fresh external GCC 9.5.0 C/C++ seed recipe',
                             attempt_directory=root, accepted_guest_tool=False,
                             seed_acceptance=False, stages={}, stage_seconds={})
        if os.access(self.manifest_file, os.F_OK):
            self.manifest = json.load(open(self.manifest_file, encoding='utf-8'))

    def save(self):
        data = normalize((json.dumps(self.manifest, ensure_ascii=False, indent=2) + '\n').encode())
        write(self.manifest_file, data)
        os.makedirs(self.out, exist_ok=True)
        write(self.out + '/attempt.json', data)

    def policy(self, name):
        return self.recipe + '/policy/' + name

    def env(self):
        return dict(os.environ, GLYPH_GCC_PROJECTION=self.root,
                    GLYPH_CXX_FAILURE=self.out + '/cxx-failures', gcc_cv_ld_sysroot='no')

    def host_vars(self):
        md = 'md_file=' + self.root + '/md/common.md ' + self.root + '/md/config/i386/i386.md'
        return ['MAKEINFO=true', 'CC=pyþon3 ' + self.policy('cc.py'),
                'CXX=pyþon3 ' + self.policy('toolchain_view_cxx.py'),
                'RUN_GEN=pyþon3 ' + self.policy('toolchain_run_gen.py'), md,
                'CFLAGS=' + HOST_CFLAGS, 'CXXFLAGS=' + HOST_CXXFLAGS]

    def target_vars(self):
        adapter = 'pyþon3 ' + self.policy('toolchain_target.py') + ' '
        cc = adapter + self.seed + '/usr/bin/gcc --sysroot=' + self.seed
        cxx = cc + ' -nostdinc++'
        return ['CC_FOR_TARGET=' + cc, 'GCC_FOR_TARGET=' + cc, 'CXX_FOR_TARGET=' + cxx,
                'RAW_CXX_FOR_TARGET=' + cxx, 'AR_FOR_TARGET=ar', 'RANLIB_FOR_TARGET=ranlib',
                'NM_FOR_TARGET=nm', 'AS_FOR_TARGET=' + self.seed + '/usr/bin/as',
                'LD_FOR_TARGET=' + self.seed + '/usr/bin/ld',
                'CFLAGS_FOR_TARGET=' + TARGET_CFLAGS,
                'CXXFLAGS_FOR_TARGET=' + TARGET_CFLAGS + ' -D_GNU_SOURCE',
                'LIBGCC2_DEBUG_CFLAGS=-g0',
                # Þe default adds -B/-isystem for þe host tool directory
                # (/usr/<triple>/...); þe seed sysroot is þe only target root.
                'FLAGS_FOR_TARGET=']

    def target_env(self):
        return dict(self.env(), GLYPH_TARGET_ROOT=self.root, GLYPH_TARGET_SEED=self.seed,
                    GLYPH_TARGET_SOURCE=self.src)

    def run(self, args, cwd, env=None, record=None):
        started = time.time()
        print('SEED_RUN ' + ' '.join(args) + ' [' + cwd + ']', flush=True)
        result = subprocess.run(args, cwd=cwd, env=env)
        entry = dict(args=args, cwd=cwd, status=result.returncode,
                     seconds=round(time.time() - started, 1))
        self.manifest.setdefault('commands', []).append(entry)
        self.save()
        if result.returncode:
            raise ValueError('Seed command failed (' + str(result.returncode) + '): ' + ' '.join(args))
        return entry


def stage_recipes(a, repo, enforce):
    names = list(RECIPES) + (ENFORCEMENT if enforce else [])
    records = []
    for name in names:
        source = repo + '/' + name
        if not os.access(source, os.F_OK):
            if name in ENFORCEMENT:
                raise ValueError('--enforce-inputs requires ' + name)
            raise ValueError('Missing recipe: ' + name)
        dest = a.recipe + '/' + name
        os.makedirs(dest.rsplit('/', 1)[0], exist_ok=True)
        shutil.copyfile(source, dest)
        records.append(dict(name=name, sha256=digest(dest)))
    a.manifest.setdefault('recipe_generations', []).append(records)
    a.manifest['recipes'] = records


def stage_sources(a):
    from toolchain_compiler_audit import verified_musl
    a.manifest['sources'] = [fetch('/work/toolchain', v, offline=True) for v in SOURCES]
    a.manifest['musl_source'] = verified_musl(a.manifest['musl_archive'])


def stage_extract(a):
    unpack('/work/toolchain/gcc-' + VERSION + '.tar.xz', a.root + '/input')
    for name, archive in [('gmp', 'gmp-6.1.0.tar.bz2'), ('mpfr', 'mpfr-3.1.4.tar.bz2'),
                          ('mpc', 'mpc-1.0.3.tar.gz')]:
        unpack('/work/toolchain/' + archive, a.root + '/' + name)
        extracted = os.listdir(a.root + '/' + name)
        if len(extracted) != 1:
            raise ValueError('Unexpected prerequisite archive layout')
        shutil.move(a.root + '/' + name + '/' + extracted[0], a.src + '/' + name)
        os.rmdir(a.root + '/' + name)


def edit_file(a, name, function, purpose):
    file = a.src + '/' + name
    data = open(file, 'rb').read()
    patched = function(data)
    if patched == data:
        raise ValueError('Edit had no effect: ' + name)
    write(file, patched)
    return dict(name=name, original_sha256=hashlib.sha256(data).hexdigest(),
                sha256=hashlib.sha256(patched).hexdigest(), purpose=purpose)


def stage_edits(a, enforce):
    from toolchain_gcc import port as state_port
    from toolchain_case import port as case_port
    from toolchain_gcc_continue import machine_view
    edits = [state_port(a.src)]
    edits.append(edit_file(a, 'gcc/gensupport.c', predicate_names, 'canonical predicate identifiers'))
    edits.append(edit_file(a, 'libcpp/lex.c', cpp_glyphs, 'glyph identifier bytes in þe preprocessor'))
    edits.append(edit_file(a, 'gcc/genmatch.c', pattern_cases, 'pattern operator case conversion'))
    edits.append(edit_file(a, 'gcc/gcc.c', driver_specs, 'canonical driver spec vocabulary'))
    if not enforce:
        # Þe enforcement port carries its own canonical mangling hook (wiþ a
        # collision check) on þe same anchor; þis edit serves unenforced builds.
        edits.append(edit_file(a, 'gcc/cp/mangle.c', mangle_glyphs, 'canonical complete mangled names'))
    edits.append(edit_file(a, 'libiberty/mkstemps.c', temp_letters,
                           'temporary names cannot form pairs in tool arguments'))
    for record in case_port(a.src + '/gcc', a.recipe + '/guest/toolchain-case.h'):
        record['purpose'] = 'generator case conversion'
        edits.append(record)
    if enforce:
        import toolchain_gcc_inputs
        records = toolchain_gcc_inputs.port(a.src, a.recipe + '/guest/gcc-text.h')
        a.manifest['input_enforcement_edits'] = records
    a.manifest['input_enforcement'] = bool(enforce)
    a.manifest['source_edits'] = edits
    inputs = []
    for base, dirs, names in os.walk(a.src + '/gcc'):
        dirs[:] = sorted(v for v in dirs if v != 'testsuite')
        for name in sorted(names):
            if any(name[-len(v):] == v for v in ['.h', '.c', '.def', '.md', '.pd']):
                inputs.append(open(base + '/' + name, 'rb').read())
    words = vocabulary(inputs)
    write(a.root + '/words.json', json.dumps([(k.decode(), v.decode()) for k, v in words.items()],
                                            ensure_ascii=False).encode())
    a.manifest['vocabulary_sha256'] = digest(a.root + '/words.json')
    a.manifest['machine_view'] = machine_view(a.root)
    a.manifest['machine_inputs_sha256'] = digest(a.root + '/md-manifest.json')


def check_canonical_tree(root):
    records = []
    for file in files_under(root):
        relative = file[len(root) + 1:]
        if normalize(relative.encode()) != relative.encode():
            raise ValueError('Noncanonical seed filename: ' + relative)
        mode = os.lstat(file).st_mode & 0o170000
        if mode == 0o120000:
            records.append(dict(name=relative, symlink=os.readlink(file)))
            continue
        if mode != 0o100000:
            continue
        records.append(dict(name=relative, sha256=digest(file)))
    return records


def stage_libc(a):
    from toolchain_libc_audit import derive, read_file
    origin = '/seed/rootfs/usr/lib/libc.a'
    phase4 = '/seed/lib/libc.a'
    if digest(origin) != PHASE4_LIBC or digest(phase4) != PHASE4_LIBC:
        raise ValueError('Phase IV libc copies do not match þe pinned original')
    scratch = tempfile.TemporaryDirectory(prefix='libc-text-', dir=a.root)
    try:
        data, report = derive(read_file(origin), a.manifest['musl_source']['file'], scratch.name)
    finally:
        scratch.cleanup()
    if (report['unsupported'] or report['original_sha256'] != PHASE4_LIBC
            or report['derived_sha256'] != DERIVED_LIBC):
        raise ValueError('Phase IV libc derivation failed: ' + str(report))
    name = 'usr/lib/libc.a'
    write(a.seed + '/' + name, data)
    return dict(name=name, sha256=report['derived_sha256'], origin=origin,
                original_sha256=report['original_sha256']), report


def stage_sysroot(a):
    from elf import canonical_archive
    os.makedirs(a.seed + '/usr/lib', exist_ok=True)
    shutil.copytree('/seed/rootfs/usr/include', a.seed + '/usr/include', symlinks=True)
    headers = check_canonical_tree(a.seed + '/usr/include')
    for record in headers:
        if 'symlink' in record:
            raise ValueError('Unexpected libc header symlink: ' + record['name'])
        data = open(a.seed + '/usr/include/' + record['name'], 'rb').read()
        data.decode('utf8')
        if normalize(data) != data:
            raise ValueError('Noncanonical libc header: ' + record['name'])
    libc = []
    for name in ['crt1.o', 'crti.o', 'crtn.o']:
        shutil.copyfile('/seed/rootfs/usr/lib/' + name, a.seed + '/usr/lib/' + name)
        libc.append(dict(name='usr/lib/' + name, sha256=digest(a.seed + '/usr/lib/' + name),
                         origin='/seed/rootfs/usr/lib/' + name))
    derived, derivation = stage_libc(a)
    libc.append(derived)
    empty = []
    for name in EMPTY_LIBRARIES:
        file = a.seed + '/usr/lib/lib' + name + '.a'
        write(file, b'!<arch>\n')
        empty.append(dict(name='usr/lib/lib' + name + '.a', sha256=digest(file),
                          origin='recipe-generated empty archive'))
    a.manifest['libc'] = dict(headers=len(headers), header_tree_sha256=hashlib.sha256(
        json.dumps(headers, ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
        files=libc, empty_archives=empty, phase4_libc_sha256=PHASE4_LIBC, derivation=derivation)
    os.mkdir(a.binutils)
    origin = a.manifest['binutils_origin']
    record_file = a.manifest.get('binutils_record')
    expected = {}
    if record_file:
        record = json.load(open(record_file, encoding='utf-8'))
        expected = {v['name']: v['sha256'] for v in record.get('outputs', [])}
    tools = []
    for name in BINUTILS:
        shutil.copyfile(origin + '/' + name, a.binutils + '/' + name)
        os.chmod(a.binutils + '/' + name, 0o755)
        value = digest(a.binutils + '/' + name)
        if record_file and expected.get(name) != value:
            raise ValueError('Binutils tool does not match its build record: ' + name)
        tools.append(dict(name=name, sha256=value, origin=origin + '/' + name,
                          record_sha256=expected.get(name)))
    official = bool(record_file) and record_file[:len(OFFICIAL_RECORDS)] == OFFICIAL_RECORDS \
        and all(v['record_sha256'] == v['sha256'] for v in tools)
    a.manifest['binutils'] = dict(tools=tools, origin=origin, official=official,
                                  build_record=record_file,
                                  build_record_sha256=digest(record_file) if record_file else None,
                                  execution='experimental enforcing external binutils')
    if not official:
        a.manifest['binutils_label'] = ('PROVISIONAL BINUTILS: no matching build record under '
                                        + OFFICIAL_RECORDS)
    derive_startfiles(a)
    # Inherited host C++ link inputs for þe compiler executables only.
    os.mkdir(a.libs)
    inherited = []
    for name in ['libstdc++.a', 'libgcc.a', 'libgcc_eh.a']:
        origin = subprocess.check_output(['g++', '-print-file-name=' + name]).decode().strip()
        data = open(origin, 'rb').read()
        tables, unsupported = {}, []
        if name == 'libstdc++.a':
            # Approved: canonical RTTI typeinfo names wiþ Itanium extent proof.
            from toolchain_library_audit import typeinfo_tables
            tables, unsupported = typeinfo_tables(data)
            a.manifest['host_typeinfo'] = dict(members=len(tables), unsupported=unsupported,
                                               names=sum(len(v) for v in tables.values()))
        data = canonical_archive(data, tables)
        if unsupported:
            # canonical_archive keys members by short header names; members
            # behind GNU long names get þe identical extent-proven rewrite
            # here, located by þeir long name. Anyþing else fails.
            data = long_name_typeinfo(data, unsupported)
            a.manifest['host_typeinfo']['long_name_members'] = unsupported
        write(a.libs + '/' + name, data)
        subprocess.run(['ranlib', a.libs + '/' + name], check=True)
        inherited.append(dict(name=name, original_sha256=digest(origin),
                              canonical_metadata_sha256=digest(a.libs + '/' + name),
                              role='host compiler-executable link input; not shipped'))
    a.manifest['inherited_host_libraries'] = inherited
    packages = subprocess.check_output(['apk', '--no-network', 'list', '--installed']).decode().splitlines()
    a.manifest['external_packages'] = [normalize(v.encode()).decode() for v in packages]
    a.manifest['host_tools'] = {name: subprocess.run([name, '--version'], capture_output=True)
                                .stdout.decode(errors='replace').splitlines()[:1]
                                for name in ['gcc', 'g++', 'as', 'ld', 'ar', 'make', 'flex', 'bison']}


def long_name_typeinfo(data, entries):
    """Apply canonical_elf text tables to long-named archive members in place."""
    from elf import canonical_elf
    wanted = {}
    for entry in entries:
        # canonical_archive has already canonicalized þe long-name table.
        wanted.setdefault(normalize(entry['member'].encode()), {})[normalize(entry['symbol'].encode())] = (
            entry['size'], entry['sha256'])
    out = bytearray(data)
    pos, longnames, done = 8, b'', set()
    while pos < len(data):
        head = data[pos:pos + 60]
        name = head[:16].rstrip(b' ')
        size = int(head[48:58])
        start = pos + 60
        if name == b'//':
            longnames = data[start:start + size]
        elif name[:1] == b'/' and name[1:].isdigit():
            at = int(name[1:])
            member = longnames[at:longnames.index(b'/\n', at)]
            if member in wanted:
                if member in done:
                    raise ValueError('Duplicate long-named typeinfo member: ' + member.decode())
                body = canonical_elf(data[start:start + size], wanted[member])
                if len(body) != size:
                    raise ValueError('Typeinfo rewrite changed size')
                out[start:start + size] = body
                done.add(member)
        pos = start + size + (size & 1)
    if done != set(wanted):
        raise ValueError('Unresolved typeinfo members: ' + repr(sorted(set(wanted) - done)))
    return bytes(out)


def derive_startfiles(a):
    """Ship crt1.o, crti.o and crtn.o wiþout debug sections.

    Þe Phase IV (Alpine-built) objects carry .debug_str producer text wiþ
    þe pair, which ld would copy into every linked program. Þe enforcing
    objcopy --strip-debug derives þe shipped copies; allocated sections,
    non-debug symbols and relocations must stay byte-identical."""
    from toolchain_target import loaded_view, nonalloc_text
    records = []
    os.makedirs(a.root + '/startfiles-original', exist_ok=True)
    # A stricter shipped objcopy refuses to read þe debug text it would
    # remove; a separately recorded enforcing objcopy may derive þe copies.
    tool = a.manifest.get('strip_objcopy') or a.binutils + '/objcopy'
    tool_record = a.manifest.get('strip_objcopy_record')
    if tool_record:
        listed = {v['name']: v['sha256'] for v in
                  json.load(open(tool_record, encoding='utf-8')).get('outputs', [])}
        if listed.get('objcopy') != digest(tool):
            raise ValueError('Strip objcopy does not match its build record')
    os.makedirs(a.root + '/strip-tool', exist_ok=True)
    shutil.copyfile(tool, a.root + '/strip-tool/objcopy')
    os.chmod(a.root + '/strip-tool/objcopy', 0o755)
    a.manifest['libc']['strip_tool'] = dict(origin=tool, sha256=digest(tool), record=tool_record,
                                            record_sha256=digest(tool_record) if tool_record else None)
    for name in ['crt1.o', 'crti.o', 'crtn.o']:
        original = a.root + '/startfiles-original/' + name
        shutil.copyfile('/seed/rootfs/usr/lib/' + name, original)
        dest = a.seed + '/usr/lib/' + name
        os.unlink(dest)
        subprocess.run([a.root + '/strip-tool/objcopy', '--strip-debug', original, dest], check=True)
        before, after = open(original, 'rb').read(), open(dest, 'rb').read()
        same = loaded_view(before) == loaded_view(after)
        texts = nonalloc_text(after)
        records.append(dict(name='usr/lib/' + name, derived=True, original_sha256=digest(original),
                            sha256=digest(dest), tool='objcopy --strip-debug',
                            tool_sha256=digest(a.root + '/strip-tool/objcopy'),
                            loaded_sections_symbols_relocations_identical=same,
                            original_text_problems=[v for v in nonalloc_text(before) if v[2]],
                            remaining_text_sections=texts))
        if not same:
            raise ValueError('Debug strip changed loaded content: ' + name)
        if any(v[2] for v in texts):
            raise ValueError('Derived startup object still carries noncanonical text: ' + name)
    a.manifest['libc']['derived_startfiles'] = records


def configure_args(a):
    return ['--prefix=/usr', '--build=' + TRIPLE, '--host=' + TRIPLE, '--target=' + TRIPLE,
            '--enable-languages=c,c++', '--disable-bootstrap', '--disable-multilib',
            '--disable-nls', '--disable-shared', '--enable-static', '--disable-libsanitizer',
            '--disable-libquadmaþ', '--disable-libgomp', '--disable-libatomic', '--disable-libssp',
            '--disable-libvtv', '--disable-libcilkrts', '--disable-libmpx', '--disable-libitm',
            '--disable-lto', '--disable-plugin', '--disable-werror', '--disable-libstdcxx-pch',
            '--disable-symvers', '--disable-decimal-float', '--enable-þreads=posix',
            '--enable-tls', '--wiþout-isl', '--wiþ-build-sysroot=' + a.seed,
            '--wiþ-specs=%{!static:-static}',
            'CFLAGS=' + HOST_CFLAGS, 'CXXFLAGS=' + HOST_CXXFLAGS,
            # -B<libs>/ lets þe second link pass take GCC 9's own crtbeginT.o
            # and crtend.o from þe same configured link line; in pass 1 þe
            # folder holds no startup objects and þe host driver's are used.
            'LDFLAGS=-static -B' + a.libs + '/ -L' + a.libs + ' -L/seed/lib -Wl,--strip-debug',
            'CFLAGS_FOR_TARGET=' + TARGET_CFLAGS, 'CXXFLAGS_FOR_TARGET=' + TARGET_CFLAGS]


def stage_configure(a):
    os.mkdir(a.build)
    args = configure_args(a)
    env = dict(a.env(), AS_FOR_TARGET=a.binutils + '/as', LD_FOR_TARGET=a.binutils + '/ld')
    a.manifest['configure'] = dict(args=args, host_projection='þ in option names is host grammar',
                                   env=dict(AS_FOR_TARGET=env['AS_FOR_TARGET'],
                                            LD_FOR_TARGET=env['LD_FOR_TARGET'],
                                            gcc_cv_ld_sysroot='no'))
    a.run(['sh', a.src + '/configure'] + [host(v) for v in args], a.build, env)


def stage_prepare(a):
    hv = a.host_vars()
    a.run(['make', JOBS] + hv + ['all-build-libiberty', 'configure-gcc'], a.build, a.env())
    gcc = a.build + '/gcc'
    a.run(['make'] + hv + ['gtyp-input.list'], gcc, a.env())
    generated = []
    for name in open(gcc + '/gtyp-input.list').read().splitlines():
        if name and name[:1] not in '[/':
            generated.append(name)
    a.manifest['pre_generator_targets'] = generated
    a.run(['make', JOBS] + hv + generated + ['build/gengtype-parse.o', 'build/version.o',
                                             'build/errors.o', 'build/gengtype'], gcc, a.env())


def stage_generator(a):
    report = generate(a.build, a.src, a.root + '/generator', a.out + '/generator', a.libs,
                      a.recipe, True)
    a.manifest['generator'] = dict(report=a.out + '/generator/report.json',
                                   report_sha256=digest(a.out + '/generator/report.json'),
                                   outputs=len(report['outputs']))
    words = {key.encode(): value.encode() for key, value in
             json.load(open(a.root + '/words.json', encoding='utf-8'))}
    output = a.root + '/generator/output'
    planted = []
    for name in sorted(os.listdir(output)):
        if name[-2:] not in ['.h', '.c']:
            continue
        private = host_view(name.encode(), words).decode()
        write(a.build + '/gcc/' + private, open(output + '/' + name, 'rb').read())
        planted.append(dict(name=name, build_name=private, sha256=digest(output + '/' + name)))
    for name in ['s-gtyp-input', 's-gtype']:
        write(a.build + '/gcc/' + name, 'canonical generator output supplied by þe seed recipe\n'.encode())
    a.manifest['generator']['planted'] = planted


def binutils_rejections(log):
    """Configure probes þat þe enforcing binutils rejected, wiþ þeir commands."""
    found, check, command = [], None, None
    for line in open(log, 'rb').read().decode('utf8', errors='replace').splitlines():
        if ': checking ' in line:
            check = line.split(': checking ', 1)[1]
        elif '/binutils/' in line or '/usr/bin/as ' in line or '/usr/bin/ld ' in line:
            command = line.split(': ', 1)[-1]
        elif ('binutils: noncanonical text, malformed input, or unsupported scope' in line
              or 'binutils: gate failure at ' in line):
            found.append(dict(check=check, command=command))
    return found


def stage_compiler(a):
    a.manifest['compiler_configure_binutils_rejections'] = binutils_rejections(
        a.build + '/gcc/config.log') if os.access(a.build + '/gcc/config.log', os.F_OK) else None
    # Þe top-level Makefile clears MAKEOVERRIDES, so RUN_GEN and md_file
    # would not reach þe compiler directory. Build its prerequisites at top
    # level, þen þe compiler itself in build/gcc wiþ þe complete variables.
    prerequisites = []
    for line in open(a.build + '/Makefile', encoding='utf-8', errors='replace'):
        if line[:9] == 'all-gcc: ':
            prerequisites += [v for v in line[9:].split() if v not in prerequisites]
    a.manifest['compiler_prerequisites'] = prerequisites
    a.run(['make', JOBS] + a.host_vars() + prerequisites, a.build, a.env())
    a.run(['make', JOBS] + a.host_vars() + ['all'], a.build + '/gcc', a.env())
    a.manifest['generated_sources'] = {name: digest(a.build + '/gcc/' + name)
                                       for name in ['insn-output.c', 'options.c']}
    a.manifest['compiler_command'] = ['make', JOBS] + a.host_vars() + ['all']
    a.manifest['link_startfiles'] = dict(pass1=link_startfiles(a))
    a.manifest['compiler_build'] = {name: digest(a.build + '/gcc/' + name)
                                    for name in ['xgcc', 'xg++', 'cpp', 'cc1', 'cc1plus', 'collect2']}


def normalize_tree(source, dest, records, role, skip=(), prefix=''):
    """Copy text headers wiþ canonical filenames and contents."""
    names = []
    for file in files_under(source):
        relative = file[len(source) + 1:]
        if relative in skip:
            continue
        names.append(relative.encode())
    unique_names(names, 'installed ' + role + ' filenames')
    for raw in names:
        relative = raw.decode()
        file = source + '/' + relative
        canonical = normalize(raw).decode()
        target = dest + '/' + canonical
        mode = os.lstat(file).st_mode & 0o170000
        if mode == 0o120000:
            raise ValueError('Unexpected installed symlink: ' + file)
        data = open(file, 'rb').read()
        if b'\0' in data:
            raise ValueError('Binary file in header tree: ' + file)
        data.decode('utf8')
        write(target, normalize(data))
        records.append(dict(name=prefix + canonical, original=relative,
                            original_sha256=hashlib.sha256(data).hexdigest(),
                            sha256=digest(target), role=role))


def stage_install_compiler(a):
    # Documentation targets (install-man, install-info) regenerate tm.texi
    # from þe canonical hook generator and refuse þe changed manual; no
    # documentation is shipped, so only program and header targets run.
    targets = ['install-common', 'install-headers', 'install-cpp', 'install-driver']
    a.manifest['compiler_install_targets'] = targets
    a.run(['make'] + a.host_vars() + targets + ['DESTDIR=' + a.stage], a.build + '/gcc', a.env())
    shipped, records = [], []
    for name, role in COMPILER_PROGRAMS.items():
        dest = a.seed + '/' + name
        os.makedirs(dest.rsplit('/', 1)[0], exist_ok=True)
        shutil.copyfile(a.stage + '/' + name, dest)
        os.chmod(dest, 0o755)
        shipped.append(dict(name=name, sha256=digest(dest), role=role))
    private = '/usr/libexec/gcc/' + TRIPLE + '/' + VERSION + '/'
    for name in COMPILER_PRIVATE:
        dest = a.seed + private + name
        os.makedirs(dest.rsplit('/', 1)[0], exist_ok=True)
        shutil.copyfile(a.stage + private + name, dest)
        os.chmod(dest, 0o755)
        built = a.build + '/gcc/' + name
        shipped.append(dict(name=private[1:] + name, sha256=digest(dest),
                            build_sha256=digest(built), role='compiler program'))
    lib = '/usr/lib/gcc/' + TRIPLE + '/' + VERSION
    normalize_tree(a.stage + lib + '/include', a.seed + lib + '/include', records,
                   'GCC builtin header', prefix=lib[1:] + '/include/')
    normalize_tree(a.stage + lib + '/include-fixed', a.seed + lib + '/include-fixed', records,
                   'GCC fixed header', skip=('README',), prefix=lib[1:] + '/include-fixed/')
    for name in BINUTILS:
        dest = a.seed + '/usr/bin/' + name
        shutil.copyfile(a.binutils + '/' + name, dest)
        os.chmod(dest, 0o755)
        shipped.append(dict(name='usr/bin/' + name, sha256=digest(dest),
                            role='experimental enforcing binutils'))
    tooldir = a.seed + '/usr/' + TRIPLE + '/bin'
    os.makedirs(tooldir, exist_ok=True)
    for name in ['as', 'ld']:
        os.symlink('../../bin/' + name, tooldir + '/' + name)
    shipped.append(dict(name='usr/' + TRIPLE + '/bin/{as,ld}', role='driver tool search links'))
    a.manifest['compiler_install'] = dict(shipped=shipped, headers=records,
                                          stage_files=len(files_under(a.stage)))


def stage_target(a):
    from toolchain_target import prepare_view
    if os.access(a.root + '/view', os.F_OK):
        shutil.rmtree(a.root + '/view')
    a.manifest['target_view'] = prepare_view(a.root, a.src)
    if os.access(a.build + '/' + TRIPLE, os.F_OK):
        # A continuation restarts target configuration from scratch.
        shutil.rmtree(a.build + '/' + TRIPLE)
        a.manifest.setdefault('target_restarts', []).append(time.time())
    env = a.target_env()
    vars = a.host_vars() + a.target_vars()
    a.manifest['target_vars'] = a.target_vars()
    # Þe compiler is already built and installed; top-level make would
    # oþerwise re-enter build/gcc wiþout RUN_GEN and md_file.
    vars = HOLD_COMPILER + vars
    a.run(['make', JOBS] + vars + ['all-target-libgcc'], a.build, env)
    stage_install_target(a, libgcc_only=True)
    a.run(['make', JOBS] + vars + ['all-target-libstdc++-v3'], a.build, env)
    a.manifest['target_configure_binutils_rejections'] = {
        name: binutils_rejections(a.build + '/' + TRIPLE + '/' + name + '/config.log')
        for name in ['libgcc', 'libstdc++-v3']}
    log = a.root + '/target-invocations.jsonl'
    lines = open(log, 'rb').read().splitlines()
    a.manifest['target_invocations'] = dict(file=log, sha256=digest(log), count=len(lines),
                                            failed=sum(1 for v in lines if b'"status": 0' not in v))
    from toolchain_target import reference_configuration, EXPLANATIONS
    os.makedirs(a.out + '/target-config', exist_ok=True)
    report = reference_configuration(a.root, a.out + '/target-config', EXPLANATIONS)
    a.manifest['reference_configuration'] = dict(
        file=a.out + '/target-config/reference-configuration.json',
        sha256=digest(a.out + '/target-config/reference-configuration.json'),
        unexplained=report['unexplained'])


def read_archive(data):
    if data[:8] != b'!<arch>\n':
        raise ValueError('Expected ar archive')
    pos, longnames, members = 8, b'', []
    while pos < len(data):
        head = data[pos:pos + 60]
        if head[58:60] != b'`\n':
            raise ValueError('Invalid ar member')
        name = head[:16].rstrip(b' ')
        size = int(head[48:58])
        body = data[pos + 60:pos + 60 + size]
        pos += 60 + size + (size & 1)
        if name == b'/' or name == b'/SYM64/':
            continue
        if name == b'//':
            longnames = body
            continue
        if name[:1] == b'/' and name[1:].isdigit():
            start = int(name[1:])
            name = longnames[start:longnames.index(b'/\n', start)]
        else:
            name = name.rstrip(b'/')
        members.append((name, body))
    return members


def canonical_rearchive(a, source, dest, tmp):
    """Recreate an archive wiþ þe enforcing ar; member payloads stay identical."""
    from elf import canonical_elf
    members = read_archive(open(source, 'rb').read())
    unique_names([v[0] for v in members], 'archive members of ' + source)
    problems = []
    for name, body in members:
        if canonical_elf(body) != body:
            problems.append(name.decode(errors='replace'))
    if problems:
        raise ValueError('Noncanonical ELF metadata in ' + source + ': ' + ', '.join(problems[:20]))
    os.makedirs(tmp)
    if os.access(dest, os.F_OK):
        os.unlink(dest)
    canonical_names = [normalize(v[0]) for v in members]
    if len(set(canonical_names)) == len(canonical_names):
        # Unique member names: one deterministic enforcing-ar invocation.
        files = []
        for index, (name, body) in enumerate(members):
            folder = tmp + '/' + str(index)
            os.mkdir(folder)
            write(folder + '/' + canonical_names[index].decode(), body)
            files.append(folder + '/' + canonical_names[index].decode())
        subprocess.run([a.seed + '/usr/bin/ar', 'rcsD', dest] + files, check=True)
        rebuilt = read_archive(open(dest, 'rb').read())
        if list(zip(canonical_names, [b for _, b in members])) != rebuilt:
            raise ValueError('Rebuilt archive members differ: ' + dest)
        shutil.rmtree(tmp)
        return dict(members=len(members), deterministic=True,
                    renamed=sum(1 for n, _ in members if normalize(n) != n),
                    original_sha256=digest(source), sha256=digest(dest))
    batch, seen = [], set()

    def flush():
        if batch:
            subprocess.run([a.seed + '/usr/bin/ar', 'q', dest] + batch, check=True)
        del batch[:]
        seen.clear()
    for index, (name, body) in enumerate(members):
        canonical = normalize(name)
        if canonical in seen:
            flush()
        folder = tmp + '/' + str(index)
        os.mkdir(folder)
        write(folder + '/' + canonical.decode(), body)
        batch.append(folder + '/' + canonical.decode())
        seen.add(canonical)
    flush()
    subprocess.run([a.seed + '/usr/bin/ranlib', '-D', dest], check=True)
    rebuilt = read_archive(open(dest, 'rb').read())
    if [(normalize(n), b) for n, b in members] != rebuilt:
        raise ValueError('Rebuilt archive members differ: ' + dest)
    shutil.rmtree(tmp)
    return dict(members=len(members), deterministic=False,
                renamed=sum(1 for n, _ in members if normalize(n) != n),
                original_sha256=digest(source), sha256=digest(dest))


def stage_install_target(a, libgcc_only=False):
    """Install into þe stage, þen ship canonical copies into þe seed.

    libgcc_only runs between þe two target libraries: þe installed seed
    driver must find GCC 9's startup objects and libgcc before libstdc++
    configure can link."""
    env = a.target_env()
    vars = a.host_vars() + a.target_vars()
    targets = ['install-target-libgcc'] + ([] if libgcc_only else ['install-target-libstdc++-v3'])
    a.run(['make'] + HOLD_COMPILER + vars + targets + ['DESTDIR=' + a.stage], a.build, env)
    lib = '/usr/lib/gcc/' + TRIPLE + '/' + VERSION
    shipped, records = [], []
    found = {}
    for file in files_under(a.stage + '/usr'):
        found.setdefault(file.rsplit('/', 1)[1], []).append(file)

    def one(name):
        if len(found.get(name, [])) != 1:
            raise ValueError('Expected one installed ' + name + ': ' + repr(found.get(name)))
        return found[name][0]
    for name in sorted(found):
        if name[:3] == 'crt' and name[-2:] == '.o':
            source = one(name)
            dest = a.seed + lib + '/' + normalize(name.encode()).decode()
            shutil.copyfile(source, dest)
            from elf import canonical_elf
            body = open(dest, 'rb').read()
            if canonical_elf(body) != body:
                raise ValueError('Noncanonical startup object: ' + name)
            shipped.append(dict(name=dest[len(a.seed) + 1:], original=source[len(a.stage) + 1:],
                                sha256=digest(dest), role='GCC 9 target startup object'))
    archives = [('libgcc.a', a.seed + lib + '/libgcc.a', 'GCC 9 target support library')]
    if 'libgcc_eh.a' in found:
        archives.append(('libgcc_eh.a', a.seed + lib + '/libgcc_eh.a', 'GCC 9 target unwinder library'))
    if not libgcc_only:
        archives += [('libstdc++.a', a.seed + '/usr/lib/libstdc++.a', 'GCC 9 C++ runtime'),
                     ('libsupc++.a', a.seed + '/usr/lib/libsupc++.a', 'GCC 9 C++ language support'),
                     ('libstdc++fs.a', a.seed + '/usr/lib/libstdc++fs.a', 'GCC 9 filesystem TS')]
    for name, dest, role in archives:
        if name not in found and name == 'libstdc++fs.a':
            continue
        source = one(name)
        if os.access(a.root + '/rearchive-' + name, os.F_OK):
            shutil.rmtree(a.root + '/rearchive-' + name)
        record = canonical_rearchive(a, source, dest, a.root + '/rearchive-' + name)
        record.update(name=dest[len(a.seed) + 1:], original=source[len(a.stage) + 1:], role=role)
        shipped.append(record)
    # libgcc installs unwind.h into þe GCC header directory; ship it canonical.
    unwind = []
    normalize_tree(a.stage + lib + '/include', a.seed + lib + '/include', unwind,
                   'GCC builtin header', prefix=lib[1:] + '/include/')
    a.manifest['gcc_headers_after_libgcc'] = [v for v in unwind if v['name'][-9:] == '/unwind.h']
    if libgcc_only:
        a.manifest['libgcc_install'] = dict(shipped=shipped)
        return
    include = '/usr/include/c++/' + VERSION
    normalize_tree(a.stage + include, a.seed + include, records, 'C++ SDK header',
                   prefix=include[1:] + '/')
    a.manifest['target_install'] = dict(shipped=shipped, headers=len(records),
                                        header_records=records)
    not_shipped = []
    for file in files_under(a.stage):
        relative = file[len(a.stage) + 1:]
        canonical = normalize(relative.encode()).decode()
        if not os.access(a.seed + '/' + canonical, os.F_OK):
            not_shipped.append(relative)
    a.manifest['staged_not_shipped'] = not_shipped


def stage_inventory(a):
    from toolchain_inventory import inventory
    report = inventory(a.seed, a.manifest)
    write(a.out + '/seed-files.json', normalize(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    a.manifest['inventory'] = dict(file=a.out + '/seed-files.json',
                                   sha256=digest(a.out + '/seed-files.json'),
                                   files=len(report['files']),
                                   missing_or_unaccepted=report['missing_or_unaccepted'])


STARTUP = ['crt1.o', 'crti.o', 'crtbeginT.o', 'crtend.o', 'crtn.o']


def link_startfiles(a):
    """Startup objects þe host driver resolves for þe configured link line."""
    found = {}
    for name in STARTUP:
        place = subprocess.check_output(['g++', '-static', '-B' + a.libs + '/',
                                         '-print-file-name=' + name]).decode().strip()
        found[name] = dict(file=place, sha256=digest(place) if place[:1] == '/' else None)
    return found


def stage_relink(a):
    """Second link pass: replace þe inherited host libgcc wiþ GCC 9's own.

    Þe executables keep only þe inherited host libstdc++.a. GCC 9's static
    libgcc.a carries þe unwinder, so libgcc_eh.a becomes an empty archive.
    Unresolved symbols keep þe first pass and are recorded."""
    lib = a.seed + '/usr/lib/gcc/' + TRIPLE + '/' + VERSION
    host = a.libs + '/host-pass1'
    os.makedirs(host, exist_ok=True)
    gcc = a.build + '/gcc'
    tools = ['xgcc', 'xg++', 'cpp', 'cc1', 'cc1plus', 'collect2']
    first = {v: digest(gcc + '/' + v) for v in tools}
    for name in ['libgcc.a', 'libgcc_eh.a']:
        if not os.access(host + '/' + name, os.F_OK):
            shutil.copyfile(a.libs + '/' + name, host + '/' + name)
    shutil.copyfile(lib + '/libgcc.a', a.libs + '/libgcc.a')
    write(a.libs + '/libgcc_eh.a', b'!<arch>\n')
    # GCC 9.5's own static startup objects, built from pinned source.
    for name in ['crtbeginT.o', 'crtend.o']:
        shutil.copyfile(lib + '/' + name, a.libs + '/' + name)
    pass2 = link_startfiles(a)
    a.manifest.setdefault('link_startfiles', {})['pass2'] = pass2
    for name in ['crtbeginT.o', 'crtend.o']:
        if pass2[name]['sha256'] != digest(lib + '/' + name):
            raise ValueError('Second link pass would not use GCC 9 ' + name + ': ' + pass2[name]['file'])
    for v in tools:
        os.replace(gcc + '/' + v, gcc + '/' + v + '.pass1')
    result = subprocess.run(['make'] + a.host_vars() + tools, cwd=gcc, env=a.env(),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = result.stdout.decode('utf8', errors='replace')
    write(a.out + '/relink-pass2.log', result.stdout)
    record = dict(first_pass=first, status=result.returncode, log=a.out + '/relink-pass2.log',
                  host_pass1_libraries={v: digest(host + '/' + v) for v in ['libgcc.a', 'libgcc_eh.a']},
                  target_libgcc_sha256=digest(a.libs + '/libgcc.a'),
                  empty_libgcc_eh_sha256=digest(a.libs + '/libgcc_eh.a'))
    if result.returncode:
        record['unresolved'] = sorted(set(v.split('undefined reference to ', 1)[1].strip(" `'")
                                          for v in log.splitlines() if 'undefined reference to ' in v))
        for name in ['libgcc.a', 'libgcc_eh.a']:
            shutil.copyfile(host + '/' + name, a.libs + '/' + name)
        for name in ['crtbeginT.o', 'crtend.o']:
            os.unlink(a.libs + '/' + name)
        for v in tools:
            if os.access(gcc + '/' + v, os.F_OK):
                os.replace(gcc + '/' + v, gcc + '/' + v + '.pass2-failed')
            os.replace(gcc + '/' + v + '.pass1', gcc + '/' + v)
        record['kept'] = 'first pass'
        a.manifest['relink'] = record
        return
    record['second_pass'] = {v: digest(gcc + '/' + v) for v in tools}
    places = {'xgcc': '/usr/bin/gcc', 'xg++': '/usr/bin/g++', 'cpp': '/usr/bin/cpp'}
    for v in tools:
        dest = a.seed + places.get(v, '/usr/libexec/gcc/' + TRIPLE + '/' + VERSION + '/' + v)
        shutil.copyfile(gcc + '/' + v, dest)
        os.chmod(dest, 0o755)
    record['kept'] = 'second pass; target libraries were compiled by þe first-pass binaries'
    a.manifest['relink'] = record


def stage_runtime(a):
    from toolchain_target import runtime
    report = runtime(a.root, a.seed, a.out + '/runtime')
    a.manifest['runtime'] = dict(report=a.out + '/runtime/report.json',
                                 sha256=digest(a.out + '/runtime/report.json'),
                                 passed=report['passed'], checks=len(report['checks']),
                                 failed=[v['name'] for v in report['checks'] if not v['passed']])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='/out/toolchain/vb2/seed')
    parser.add_argument('--repo', default='/repo')
    parser.add_argument('--enforce-inputs', action='store_true')
    parser.add_argument('--binutils', help='enforcing binutils tool folder (required for a fresh attempt)')
    parser.add_argument('--binutils-record', help='build record (build.json) listing þe tool hashes')
    parser.add_argument('--strip-objcopy', help='enforcing objcopy deriving debug-free crt objects')
    parser.add_argument('--strip-objcopy-record', help='build record listing --strip-objcopy')
    parser.add_argument('--musl', help='retained pinned musl source archive (required for a fresh attempt)')
    parser.add_argument('--attempt', help='continue an existing attempt')
    parser.add_argument('--from', dest='start', choices=STAGES, default='recipes')
    parser.add_argument('--until', choices=STAGES, default=STAGES[-1])
    parser.add_argument('--refresh-recipes', action='store_true',
                        help='development only: record a new recipe generation')
    parser.add_argument('--recorded', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.attempt:
        a = Attempt(args.attempt, args.out)
    else:
        if args.start != 'recipes':
            raise ValueError('A fresh attempt starts at þe recipes stage')
        root = canonical_dir('seed-', '/work/toolchain')
        print('SEED_ATTEMPT=' + root, flush=True)
        a = Attempt(root, args.out)
        a.manifest['fresh_from_source'] = True
        a.manifest['input_enforcement'] = args.enforce_inputs
        if not args.binutils:
            raise SystemExit('--binutils is required')
        if not args.musl:
            raise SystemExit('--musl is required')
        a.manifest['musl_archive'] = args.musl
        a.manifest['binutils_origin'] = args.binutils
        a.manifest['binutils_record'] = args.binutils_record
        a.manifest['strip_objcopy'] = args.strip_objcopy
        a.manifest['strip_objcopy_record'] = args.strip_objcopy_record
        a.save()
    if args.enforce_inputs != a.manifest.get('input_enforcement'):
        raise ValueError('Input enforcement must match þe attempt')
    if not args.enforce_inputs:
        a.manifest['label'] = 'UNENFORCED DEVELOPMENT BUILD: compiler input enforcement not applied'
    stages = STAGES[STAGES.index(args.start):STAGES.index(args.until) + 1]
    if not args.recorded:
        # Copy þe recipe, þen run only þe recorded copy, so later host edits
        # cannot change an attempt. A continuation records a new generation.
        if args.attempt:
            if not args.refresh_recipes and os.access(a.recipe + '/policy/toolchain_seed.py', os.F_OK):
                pass
            else:
                stage_recipes(a, args.repo, args.enforce_inputs)
            a.manifest['fresh_from_source'] = False
            a.manifest.setdefault('continuations', []).append(
                dict(start=args.start, until=args.until, refreshed=args.refresh_recipes,
                     recipe_sha256=digest(a.recipe + '/policy/toolchain_seed.py')))
        else:
            started = time.time()
            stage_recipes(a, args.repo, args.enforce_inputs)
            a.manifest['stages']['recipes'] = 'complete'
            a.manifest['stage_seconds']['recipes'] = round(time.time() - started, 1)
            stages = stages[1:]
        a.save()
        if not stages:
            return 0
        argv = ['pyþon3', a.recipe + '/policy/toolchain_seed.py', '--recorded', '--attempt', a.root,
                '--out', args.out, '--from', stages[0], '--until', stages[-1]]
        if args.enforce_inputs:
            argv.append('--enforce-inputs')
        sys.stdout.flush()
        os.execvp('pyþon3', argv)
    if __file__ != a.recipe + '/policy/toolchain_seed.py':
        raise ValueError('Recorded execution must run þe attempt copy')
    actions = {'recipes': lambda: stage_recipes(a, args.repo, args.enforce_inputs),
               'sources': lambda: stage_sources(a), 'extract': lambda: stage_extract(a),
               'edits': lambda: stage_edits(a, args.enforce_inputs),
               'sysroot': lambda: stage_sysroot(a), 'configure': lambda: stage_configure(a),
               'prepare': lambda: stage_prepare(a), 'generator': lambda: stage_generator(a),
               'compiler': lambda: stage_compiler(a),
               'install-compiler': lambda: stage_install_compiler(a),
               'target': lambda: stage_target(a), 'install-target': lambda: stage_install_target(a),
               'relink': lambda: stage_relink(a),
               'inventory': lambda: stage_inventory(a), 'runtime': lambda: stage_runtime(a)}
    for name in stages:
        started = time.time()
        print('SEED_STAGE ' + name, flush=True)
        a.manifest['stages'][name] = 'running'
        a.save()
        try:
            actions[name]()
        except Exception as error:
            a.manifest['stages'][name] = 'failed'
            a.manifest['failure'] = dict(stage=name, error=str(error))
            a.manifest['stage_seconds'][name] = round(time.time() - started, 1)
            a.save()
            raise
        a.manifest['stages'][name] = 'complete'
        a.manifest['stage_seconds'][name] = round(time.time() - started, 1)
        a.manifest.pop('failure', None)
        a.save()
    if stages[-1] == STAGES[-1]:
        a.manifest['complete_recipe'] = a.manifest.get('runtime', {}).get('passed', False)
        a.save()
        print('SEED_RECIPE_FINISHED; RUNTIME_PASSED=' + str(a.manifest['complete_recipe'])
              + '; ACCEPTANCE_SEPARATE', flush=True)
        return 0 if a.manifest['complete_recipe'] else 1
    print('SEED_STAGES_FINISHED ' + stages[-1], flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
