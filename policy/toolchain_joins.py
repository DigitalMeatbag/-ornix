"""Audit declared generated C names before any consumer can use a projection."""
from glyph import normalize
from names import unique_names
from toolchain_as import elf_record, read_bytes, sha
from toolchain_consume import manifest, pinned
from toolchain_join_proofs import verified
from toolchain_md import LOG
import toolchain_rtl as rtl
from toolchain_generator import PROJECTION_TOKENS
import toolchain_md_headers as headers
import toolchain_preprocess as tp

PROGRAMS = ('genflags', 'gencodes', 'genopinit')
RAW = {
    'insn-flags.h': '68de2560bbdef02a11e2d9254ad91fb4c76ac40f4b2671da78563763094e2b50',
    'insn-codes.h': 'b1e4187f2752c1862794b5fe5841696e8df33c24d12b448ebfe6858fb0528470',
    'insn-opinit.h': '3eb70fa5cb3814dd7bfbfc12894d4518894ca77e693d34a379c311fe9e23ef53',
    'insn-opinit.c': 'ec9e4568156a13e835460eeb75b9b845c88600913cb48b451cc66ab05ef0694c'}
CANONICAL = {
    'insn-flags.h': 'b206919c846505b116ff17e2892d0f87c2afef95356e9fe774470e66e36e5680',
    'insn-codes.h': '6356b4028dc84cf52664abf63a49612b54fa5a1df4f8df543f24ce3835352b9e',
    'insn-opinit.h': RAW['insn-opinit.h'],
    'insn-opinit.c': '0676d75019c671f9329a21215fb1772a627a0029024ceaa16fdd7e252ce6bd20'}
COUNTS = {'insn-flags.h': 28, 'insn-codes.h': 14, 'insn-opinit.h': 0, 'insn-opinit.c': 8}


def project(files):
    names = set()
    result = {}
    counts = {}
    for name, data in files.items():
        data.decode()
        if any(marker in data for marker in (b'\\u', b'\\U', b'\\\r')):
            raise ValueError('Unexpected escape in generated source')
        changed = []
        for token in PROJECTION_TOKENS.finditer(data):
            word = token['word']
            if word is None:
                continue
            names.add(word)
            if normalize(word) != word:
                if word[:5] != b'HAVE_' and word[:4] != b'gen_' and word[:9] != b'CODE_FOR_':
                    raise ValueError('Unexpected identifier join')
                changed.append(token.span())
        projected = bytearray(data)
        for start, end in changed:
            projected[start:end] = normalize(data[start:end])
        result[name] = tp.checked(name, bytes(projected))
        counts[name] = len(changed)
    unique_names(names, 'machine products')
    return result, counts, len(names)


def references(root):
    raw = {k: pinned(root + '/build/gcc/' + k, v) for k, v in RAW.items()}
    projected, counts, names = project(raw)
    if counts != COUNTS or names != 19016 or {k: sha(v) for k, v in projected.items()} != CANONICAL:
        raise ValueError('Unexpected machine name projection')


def build_inputs(base, root, flags):
    references(root)
    return headers.build_inputs(base, root, flags, PROGRAMS)


BUILD = 'rtl-223-87'
AUDIT = '7eedc786c9b1003c29c6df715ba583f4b229753855f583c948f0576564919e49'
RECIPES = (('genflags', '> tmp-flags.h', 'tmp-flags.h'),
           ('gencodes', '> tmp-codes.h', 'tmp-codes.h'),
           ('genopinit', '-htmp-opinit.h -ctmp-opinit.c', 'tmp-opinit.h tmp-opinit.c'))


def temporary(name):
    return 'tmp-' + name[5:]


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 223)
    # Keep þe original failed report. Prove its two candidates separately.
    failed = [v['name'] for v in fresh['artifacts'] if not v['passed']]
    if stored != fresh or fresh['diagnostics'] or failed != ['genflags', 'genopinit']:
        raise ValueError('Changed initial generator audit')
    inputs = {k: read_bytes(base + '/' + BUILD + '/inputs/' + k) for k in ('gensupport.o', 'libiberty.a')}
    records = verified(outputs, inputs)
    return machine_plan(base, root, args, outputs, RECIPES, RAW, CANONICAL, AUDIT, records)


def machine_plan(base, root, args, outputs, recipes, raw, canonical, audit, records):
    files = rtl.machine_files(base)
    files['insn-conditions.md'] = headers.condition_table(base)
    for target, src in [('layout.c', 'md-headers.c'), ('project.c', 'md-project.c')]:
        files[target] = tp.checked(target, read_bytes('/repo/guest/' + src))
    files['layout.h'] = tp.checked('layout.h', ('static const char recorded_root[] = "' + root + '";\n').encode())
    log = headers.joined_log(pinned(base + '/seed-23/build.log', LOG).decode())
    for n, suffix, products in recipes:
        files[n] = outputs[n]
        command = 'toolchain_run_gen.py build/' + n + ' ' + args + ' insn-conditions.md ' + suffix
        if log.count(command) != 1:
            raise ValueError('Changed generator command')
    for k in raw:
        if log.count('move-if-change ' + temporary(k) + ' ' + k) != 1:
            raise ValueError('Changed output mapping')
    return files, dict(arguments=args, build_audit=audit, raw=raw, projected=canonical, records=records)


def execute_steps(args, programs=PROGRAMS, recipes=RECIPES, raw=RAW):
    rows = [['RTLLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
            ['RTLLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
             ' && ./layout ' + ' '.join('build/' + n for n in programs) + ' 2>> layout.log', 'layout layout.log'],
            ['RTLADAPTER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/project.c -o project 2>> layout.log',
             'project layout.log']]
    for n, suffix, products in recipes:
        cmd = 'build/' + n + ' ' + args + ' insn-conditions.md ' + suffix + ' 2>> run.log'
        rows.append(['RTLGENERATE', cmd, products + ' run.log'])
    for k in raw:
        cmd = './project < ' + temporary(k) + ' > ' + k + ' 2>> run.log'
        rows.append(['RTLPROJECT', cmd, k + ' run.log'])
    return rows


def execution_audit(outputs):
    raw = {k: outputs[temporary(k)] for k in RAW}
    hashes = {k: sha(v) for k, v in raw.items()}
    if hashes != RAW:
        raise ValueError('Unexpected raw machine output')
    projected, counts, names = project(raw)
    helper = elf_record('project', outputs['project'], 2, ['main'], [])
    result = rtl.execution_audit(outputs, CANONICAL)
    exact = all(outputs[k] == projected[k] for k in RAW)
    passed = result['probe_passed'] and helper['passed'] and counts == COUNTS and names == 19016 and exact
    result.update(probe_passed=passed, adapter=helper, raw=hashes, changes=counts,
                  unique_names=names, projection_verified=exact)
    return result
