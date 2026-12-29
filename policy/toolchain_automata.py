"""Private scheduling automaton generator and unchanged output."""
import tempfile
from toolchain_as import elf_record, read_bytes, sha
from toolchain_audit import data_candidates
from toolchain_compiler_audit import strip_record, verified_musl
from toolchain_driver_proofs import iconv_input, placement
from toolchain_libc_audit import extract, numeric_claims
import toolchain_proof as proof
from toolchain_consume import manifest, pinned
from toolchain_md import LOG
import toolchain_md_headers as headers
import toolchain_preprocess as tp
import toolchain_rtl as rtl

PROGRAMS = ('genautomata',)
FILE = 'insn-automata.c'
REFERENCE = {FILE: 'ad90864c2885b836f65b11f75ef90323ecaf4814a655bb9330e56c6e314ec18e'}


def build_inputs(base, root, flags):
    tp.checked(FILE, pinned(root + '/build/gcc/' + FILE, REFERENCE[FILE]))
    log = pinned(base + '/seed-23/build.log', LOG).decode()
    objects = ' '.join('build/' + n + '.o' for n in PROGRAMS + rtl.SUPPORT)
    link = objects + ' ../build-x86_64-pc-linux-musl/libiberty/libiberty.a -lm'
    if [line.strip() for line in log.splitlines() if objects in line] != [link]:
        raise ValueError('Changed automaton library order')
    files, info = headers.build_inputs(base, root, flags, PROGRAMS)
    return files, dict(info, reference=REFERENCE, libraries=['-lm'])


BUILD = 'rtl-231-96'
AUDIT = 'c9e08d2f915fe8a0f3c0bee1c72abb0c9d28b94d963e9c80c7f595aa90b90cb8'


def numeric_record(base, data):
    if sha(data) != '4ca770c193979d1efd6e7338f064027857fb23a65d92ac4cccc5da205010037e':
        raise ValueError('Unknown automaton generation')
    source, expected, _ = iconv_input(base)
    archive = read_bytes(base + '/native-musl-r24-1/guest/artifacts/lib/libc.a')
    if sha(archive) != expected:
        raise ValueError('Changed native libc')
    member = proof.archive_member(archive, 'exp_data.o')
    if sha(member) != '1fa9ecad929625d15cfbae681e4f7520cb9285015235409e699254d4ec2c4854':
        raise ValueError('Changed exponential table member')
    row, section = placement(data, member, 'exp_data.o')
    scratch = tempfile.TemporaryDirectory()
    try:
        info = verified_musl(source)
        root = extract(source, scratch.name)
        rule = numeric_claims(info, root, scratch.name)['exp_data.lo', '__exp_data']
    finally:
        scratch.cleanup()
    if len(rule['reconstruction']) != 2160 or rule['reconstruction_sha256'] != section:
        raise ValueError('Changed exponential table')
    candidate, = data_candidates(data)
    if candidate['objects'] != ['__exp_data'] or candidate['file_offset'] != 332505:
        raise ValueError('Unexpected automaton candidate')
    claim = dict(rule, kind='table', artifact_sha256=sha(data),
                 input=dict(name=row['input'], data=member, sha256=sha(member)),
                 layout=dict(element_size=8, count=270,
                             fields=[dict(name='numeric word', offset=0, size=8, kind='numeric')]))
    record = proof.prove(data, candidate, claim, [row])
    if record['status'] != 'proven':
        raise ValueError('Unverified exponential table')
    record.update(archive_sha256=expected, input_section_sha256=section, recipe=rule['recipe'])
    return strip_record(record)


def execution_inputs(base, root, args):
    stored = manifest(base, BUILD + '/guest/rtl-audit.json', AUDIT)
    fresh, outputs = rtl.verify(base, base + '/' + BUILD, 231)
    failed = [v['name'] for v in fresh['artifacts'] if not v['passed']]
    if stored != fresh or fresh['diagnostics'] or failed != ['genautomata']:
        raise ValueError('Changed initial automaton audit')
    data = outputs['genautomata']
    record = elf_record('genautomata', data, 2, ['main'], [numeric_record(base, data)])
    if not record['passed']:
        raise ValueError('Unverified automaton generator ELF')
    log = headers.joined_log(pinned(base + '/seed-23/build.log', LOG).decode())
    invocation = 'toolchain_run_gen.py build/genautomata ' + args + ' insn-conditions.md > tmp-automata.c'
    if log.count(invocation) != 1 or log.count('move-if-change tmp-automata.c ' + FILE) != 1:
        raise ValueError('Changed automaton recipe')
    files = rtl.machine_files(base)
    files['genautomata'] = outputs['genautomata']
    files['insn-conditions.md'] = headers.condition_table(base)
    files['layout.c'] = tp.checked('layout.c', rtl.read_bytes('/repo/guest/md-headers.c'))
    files['layout.h'] = tp.checked('layout.h', ('static const char recorded_root[] = "' + root + '";\n').encode())
    return files, dict(arguments=args, build_audit=AUDIT, reference=REFERENCE, record=record)


def execute_steps(args):
    return [
        ['RTLLOG', ': > layout.log && : > run.log', 'layout.log run.log'],
        ['RTLLAYOUT', '/usr/bin/gcc -O2 -static -no-pie /src/repro/layout.c -o layout 2> layout.log'
         ' && ./layout build/genautomata 2>> layout.log', 'layout layout.log'],
        ['RTLGENERATE', 'build/genautomata ' + args + ' insn-conditions.md > ' + FILE + ' 2>> run.log',
         FILE + ' run.log']]


def execution_audit(base, outputs):
    return rtl.execution_audit(outputs, REFERENCE)
