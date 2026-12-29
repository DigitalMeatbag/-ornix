"""Audit generated machine names and stored function references by code."""
import re
from glyph import normalize
from names import unique_names
from toolchain_as import sha
from toolchain_consume import manifest, pinned
from toolchain_generator import PROJECTION_TOKENS
import toolchain_joins as joins
import toolchain_join_proofs as proofs
import toolchain_md_headers as headers
import toolchain_preprocess as tp
import toolchain_rtl as rtl

PROGRAMS = ('genoutput',)
INDEX = '8ed892889dc03ef44bd556fd85c95acfadd80449df83d611bfedb385f28dbc88'
FILE = 'insn-output.c'
RAW = {FILE: 'b858055cebd66ed048d9b2a97af5c931a611c8ea4b3f1ad31c3d82dbbb90f6f8'}
CANONICAL = {FILE: '62e5c78eeaf3c77d17c155b57edd10475669f7c1cf55aa44bff8fe5fcf7972d4'}
TABLE = b'const struct insn_data_d insn_data[] = \n{'
ROW = re.compile(rb'\n  \{\n    "([^"\n]+)",\n')
POINTER = b'    { (insn_gen_fn::stored_funcptr) gen_'


def evidence(base):
    pins = manifest(base, 'continuation-56.json', INDEX)['sha256']
    earlier = manifest(base, 'continuation-55.json', pins['continuation-55.json'])['sha256']
    files = {}
    for n in ('insn-emit.c', 'insn-extract.c', 'insn-flags.h', 'insn-codes.h'):
        build = n[-1] == 'c'
        key = ('rtl-226-91' if build else 'rtl-224-88') + '/guest/artifacts/' + n
        files[n] = tp.checked(n, pinned(base + '/' + key, (pins if build else earlier)[key]))
    return files


def project(data, files):
    data.decode()
    if data.count(TABLE) != 1:
        raise ValueError('Missing instruction data array')
    start = data.index(TABLE) + len(TABLE)
    body = data[start:data.index(b'\n};', start)]
    rows = list(ROW.finditer(body))
    if not rows or len(rows) != body.count(b'\n  {\n'):
        raise ValueError('Ambiguous instruction data rows')
    names = unique_names([v[1] for v in rows], 'instruction data')
    words = unique_names({t['word'] for t in PROJECTION_TOKENS.finditer(data) if t['word']}, 'generator references')
    changes, functions = {}, []
    out = bytearray(data)
    for code, row in enumerate(rows):
        raw = row[1]
        name = normalize(raw)
        if name == raw:
            continue
        stop = body.index(b'\n  },', row.end())
        if code+1 < len(rows) and stop >= rows[code+1].start():
            raise ValueError('Unterminated instruction row')
        record = body[row.end():stop]
        if raw[:1] == b'*':
            label = b'    case %d:  /* ' % code + name + b' */\n'
            if (files['insn-extract.c'].count(label) != 1 or POINTER in record or
                    b'    { 0 },\n    &operand_data[' not in record):
                raise ValueError('Unverified internal label')
        else:
            field = POINTER + raw + b' },\n    &operand_data['
            decl = rb'(?m)^extern rtx +gen_' + re.escape(name) + rb' +\('
            if (record.count(field) != 1 or record.count(POINTER) != 1 or
                    files['insn-codes.h'].count(b'CODE_FOR_' + name + b' = %d,' % code) != 1 or
                    len(re.findall(decl, files['insn-flags.h'])) != 1 or
                    files['insn-emit.c'].count(b'\nrtx\ngen_' + name + b' (') != 1):
                raise ValueError('Unverified instruction generator')
            pos = start + row.end() + record.index(field) + len(POINTER)
            out[pos:pos+len(raw)] = name
            functions.append(code)
        out[start+row.start(1):start+row.end(1)] = name
        changes[str(code)] = name.decode()
    return tp.checked(FILE, bytes(out)), dict(rows=len(rows), names=len(names), words=len(words),
                                              changes=changes, functions=functions)


def build_inputs(base, root, flags):
    raw = pinned(root + '/build/gcc/' + FILE, RAW[FILE])
    projected, report = project(raw, evidence(base))
    if (sha(projected) != CANONICAL[FILE] or report['rows'] != 8100 or report['names'] != 7768 or
            report['words'] != 7772 or len(report['changes']) != 21 or len(report['functions']) != 14):
        raise ValueError('Unexpected instruction data projection')
    files, info = headers.build_inputs(base, root, flags, PROGRAMS)
    return files, dict(info, projection=report, index=INDEX)


BUILD = 'rtl-229-94'
AUDIT = '2f873ee7cedb53d6dc1eddeae30b8abc22f3bc6cae254606d5b69e2b2fa0a961'
RECIPES = (('genoutput', '> tmp-output.c', 'tmp-output.c'),)


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 229)
    failed = [v['name'] for v in fresh['artifacts'] if not v['passed']]
    if stored != fresh or fresh['diagnostics'] or failed != ['genoutput']:
        raise ValueError('Changed instruction data generator audit')
    obj = pinned(base + '/' + BUILD + '/inputs/rtl.o', proofs.TABLES['genoutput'][1])
    files, archive = proofs.sources({'gcc/rtl.c', 'gcc/reg-notes.def'})
    data = outputs['genoutput']
    record = proofs.table('genoutput', data, obj, files, archive)
    actual = joins.elf_record('genoutput', data, 2, ['main'], [record])
    if not actual['passed']:
        raise ValueError('Unverified instruction data generator ELF')
    return joins.machine_plan(base, root, args, outputs, RECIPES, RAW, CANONICAL, AUDIT, [actual])


def execute_steps(args):
    return joins.execute_steps(args, PROGRAMS, RECIPES, RAW)


def execution_audit(base, outputs):
    raw = {k: outputs[joins.temporary(k)] for k in RAW}
    if {k: sha(v) for k, v in raw.items()} != RAW:
        raise ValueError('Changed raw generator output')
    projected, report = project(raw[FILE], evidence(base))
    helper = joins.elf_record('project', outputs['project'], 2, ['main'], [])
    result = rtl.execution_audit(outputs, CANONICAL)
    exact = outputs[FILE] == projected
    result.update(probe_passed=result['probe_passed'] and helper['passed'] and exact,
                  adapter=helper, raw=RAW, joins=report, projection_verified=exact)
    return result
