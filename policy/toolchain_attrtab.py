"""Private machine tables. Verify every changed label against native extraction."""
import re
from glyph import normalize
from names import unique_names
from toolchain_as import sha
from toolchain_consume import manifest, pinned
from toolchain_generator import PROJECTION_TOKENS
import toolchain_joins as joins
import toolchain_md_headers as headers
import toolchain_preprocess as tp
import toolchain_rtl as rtl

PROGRAMS = ('genattrtab',)
INDEX = '8ed892889dc03ef44bd556fd85c95acfadd80449df83d611bfedb385f28dbc88'
RAW = {
    'insn-attrtab.c': '4450e869a2dd207b82922fcb9930530aef00b3842907644d563fc8156b0aea11',
    'insn-dfatab.c': '243383e795868b97251b662e4e1a0ceb4b3036de60cc9b950f1a3484f069e61c',
    'insn-latencytab.c': 'ea4e79069184537362be3182a7489bc0851e4463f332d9935abc25028314650d'}
CANONICAL = {
    'insn-attrtab.c': 'dad794da4e89deb511efdd035e2a50f57aa934e45a4129396df9ca577d77e0e7',
    'insn-dfatab.c': '8562954cef8c5b135b4b42366555b002c9ef5c864ddb1260e61a86448ac52676',
    'insn-latencytab.c': '83d686441777934fc8fc108e91bea19e98daaeecb5e5c7381b1fd45551ff4a66'}
COUNTS = {'insn-attrtab.c': 212, 'insn-dfatab.c': 282, 'insn-latencytab.c': 282}
LABEL = re.compile(rb'/\* (\*?[\w\x80-\xff]+) \*/')
CASE = re.compile(rb' +case ([0-9]+): +' + LABEL.pattern)


def extractor(base):
    pins = manifest(base, 'continuation-56.json', INDEX)['sha256']
    key = 'rtl-226-91/guest/artifacts/insn-extract.c'
    return tp.checked(key, pinned(base + '/' + key, pins[key])).splitlines()


def project(raw, reference, statement=CASE):
    result, counts, codes = {}, {}, {}
    names = set()
    expected = set(reference)
    for k, data in raw.items():
        data.decode()
        out = bytearray(data)
        counts[k] = 0
        for token in PROJECTION_TOKENS.finditer(data):
            text = token[0]
            if text[:2] != b'/*':
                continue
            label = LABEL.fullmatch(text)
            if label:
                names.add(label[1])
            if text == normalize(text):
                continue
            line = data[data.rfind(b'\n', 0, token.start())+1:token.end()]
            match = statement.fullmatch(line)
            wanted = normalize(line) if statement is CASE or not match else b'    case ' + match[1] + b':  ' + normalize(text)
            if (not match or wanted not in expected or
                    data[token.end():token.end()+1] != b'\n'):
                raise ValueError('Unverified instruction label')
            code, name = match.groups()
            if codes.setdefault(code, name) != name:
                raise ValueError('Conflicting instruction number')
            counts[k] += 1
            out[token.start():token.end()] = normalize(text)
        result[k] = tp.checked(k, bytes(out))
    unique_names(names, 'machine labels')
    if len(set(codes.values())) != len(codes):
        raise ValueError('Ambiguous instruction label')
    return result, dict(changes=counts, labels=len(names), codes={k.decode(): normalize(v).decode()
                                                               for k, v in codes.items()})


def build_inputs(base, root, flags):
    raw = {k: pinned(root + '/build/gcc/' + k, v) for k, v in RAW.items()}
    projected, report = project(raw, extractor(base))
    if (report['changes'] != COUNTS or len(report['codes']) != 17 or report['labels'] != 6641 or
            {k: sha(v) for k, v in projected.items()} != CANONICAL):
        raise ValueError('Changed machine table projection')
    files, info = headers.build_inputs(base, root, flags, PROGRAMS)
    return files, dict(info, projection=report, index=INDEX)


BUILD = 'rtl-227-92'
AUDIT = '73c731efe0054f0d46f49ef334a1241a3ed6ffa120d85b64c10a440bcf31fea4'
RECIPES = (('genattrtab', '-Atmp-attrtab.c -Dtmp-dfatab.c -Ltmp-latencytab.c',
            'tmp-attrtab.c tmp-dfatab.c tmp-latencytab.c'),)


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 227)
    if stored != fresh or not fresh['probe_passed']:
        raise ValueError('Unverified attribute table ELF')
    return joins.machine_plan(base, root, args, outputs, RECIPES, RAW, CANONICAL, AUDIT, fresh['artifacts'])


def execute_steps(args):
    return joins.execute_steps(args, PROGRAMS, RECIPES, RAW)


def execution_audit(base, outputs):
    raw = {k: outputs[joins.temporary(k)] for k in RAW}
    if {k: sha(v) for k, v in raw.items()} != RAW:
        raise ValueError('Changed raw table output')
    projected, report = project(raw, extractor(base))
    helper = joins.elf_record('project', outputs['project'], 2, ['main'], [])
    result = rtl.execution_audit(outputs, CANONICAL)
    exact = all(outputs[k] == projected[k] for k in RAW)
    result.update(probe_passed=result['probe_passed'] and helper['passed'] and exact and
                  report['changes'] == COUNTS and len(report['codes']) == 17 and report['labels'] == 6641,
                  adapter=helper, raw=RAW, joins=report, projection_verified=exact)
    return result
