"""Private emitter and extractor. Keep name joins distinct from comments."""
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

INDEX = '440436db686424b56e6c4d31b4b38ee8c134e5e7ec252339fe60c9f36b1d06b8'
PROGRAMS = ('genemit', 'genextract')
EMIT = 'insn-emit.c'
EXTRACT = 'insn-extract.c'
RAW = {EMIT: 'f25a8764f4a091c176b9a8bc5d98b8e57fbe962a40e1523d5dbf637c3b0746d4',
       EXTRACT: 'bb051464b3539698b8bc949226f85a37bbe30c1825e7538ee9e00d47840cbf01'}
CANONICAL = {EMIT: 'fac2c0bb57c27b966811f6c17b58519667501bb461f0239083a5f2c0c622c9c5',
             EXTRACT: '86017feb0fabb7348ee624078ba5bc727ddca8857f16202e55cd6015198268da'}
CALLS = {'gen_kashifþi'.encode(): (b'ASHIFT', 1325), 'gen_klshiftrþi'.encode(): (b'LSHIFTRT', 1326)}


def evidence(base):
    pins = manifest(base, 'continuation-55.json', INDEX)['sha256']
    files = {}
    for name in ('insn-flags.h', 'insn-codes.h'):
        key = 'rtl-224-88/guest/artifacts/' + joins.temporary(name)
        files[name] = pinned(base + '/' + key, pins[key])
        if sha(files[name]) != joins.RAW[name]:
            raise ValueError('Changed declaration input')
    machine = rtl.machine_files(base)
    for k in ('sse.md', 'i386.md'):
        files[k] = machine['md/config/i386/' + k]
    return files


SHIFT = (b'(define_insn "k<code><mode>"\n  [(set (match_operand:SWI1248_AVX512BWDQ 0 "register_operand" "=k")'
         b'\n\t(any_lshift:SWI1248_AVX512BWDQ\n')
MODES = b'(define_mode_iterator SWI1248_AVX512BWDQ\n  [(QI "TARGET_AVX512DQ") HI '
OPS = b'(define_code_iterator any_lshift [ashift lshiftrt])'


def binding(data, word, files):
    name = normalize(word)
    op, code = CALLS[name]
    signature = (b'\nrtx\n' + word + b' (rtx operand0 ATTRIBUTE_UNUSED,\n\trtx operand1 ATTRIBUTE_UNUSED,'
                 b'\n\trtx operand2 ATTRIBUTE_UNUSED)\n{')
    if data.count(signature) != 1 or data.count(word) != 1 or data.count(name) != 1:
        raise ValueError('Ambiguous emitter definition or reference')
    body = data.split(signature, 1)[1].split(b'\n}', 1)[0]
    call, = [line for line in data.splitlines() if name in line]
    decl = b'extern rtx ' + word + b' (rtx, rtx, rtx);'
    sse = files['sse.md']
    if (b'gen_rtx_' + op + b' (HImode,' not in body or
            b'emit_insn (' + name + b' (' not in call or b'lowpart_subreg (HImode,' not in call or
            sse.count(call + b'\n') != 1 or sse.count(SHIFT) != 1 or
            sse.count(MODES) != 1 or files['i386.md'].count(OPS) != 1 or
            b' '.join(files['insn-flags.h'].split()).count(decl) != 1 or
            files['insn-codes.h'].count(b'CODE_FOR_' + word[4:] + b' = %d,' % code) != 1):
        raise ValueError('Unverified emitter binding')
    return dict(name=name.decode(), operation=op.decode(), code=code, call_sha256=sha(call))


def project(raw, files):
    result, counts, bindings = {}, {}, {}
    words, labels = set(), set()
    for k in (EMIT, EXTRACT):
        data = raw[k]
        data.decode()
        if b'\\u' in data or b'\\U' in data:
            raise ValueError('Unexpected universal name')
        out = bytearray(data)
        counts[k] = 0
        for token in PROJECTION_TOKENS.finditer(data):
            text = token[0]
            dest = normalize(text)
            if token['word']:
                if k == EMIT and text != dest and dest in CALLS:
                    bindings[dest] = binding(data, text, files)
                else:
                    words.add(text)
                if text != dest and (k != EMIT or text[:4] != b'gen_'):
                    raise ValueError('Unexpected generated word')
            elif re.fullmatch(rb'/\* \*?[\w\x80-\xff]+ \*/', text):
                labels.add(text)
                if text != dest and k != EXTRACT:
                    raise ValueError('Unexpected name comment')
            elif text != dest:
                raise ValueError('Unexpected change outside instruction names')
            if text != dest:
                out[token.start():token.end()] = dest
                counts[k] += 1
        result[k] = tp.checked(k, bytes(out))
    unique_names(words, 'generated identifiers')
    unique_names(labels, 'instruction labels')
    if set(bindings) != set(CALLS) or counts != {EMIT: 21, EXTRACT: 17}:
        raise ValueError('Unexpected emitter or extractor selection')
    return result, dict(changes=counts, bindings=list(bindings.values()), identifiers=len(words), labels=len(labels))


def build_inputs(base, root, flags):
    raw = {k: pinned(root + '/build/gcc/' + k, v) for k, v in RAW.items()}
    projected, report = project(raw, evidence(base))
    if {k: sha(v) for k, v in projected.items()} != CANONICAL:
        raise ValueError('Changed emission projection')
    files, info = headers.build_inputs(base, root, flags, PROGRAMS)
    return files, dict(info, joins=report, index=INDEX)


BUILD = 'rtl-225-90'
AUDIT = '478ffeea4341d1001ae8d25bdd7d6b7fbb44669bda2fbc579b19b57e3e4ff17d'
RECIPES = (('genemit', '> tmp-emit.c', 'tmp-emit.c'),
           ('genextract', '> tmp-extract.c', 'tmp-extract.c'))


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 225)
    if stored != fresh or not fresh['probe_passed']:
        raise ValueError('Unverified emitter or extractor ELF')
    return joins.machine_plan(base, root, args, outputs, RECIPES, RAW, CANONICAL, AUDIT, fresh['artifacts'])


def execute_steps(args):
    return joins.execute_steps(args, PROGRAMS, RECIPES, RAW)


def execution_audit(base, outputs):
    raw = {k: outputs[joins.temporary(k)] for k in RAW}
    if {k: sha(v) for k, v in raw.items()} != RAW:
        raise ValueError('Changed raw emitter output')
    projected, report = project(raw, evidence(base))
    helper = joins.elf_record('project', outputs['project'], 2, ['main'], [])
    result = rtl.execution_audit(outputs, CANONICAL)
    exact = all(outputs[k] == projected[k] for k in RAW)
    result.update(probe_passed=result['probe_passed'] and helper['passed'] and exact,
                  adapter=helper, raw=RAW, joins=report, projection_verified=exact)
    return result
