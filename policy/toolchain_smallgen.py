"""V-B.8 diagnostic: small GCC generators from verified source members.

Configuration headers and selections remain inherited. Native libiberty
comes from þe audited cycle-2 frontend link. No inherited input is replaced.
"""
import argparse
import difflib
import os
import re
import tarfile

from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import INVENTORY, put
from toolchain_generate import differing_lines
from toolchain_repro import source_command
from toolchain_sources import SOURCES, fetch
import toolchain_preprocess as tp

FIRST_RUN = 139
ARCHIVE = 'gcc-9.5.0.tar.xz'
TOP = 'gcc-9.5.0/'
PROGRAMS = ('genmodes', 'gencheck', 'gengenrtl', 'genhooks', 'gencfn-macros', 'gcov-iov')
EXTRA = ('errors', 'hash-table', 'vec', 'ggc-none', 'sort')
SOURCE_NAMES = {p: p + ('.cc' if p == 'sort' else '.c') for p in PROGRAMS + EXTRA}
CONFIG = ('bconfig.h', 'auto-host.h', 'config.h', 'tm.h', 'tm_p.h', 'bversion.h', 'options.h',
          'insn-constants.h', 'all-tree.def', 'gtype-desc.h')
RUNS = [('genmodes', '', 'insn-modes.c'), ('genmodes', '-h', 'insn-modes.h'),
        ('genmodes', '-i', 'insn-modes-inline.h'), ('gencheck', '', 'tree-check.h'),
        ('gengenrtl', '', 'genrtl.h'), ('gencfn-macros', '-c', 'case-cfn-macros.h'),
        ('genhooks', '"Target Hook"', 'target-hooks-def.h'),
        ('genhooks', '"C Target Hook"', 'c-target-hooks-def.h'),
        ('genhooks', '"Common Target Hook"', 'common-target-hooks-def.h'),
        ('genhooks', '"D Target Hook"', 'd-target-hooks-def.h'),
        ('gcov-iov', '9.5.0 ""', 'gcov-iov.h')]


def selected(name):
    if name in ['gcc/' + n for n in SOURCE_NAMES.values()]:
        return True
    if not (name[-2:] == '.h' or name[-4:] == '.def') or '/testsuite/' in name:
        return False
    return name[:4] == 'gcc/' or name[:8] == 'include/' or name[:15] == 'libcpp/include/'


def remap_options(args, root):
    result = []
    for arg in args:
        if arg[:2] == '-I':
            continue
        if arg[:2] == '-W' or arg in ('-pedantic', '-fasynchronous-unwind-tables'):
            continue
        if not re.fullmatch(r'-[A-Za-z0-9_=+.-]+', arg):
            raise ValueError('Unsupported generator flag ' + arg)
        result.append(normalize(arg.encode()).decode())
    result += ['-I.', '-Ibuild', '-I../../tree/gcc', '-I../../tree/gcc/build', '-I../../tree/include',
               '-I../../tree/libcpp/include']
    return result


def case_edit(raw, header):
    old = b'  for (p = ret; *p; p++)\n    *p = TOUPPER (*p);'
    include = b'#include "system.h"'
    if raw.count(old) != 1 or raw.count(include) != 1:
        raise ValueError('Generator case anchor mismatch')
    return raw.replace(old, b'  glyph_upper_name (ret);').replace(
        include, include + ('\n#include "' + header + '"').encode())


def plan(base, number):
    if number < FIRST_RUN:
        raise ValueError('Small generator runs use numbers from 139')
    for file, expected in dict(tp.PINS, **{INVENTORY[0]: INVENTORY[1]}).items():
        if digest(base + '/' + file) != expected:
            raise ValueError('Changed evidence ' + file)
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    item = [v for v in SOURCES if v[0] == ARCHIVE][0]
    archive = fetch('/work/toolchain', item, offline=True)
    files, origins = {}, {}
    genhooks_raw = None
    def stage(name, data, origin):
        if files.setdefault(name, data) != data:
            raise ValueError('Conflicting staged file ' + name)
        origins[name] = origin
    bundle = tarfile.open('/work/toolchain/' + ARCHIVE)
    try:
        seen = set()
        for info in bundle:
            if not info.isfile() or info.name[:len(TOP)] != TOP:
                continue
            name = info.name[len(TOP):]
            if not selected(name):
                continue
            canonical = normalize(name.encode()).decode()
            if canonical in seen:
                raise ValueError('Colliding archive member ' + name)
            seen.add(canonical)
            raw = bundle.extractfile(info).read()
            if name == 'gcc/genhooks.c':
                genhooks_raw = raw
            stage('tree/' + canonical, normalize(raw), dict(kind='verified archive member', member=info.name, raw_sha256=sha(raw)))
    finally:
        bundle.close()
    attempt = load(base + '/seed-23/attempt.json')
    if digest(base + '/seed-23/attempt.json') != load(base + '/frontend-inputs-1/resolution.json')['seed_manifest_sha256']:
        raise ValueError('Changed seed manifest')
    case_header = root + '/recipe/guest/toolchain-case.h'
    edit, = [v for v in attempt['source_edits'] if v['name'] == 'genhooks.c']
    helper, = [v for v in attempt['recipes'] if v['name'] == 'guest/toolchain-case.h']
    if sha(genhooks_raw) != edit['original_sha256'] or digest(case_header) != helper['sha256']:
        raise ValueError('Changed recorded case inputs')
    patched = case_edit(genhooks_raw, case_header)
    if sha(patched) != edit['sha256'] or patched != read_bytes(root + '/input/gcc-9.5.0/gcc/genhooks.c'):
        raise ValueError('Case edit differs from recorded seed')
    include = ('#include "' + case_header + '"').encode()
    projected = patched.replace(include, b'#include "toolchain-case.h"')
    files['tree/gcc/genhooks.c'] = normalize(projected)
    origins['tree/gcc/genhooks.c'] = dict(kind='recorded generator case edit', edit=edit,
                                         recorded_sha256=sha(patched), include_projection='toolchain-case.h')
    stage('tree/gcc/toolchain-case.h', normalize(read_bytes(case_header)),
          dict(kind='recorded project case helper', file=case_header, sha256=helper['sha256']))
    for name in CONFIG:
        raw = read_bytes(root + '/build/gcc/' + name)
        canonical = normalize(name.encode()).decode()
        stage('build/gcc/' + canonical, normalize(raw), dict(kind='inherited configured or generated header',
                                                          file=root + '/build/gcc/' + name, raw_sha256=sha(raw)))
    native = base + '/native-cc1-link-1'
    audit = load(native + '/guest/link-audit.json')
    lib = read_bytes(native + '/guest/artifacts/libiberty.a')
    if not audit['link_passed'] or sha(lib) != audit['native_inputs']['archives']['libiberty.a']['sha256']:
        raise ValueError('Changed native libiberty')
    stage('libiberty.a', lib, dict(kind='audited native cycle-2 archive', sha256=sha(lib),
                                  audit_sha256=digest(native + '/guest/link-audit.json')))
    log = read_bytes(base + '/seed-23/build.log').decode().replace('\r\n', '\n')
    recipes = {}
    for name in PROGRAMS + EXTRA:
        args = source_command(log, root + '/input/gcc-9.5.0/gcc/' + SOURCE_NAMES[name],
                              'build/' + name + '.o', 'toolchain_view_cxx.py')
        recipes[name] = dict(recorded=args, native=remap_options(args, root))
    staged = {}
    for group in ('headers', 'sources'):
        for file, row in load(base + '/' + INVENTORY[0])[group].items():
            if row.get('producer') not in ('genmodes', 'gencheck', 'gengenrtl', 'genhooks', 'gencfn-macros', 'gcov-iov program'):
                continue
            raw = read_bytes(file)
            product = file.rsplit('/', 1)[1]
            staged[file] = dict(product=product, raw_sha256=sha(raw), canonical_sha256=sha(normalize(raw)))
    products = {v[2] for v in RUNS}
    if any(v['product'] not in products for v in staged.values()) or len(staged) != 10:
        raise ValueError('Changed small generator output inventory')
    for name, data in files.items():
        if name != 'libiberty.a':
            tp.checked(name, data)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  smallgen=dict(number=number, archive=archive, recipes=recipes, staged=staged,
                                makefile_sha256=digest(root + '/build/gcc/Makefile'),
                                transcript_sha256=digest(base + '/seed-23/build.log'),
                                runs=[dict(program=p, args=a, output=o) for p, a, o in RUNS]),
                  projections=[dict(file=k, sha256=sha(v), origins=[origins[k]]) for k, v in sorted(files.items())])
    return source, files


def steps(source):
    result = []
    def build(name):
        flags = ' '.join(source['smallgen']['recipes'][name]['native'])
        cmd = 'cd /src/repro/build/gcc && /usr/bin/g++ ' + flags + ' -MD -MF /tmp/vb/' + name + '.d -c ../../tree/gcc/' + SOURCE_NAMES[name] + ' -o /tmp/vb/' + name + '.o 2>> /tmp/vb/compile.log'
        result.append(['BUILDGEN', cmd, name + '.o ' + name + '.d compile.log'])
    def link(name):
        extra = [] if name in ('gencheck', 'gcov-iov') else ['errors.o']
        if name == 'gencfn-macros':
            extra += ['hash-table.o', 'vec.o', 'ggc-none.o', 'sort.o']
        cmd = '/usr/bin/g++ -static -fno-PIE -no-pie ' + name + '.o ' + ' '.join(extra) + ' /src/repro/libiberty.a -o ' + name + ' 2>> compile.log'
        if name == 'gcov-iov':
            cmd += ' && mkdir -p build && cp gcov-iov build/gcov-iov'
        result.append(['LINKGEN', cmd, name + ' compile.log'])
    def generate(row):
        program = 'build/gcov-iov' if row['program'] == 'gcov-iov' else './' + row['program']
        cmd = program + ' ' + row['args'] + ' > ' + row['output'] + ' 2>> run.log'
        if row['program'] == 'genmodes':
            cmd += ' && cp ' + row['output'] + ' /src/repro/build/gcc/' + row['output']
        result.append(['GENERATE', cmd, row['output'] + ' run.log'])
    build('genmodes')
    build('errors')
    link('genmodes')
    for row in source['smallgen']['runs']:
        if row['program'] == 'genmodes':
            generate(row)
    for name in source['smallgen']['recipes']:
        if name not in ('genmodes', 'errors'):
            build(name)
    for name in PROGRAMS:
        if name != 'genmodes':
            link(name)
    for row in source['smallgen']['runs']:
        if row['program'] != 'genmodes':
            generate(row)
    for _, cmd, _ in result:
        if len(cmd.encode()) > 840 or normalize(cmd.encode()) != cmd.encode():
            raise ValueError('Invalid generator command')
    return result


def prepare(base, run, number):
    source, files = plan(base, number)
    os.mkdir(run)
    for name, data in files.items():
        put(run + '/inputs/' + name, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def audit(base, run, number):
    source, outputs = session(base, run)
    expected, inputs = plan(base, number)
    if source != expected:
        raise ValueError('Changed small generator recipe')
    tp.check_image(run, source, inputs)
    records = {}
    for file, row in source['smallgen']['staged'].items():
        native = outputs[row['product']]
        staged = read_bytes(file)
        lines = differing_lines(native, staged)
        records[file] = dict(product=row['product'], native_sha256=sha(native),
                             native_canonical=normalize(native) == native,
                             raw_matched=sha(native) == row['raw_sha256'],
                             canonical_matched=sha(native) == row['canonical_sha256'], differing_lines=lines,
                             diff=list(difflib.unified_diff(normalize(staged).decode().splitlines(), native.decode().splitlines(),
                                                          fromfile='canonical inherited', tofile='native')))
    artifacts = [elf_record(p, outputs[p], 2, ['main'], []) for p in PROGRAMS]
    dependencies = {p: outputs[p + '.d'].decode() for p in PROGRAMS + EXTRA}
    if any('/usr/include/linux/' in v or '/usr/include/asm/' in v for v in dependencies.values()):
        raise ValueError('Unexpected kernel headers in generator dependencies')
    report = dict(accepted=False, execution_passed=not outputs['run.log'], smallgen_passed=all(v['canonical_matched'] and v['native_canonical'] for v in records.values()),
                  scope='Native generator execution using inherited configuration and native libiberty',
                  staged=records, artifacts=artifacts, dependencies=dependencies,
                  compile_log=outputs['compile.log'].decode(errors='replace'), run_log=outputs['run.log'].decode(errors='replace'),
                  inputs_sha256=digest(run + '/inputs/projections.json'), session_sha256=digest(run + '/guest/acceptance.json'))
    if report['run_log']:
        report['smallgen_passed'] = False
    file = run + '/guest/smallgen-audit.json'
    if os.access(file, os.F_OK):
        if load(file) != report:
            raise ValueError('Changed small generator audit')
    else:
        save(file, report)
    print('SMALLGEN_PASSED=' + str(report['smallgen_passed']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run', nargs='?')
    parser.add_argument('number', type=int, nargs='?')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', type=int)
    args = parser.parse_args()
    if args.dry_run is not None:
        source, files = plan(args.base, args.dry_run)
        print(len(files), 'staged inputs', len(source['smallgen']['staged']), 'comparison entries')
        for row in steps(source):
            print(*row)
    else:
        (audit if args.audit else prepare)(args.base, args.run, args.number)
    raise SystemExit(2)
