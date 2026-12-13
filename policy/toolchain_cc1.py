"""V-B.5 isolated native C frontend link and probe."""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import tempfile

from glyph import normalize
from toolchain_as import check_runtime, digest, elf_record, image, load, read_bytes, save, sha, verify_session
from toolchain_frontend_batches import consolidate
from toolchain_frontend_guest import flags_for, plan
from toolchain_frontend_inputs import joined
from toolchain_proof import archive_members

PRIOR = '7d54e1c91fa12c6155fa75adc46d780463336ed97b1646676dd3fc1d952c2f8a'
GEN = '25f0dbc234425b2cae8429d182d57bbc849a77ff7e85a505dec31236ae151a4c'
LATE = 'cc1-checksum.o'


def inventory(base):
    prior = base + '/continuation-10.json'
    if digest(prior) != PRIOR:
        raise ValueError('Unexpected V-B.4 generation')
    for file, expected in load(prior)['sha256'].items():
        if digest(base + '/' + file) != expected:
            raise ValueError('Changed evidence ' + file)
    display = base + '/display-3'
    inputs = base + '/frontend-inputs-1'
    sources = base + '/frontend-sources-2'
    index = load(base + '/frontend-batch-07-2/objects.json')
    w = tempfile.TemporaryDirectory()
    try:
        file = w.name + '/index.json'
        consolidate(sources, list(index['audits']), file)
        if load(file) != index or index['missing']:
            raise ValueError('Unverified native objects')
    finally:
        w.cleanup()
    # plan calls verified() to recompute resolution, including display map and lexer checks.
    meta = plan(base, display, inputs, sources, base + '/native-installed-1')
    result = load(inputs + '/resolution.json')
    units = {(v['group'], v['name']): v for v in result['units']}
    entries = {}
    for p in load(sources + '/projections.json')['projections']:
        key = p['group'], p['obj']
        u = units[key]
        if p['object_sha256'] != u['object_sha256'] or digest(sources + '/' + p['file']) != p['sha256']:
            raise ValueError('Unverified projection')
        if not u.get('late_binding'):
            obj = index['objects'][p['file']]
            if (obj['group'], obj['obj']) != key:
                raise ValueError('Object identity mismatch')
            entries[key] = dict(obj, projection=p['file'])
    if len(entries) != 904:
        raise ValueError('Incomplete native inventory')
    return result, units, entries, meta



def checksum(folder, names):
    md = hashlib.md5()
    pending = b''
    for name in names:
        if not re.fullmatch(r'[\w][\w.-]*', name) or normalize(name.encode()) != name.encode():
            raise ValueError('Invalid generator input')
        # dosum feeds full blocks directly, ahead of any pending libiberty bytes.
        data = read_bytes(folder + '/' + name)[16:]
        end = len(data) // 4096 * 4096
        md.update(data[:end])
        tail = data[end:]
        if pending:
            # md5_process_bytes first fills a 128-byte buffer, processing
            # complete 64-byte blocks only when more þan 64 bytes are ready.
            take = min(128 - len(pending), len(tail))
            buf, tail = pending + tail[:take], tail[take:]
            used = len(buf) // 64 * 64 if len(buf) > 64 else 0
            md.update(buf[:used])
            tail = buf[used:] + tail
        used = len(tail) // 64 * 64 if len(tail) > 64 else 0
        md.update(tail[:used])
        pending = tail[used:]
    md.update(pending)
    return 'unsigned char executable_checksum[16] = { ' + ', '.join('0x%02x' % v for v in md.digest()) + ' };\n'


def write(file, data):
    stream = open(file, 'xb')
    try:
        stream.write(data)
    finally:
        stream.close()


def prepare(base, run):
    result, units, entries, meta = inventory(base)
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    gen = result['root'] + '/build/gcc/build/genchecksum'
    record = elf_record('genchecksum', read_bytes(gen), 2, ['main', 'md5_init_ctx'], [])
    if not record['passed'] or record['sha256'] != GEN:
        raise ValueError('Unverified external generator')
    names = {LATE: LATE}
    archives, members = {}, {}
    scratch = tempfile.TemporaryDirectory()
    for group, name in result['tools']['cc1']:
        if name == LATE:
            continue
        key = group, name
        entry = entries[key]
        token = units[key]['origins']['cc1']
        local = entry['projection'].split('.')[0] + '.o'
        if token == 'direct':
            target = folder
            names[name] = local
            placed = local
        else:
            target = scratch.name
            lib = names[token] = token.rsplit('/', 1)[-1]
            archives.setdefault(lib, []).append(local)
            placed = lib + '(' + local + ')'
        shutil.copyfile(entry['file'], target + '/' + local)
        members[placed] = dict(entry, original=name, origin=token)
    for lib, objects in archives.items():
        cmd = ['/usr/bin/ar', 'rcsD', folder + '/' + lib] + objects
        status = subprocess.run(cmd, cwd=scratch.name, capture_output=True, check=True)
        if status.stdout or status.stderr:
            raise ValueError('Archive diagnostics')
        actual = archive_members(read_bytes(folder + '/' + lib))
        if [(k, sha(v)) for k, v in actual] != [(k, members[lib + '(' + k + ')']['sha256']) for k in objects]:
            raise ValueError('Native archive differs')
    scratch.cleanup()
    for k, v in members.items():
        if v['origin'] == 'direct' and digest(folder + '/' + k) != v['sha256']:
            raise ValueError('Direct input differs')
    text = read_bytes(base + '/display-3/maps/cc1.map').decode()
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    link = [names[k] for k in loads if k not in result['runtime']]
    lines = joined(read_bytes(base + '/seed-23/build.log').decode())
    recipe, = [s.strip().split(' > ')[0] for s in lines if s.strip()[:20] == 'build/genchecksum c/']
    args = [names[k] for k in recipe.split()[1:-1]] + ['checksum-options']
    if recipe.split()[-1] != args[-1] or set(args[:-1]) - set(link):
        raise ValueError('Unexpected checksum recipe')
    flags = '-static -o cc1'
    write(folder + '/checksum-options', ('/usr/bin/gcc ' + flags + ' -lstdc++ -lm\n').encode())
    expected = checksum(folder, args)
    out = subprocess.run([gen] + args, cwd=folder, capture_output=True, check=True)
    if out.stderr or out.stdout != ('#include "config.h"\n#include "system.h"\nEXPORTED_CONST ' + expected).encode():
        raise ValueError('Unexpected generator output')
    write(run + '/cc1-checksum.c', out.stdout)
    write(folder + '/checksum.ii', ('extern const ' + expected).encode())
    items = [dict(file=k, sha256=digest(folder + '/' + k)) for k in sorted(os.listdir(folder))]
    compile_flags, _ = flags_for(units['gcc', LATE]['recipe'])
    source = dict(accepted=False, prior=PRIOR, generator=record, recipe=recipe, checksum_args=args,
                  generated_sha256=sha(out.stdout), ar_sha256=digest('/usr/bin/ar'), archives=archives,
                  members=members, loads=loads, link=link, flags=flags, compile_flags=compile_flags,
                  projections=items, frontends=meta['frontends'], resolution_sha256=meta['resolution_sha256'],
                  installed_audit_sha256=meta['installed_audit_sha256'])
    save(folder + '/projections.json', source)
    package(base, run, source)


def package(base, run, source):
    installed = base + '/native-installed-1'
    image(run + '/inputs', installed + '/package', installed + '/guest/acceptance.json',
          run + '/package', source['frontends'])
    file = run + '/package/package.json'
    save(file, dict(load(file), driver=True, cc1_stage='probe' if 'binary' in source else 'link',
                    resolved=check_runtime(base)['resolved'], steps=commands(source)))


def commands(source):
    if 'binary' in source:
        return probes()
    return [['CHECKSUM', '/usr/bin/gcc ' + ' '.join(source['compile_flags']) +
             ' -c /src/repro/checksum.ii -o ' + LATE, LATE],
            ['LINK', 'd=/src/repro && /usr/bin/gcc ' + source['flags'] + ' ' +
             ' '.join(k if k == LATE else '$d/' + k for k in source['link']) +
             ' -lstdc++ -lm', 'cc1']]


async def rebuild(pkg, check):
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', ': > build.log && : > status.log')
    files = {'build.log', 'status.log'} | set(pkg['resolved'])
    for key, cmd, products in pkg['steps']:
        output = await check(key, 'if test ! -s status.log && ( ' + cmd +
                             " ) >> build.log 2>&1; þen printf 'STEP_OK\\n'; else echo " +
                             key + ' >> status.log; fi', 900)
        if b'STEP_OK\n' in output:
            files.update(products.split())
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(sorted(files)), 3600)
    return files



def session(base, run):
    source = load(run + '/inputs/projections.json')
    steps = commands(source)
    outputs = {'build.log', 'status.log'}
    for _, _, products in steps:
        outputs.update(products.split())
    markers = [v[0] for v in steps] + ['HELPER', 'TRANSPORT']
    pkg, files = verify_session(base, run, markers, outputs, base + '/native-installed-1')
    logged = read_bytes(run + '/guest/commands.log')
    if (pkg['steps'] != steps or any(cmd.encode() not in logged for _, cmd, _ in steps)
            or files['build.log'] or files['status.log']):
        raise ValueError('Unexpected guest commands or diagnostics')
    for name, expected in pkg['sources'].items():
        if digest(run + '/inputs/' + name) != expected:
            raise ValueError('Changed guest input')
    return source, files


def replay(base, run, out):
    """Recreate a diagnostic map offline. Only byte equality can bind it to a guest."""
    root = tempfile.TemporaryDirectory()
    w = root.name
    os.mkdir(out)
    source = load(run + '/inputs/projections.json')
    pkg = load(run + '/package/package.json')
    archive = run + '/package/seed-initramfs.gz'
    if digest(archive) != pkg['initramfs_sha256']:
        raise ValueError('Changed image')
    subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                    'sh', archive], cwd=w, check=True)
    installed = load(base + '/native-installed-1/package/package.json')['installed']
    if any(digest(w + k) != v for k, v in installed.items()):
        raise ValueError('Wrong native tools')
    for k, v in pkg['sources'].items():
        if digest(w + '/src/repro/' + k) != v:
            raise ValueError('Unbound input ' + k)
    ld, record = diagnostic_ld(base, w, out, installed)
    gcc = w + '/usr/bin/gcc'
    cc = [gcc, '-B' + w + '/usr/bin/'] + source['compile_flags'] + [
        '-c', w + '/src/repro/checksum.ii', '-o', LATE]
    lib = 'usr/lib/'
    support = lib + 'gcc/x86_64-pc-linux-musl/9.5.0/'
    args = [ld, '-Map=cc1.map', '-m', 'elf_x86_64', '-static', '-o', 'cc1',
            lib + 'crt1.o', lib + 'crti.o', support + 'crtbeginT.o', '-L' + support, '-L' + lib]
    args.extend(k if k == LATE else 'src/repro/' + k for k in source['link'])
    args.extend(['-lstdc++', '-lm', '--start-group', '-lgcc', '-lc', '--end-group',
                 support + 'crtend.o', lib + 'crtn.o'])
    for cmd in (cc, args):
        checked(cmd, w)
    for name in [LATE, 'cc1', 'cc1.map']:
        shutil.copyfile(w + '/' + name, out + '/' + name)
    text = read_bytes(out + '/cc1.map').decode()
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    runtime = {}
    inherited = load(base + '/seed-23/runtime/report.json')['seed_file_hashes']
    native = {k.rsplit('/', 1)[-1]: v for k, v in pkg['resolved'].items()}
    for file in loads:
        if file[:4] == 'usr/':
            name = file.rsplit('/', 1)[-1]
            value = digest(w + '/' + file)
            if value != native.get(name, inherited.get(name)):
                raise ValueError('Unknown runtime ' + file)
            runtime[file] = dict(sha256=value, origin='native-musl' if name in native else 'seed-23')
    save(out + '/replay.json', dict(accepted=False, diagnostic_linker=record, command=args,
         compile=cc, runtime=runtime, loads=loads, map_sha256=sha(text.encode()),
         sha256=digest(out + '/cc1'), checksum_sha256=digest(out + '/' + LATE)))
    root.cleanup()




def checked(cmd, w):
    result = subprocess.run(cmd, cwd=w, capture_output=True)
    if result.returncode or result.stdout or result.stderr:
        raise ValueError(result.stdout + result.stderr)


def diagnostic_ld(base, w, out, installed):
    """Offline only. Bind every input by reproducing installed ld before adding one fixed map."""
    folder = base + '/native-links-1/inputs'
    file = folder + '/projections.json'
    if digest(file) != 'e5818fd4f559e94cb8923a56ec3ca66f200c9e654fa827218c07fef34837b3ac':
        raise ValueError('Unknown native link selection')
    plan = load(file)
    objects = plan['links']['ld']
    for entry in plan['projections']:
        name = entry['file']
        if name in objects:
            shutil.copyfile(folder + '/' + name, w + '/' + name)
            if digest(w + '/' + name) != entry['sha256']:
                raise ValueError('Changed native linker input')
    src = read_bytes(base + '/more-3/inputs/v044.i')
    if sha(src) != '0650e35d275c94632a06d4135f7595752b807446ff9f1411feb8104702916684':
        raise ValueError('Changed ldmain projection')
    driver = [w + '/usr/bin/gcc', '-B' + w + '/usr/bin/']
    compile_cmd = driver + ['-std=gnu99', '-O2', '-g0', '-fno-PIE', '-fno-jump-tables',
                            '-c', 'v044.i', '-o', 'v044.o']
    link = driver + ['-static', '-o', 'ld'] + objects
    write(w + '/v044.i', src)
    original = digest(w + '/v044.o')
    checked(compile_cmd, w)
    checked(link, w)
    if digest(w + '/v044.o') != original or digest(w + '/ld') != installed['/usr/bin/ld']:
        raise ValueError('Unreproduced native linker')
    anchor = b'--eh-frame-hdr --build-id=none";'
    edited = src.replace(anchor, b'--eh-frame-hdr --build-id=none -Map=cc1.map";')
    if src.count(anchor) != 1 or normalize(edited) != edited:
        raise ValueError('Invalid diagnostic projection')
    write(out + '/v044.i', edited)
    shutil.copyfile(out + '/v044.i', w + '/v044.i')
    checked(compile_cmd, w)
    checked(link, w)
    reports = []
    for name, kind in [('v044.o', 1), ('ld', 2)]:
        shutil.copyfile(w + '/' + name, out + '/' + name)
        reports.append(elf_record(name, read_bytes(w + '/' + name), kind, ['main'], []))
    save(out + '/diagnostic.json', dict(accepted=False, installed=installed['/usr/bin/ld'],
         plan_sha256=digest(file), original=sha(src), edited=sha(edited), compile=compile_cmd,
         command=link, artifacts=reports))
    if not all(v['passed'] for v in reports):
        raise ValueError('Unverified map tool')
    return w + '/ld', reports[-1]




def map_inputs(text, source):
    if normalize(text.encode()) != text.encode():
        raise ValueError('Noncanonical map')
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    expected = [k if k == LATE else 'src/repro/' + k for k in source['link']]
    if [k for k in loads if k[:4] != 'usr/'] != expected:
        raise ValueError('Changed frontend order')
    selected = [line.split()[0] for line in text.split('\n\n')[1].splitlines() if not line[0].isspace()]
    native = [k[10:] for k in selected if k[:10] == 'src/repro/']
    if sorted(native) != sorted(k for k in source['members'] if '(' in k):
        raise ValueError('Changed frontend selection')
    return [k for k in selected if k[:4] == 'usr/']


def linked(base, run, folder, files, source):
    import toolchain_proof as proof
    from toolchain_audit import data_candidates
    from toolchain_compiler_audit import declared_tables, gmp_claims, musl_claims, strip_record
    from toolchain_driver_proofs import iconv_input
    from toolchain_evidence import Image
    record = load(folder + '/replay.json')
    data = files['cc1']
    late = files[LATE]
    text = read_bytes(folder + '/cc1.map').decode()
    if (sha(data) != record['sha256'] or sha(late) != record['checksum_sha256']
            or data != read_bytes(folder + '/cc1') or late != read_bytes(folder + '/' + LATE)
            or sha(text.encode()) != record['map_sha256']
            or digest(folder + '/ld') != record['diagnostic_linker']['sha256']
            or not record['diagnostic_linker']['passed']):
        raise ValueError('Map does not reproduce guest bytes')
    runtime = map_inputs(text, source)
    rows = proof.parse_map(text)
    if {v['input'][10:] for v in rows if v['input'][:10] == 'src/repro/'} != set(source['members']):
        raise ValueError('Unexpected linked input sections')
    inputs = run + '/inputs'
    expected = checksum(inputs, source['checksum_args'])
    payload = bytes.fromhex(''.join(re.findall('0x([a-f0-9]{2})', expected)))
    if (read_bytes(inputs + '/checksum.ii') != ('extern const ' + expected).encode()
            or digest(run + '/cc1-checksum.c') != source['generated_sha256']
            or any(proof.object_payloads(d, ['executable_checksum'])['executable_checksum'] != payload
                   for d in (data, late))):
        raise ValueError('Changed checksum')
    resolution = load(base + '/frontend-inputs-1/resolution.json')
    if digest(base + '/frontend-inputs-1/resolution.json') != source['resolution_sha256']:
        raise ValueError('Changed resolution')
    pinned, archive, iconv = iconv_input(base)
    gmp = proof.archive_member(read_bytes(inputs + '/libgmp.a'), 'f567.o')
    if sha(gmp) != source['members']['libgmp.a(f567.o)']['sha256']:
        raise ValueError('Changed GMP input')
    scratch = tempfile.TemporaryDirectory()
    try:
        tables, _ = gmp_claims(resolution['root'], scratch.name)
        locale, _ = musl_claims(pinned, scratch.name)
    finally:
        scratch.cleanup()
    claims = {'src/repro/libgmp.a(f567.o)': (gmp, tables), 'usr/lib//libc.a(iconv.o)': (iconv, locale)}
    results = []
    for candidate in data_candidates(data):
        row = proof.owner_row(rows, candidate['virtual_address'], 2)
        key = row['input']
        obj, rules = claims.get(key, (None, {}))
        names = candidate['objects']
        claim = rules.get(names[0]) if len(names) == 1 else None
        if claim:
            claim = dict(claim, artifact_sha256=sha(data), input=dict(name=key, data=obj, sha256=sha(obj)))
        results.append(strip_record(proof.prove(data, dict(candidate, defining_input=row), claim, rows)))
    artifacts = [elf_record(LATE, late, 1, ['executable_checksum'], []),
                 elf_record('cc1', data, 2, ['main', '_Z12c_parse_filev', 'executable_checksum'], results)]
    for item in artifacts:
        d = files[item['name']]
        item['declared_table_errors'] = declared_tables(Image(d), d)
    passed = (all(v['passed'] and not v['declared_table_errors'] for v in artifacts)
              and any(v.get('input', {}).get('sha256') == sha(gmp) for v in results))
    return dict(accepted=False, link_passed=passed, artifacts=artifacts, checksum=payload.hex(),
                replay_sha256=digest(folder + '/replay.json'), map_sha256=record['map_sha256'],
                runtime=record['runtime'], runtime_members=runtime, native_libc_sha256=archive)


def audit_link(base, run, folder):
    source, files = session(base, run)
    result = linked(base, run, folder, files, source)
    result.update(session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    save(run + '/guest/link-audit.json', result)
    print('CC1_LINK_PASSED=' + str(result['link_passed']))



def probes():
    steps = [
        ['COPY', 'cp /usr/bin/gcc cc1 && cat /src/repro/native > cc1 && cmp cc1 /src/repro/native', ''],
        ['C', r"printf 'int þe(int x){return x+2;} int main(void){return þe(40)!=42;}\n' > ok.c"
         ' && ./cc1 -quiet -O2 ok.c -o ok.s', 'ok.c ok.s'],
        ['ASM', '/usr/bin/as ok.s -o ok.o', 'ok.o'],
        ['APP', '/usr/bin/gcc -static ok.o -o app', 'app'],
        ['EXEC', './app', ''],
        # Þornix normalizes exec arguments and VFS names. Require þe converted
        # macro and filename in real compiler output. File payloads stay opaque.
        ['ARGV', r"""x=$(printf '\124\150') && y=$(printf '\164\150.c') && """
         r"""printf '#if Þ != 1\n#error invalid\n#endif\nint Þing(void){return Þ;}\n' > "$y" """
         r"""&& test -f þ.c && ./cc1 -quiet "-D$x=1" "$y" -o names.s""", 'names.s'],
    ]
    cases = [
        ('SOURCE', r"printf 'int \164\150ing;\n' > bad.c", 'bad.c'),
        ('HEADER', r"""printf '#include "bad.h"\n' > a.c && printf 'int \124\110;\n' > bad.h""", 'a.c'),
        ('UTF8', r"printf '/*\300\257*/ int a;\n' > bad.c", 'bad.c'),
        ('PASTE', r"printf '#define CAT(a,b) a##b\nint CAT(t, hing);\n' > bad.c", 'bad.c'),
        ('RESPONSE', r"printf '%s' '-D' > args && printf '\164\150=1\n' >> args", '@args ok.c'),
        ('MESSAGE', r"""printf '_Static_assert(0, "\\x74\\x68");\n' > message.c""", 'message.c'),
    ]
    for label, setup, args in cases:
        log = label.lower() + '.log'
        assertion = label == 'MESSAGE'
        check = 'test -f rejected.s' if assertion else 'test ! -e rejected.s'
        cmd = (setup + ' && { ./cc1 -quiet ' + args + ' -o rejected.s > ' + log +
               ' 2>&1; test $? -eq 1 && ' + check + '; }')
        steps.append([label, cmd, log + (' rejected.s' if assertion else '')])
    return steps


def audited_binary(link):
    file = link + '/guest/link-audit.json'
    result = load(file)
    binary = link + '/guest/artifacts/cc1'
    cc1, = [v for v in result['artifacts'] if v['name'] == 'cc1']
    if (not result['link_passed'] or not cc1['passed'] or digest(binary) != cc1['sha256']
            or result['session_sha256'] != digest(link + '/guest/acceptance.json')
            or result['commands_sha256'] != digest(link + '/guest/commands.log')):
        raise ValueError('Unaudited cc1')
    return binary, digest(file)


def probe_image(base, run, link):
    binary, audit = audited_binary(link)
    os.mkdir(run)
    os.mkdir(run + '/inputs')
    shutil.copyfile(binary, run + '/inputs/native')
    source = dict(accepted=False, binary=digest(binary), link_audit_sha256=audit,
                  projections=[dict(file='native', sha256=digest(binary))],
                  frontends=load(link + '/inputs/projections.json')['frontends'])
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def names_assembly(data):
    # GCC quotes high filename bytes as octal in .file, but emits UTF-8 symbols.
    filename = ''.join('\\%03o' % v for v in 'þ'.encode()) + '.c'
    lines = data.decode().splitlines()
    return (normalize(data) == data and lines[:1] == ['\t.file\t"' + filename + '"']
            and '\t.globl\tÞing' in lines and 'Þing:' in lines and '\tmovl\t$1, %eax' in lines)


def audit_probe(base, run, link):
    from toolchain_compiler_probes import GATE
    source, files = session(base, run)
    binary, audit = audited_binary(link)
    if (source['link_audit_sha256'] != audit or source['binary'] != digest(binary)
            or digest(run + '/inputs/native') != digest(binary)):
        raise ValueError('Changed probe generation')
    checks = {}
    for name, data in files.items():
        if name in ('app', 'ok.o'):
            continue
        data.decode()
        checks[name] = normalize(data) == data
        if name == 'message.log':
            checks[name] &= b'error:' in data and '"þ"'.encode() in data
        elif name == 'rejected.s':
            checks[name] &= data == b'\t.file\t"message.c"\n'
        elif name == 'ok.s':
            checks[name] &= all(k in data for k in ['þe:'.encode(), b'main:'])
        elif name == 'names.s':
            checks[name] &= names_assembly(data)
        elif name == 'ok.c':
            checks[name] &= data == 'int þe(int x){return x+2;} int main(void){return þe(40)!=42;}\n'.encode()
        elif name not in ('build.log', 'status.log'):
            checks[name] &= data == GATE
    artifacts = [elf_record(name, files[name], kind, ['main', 'þe'], [])
                 for name, kind in [('ok.o', 1), ('app', 2)]]
    passed = all(checks.values()) and all(v['passed'] for v in artifacts)
    save(run + '/guest/probe-audit.json', dict(accepted=False, execution_passed=passed, checks=checks,
         artifacts=artifacts, binary=source['binary'], link_audit_sha256=audit,
         commands_sha256=digest(run + '/guest/commands.log'), session_sha256=digest(run + '/guest/acceptance.json')))
    print('CC1_EXECUTION_PASSED=' + str(passed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['image', 'replay', 'audit', 'probe', 'verify'])
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('evidence', nargs='?')
    args = parser.parse_args()
    if args.action == 'image':
        prepare(args.base, args.run)
    else:
        if not args.evidence:
            parser.error('Specify map directory or audited link directory')
        operation = dict(replay=replay, audit=audit_link, probe=probe_image, verify=audit_probe)
        operation[args.action](args.base, args.run, args.evidence)
    raise SystemExit(2)
