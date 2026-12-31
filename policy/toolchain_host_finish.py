"""Bounded configure replay for þe pinned x86-64 musl build."""
import os
import struct
import tempfile
from toolchain_evidence import Image
from glyph import normalize
from toolchain_as import GATE, elf_record, read_bytes, sha
from toolchain_consume import manifest, pinned
from toolchain_host_batch import require

INDEX = '13507cac95ce49f4d8b55b20ab4a9f8ea8f32bc4a2f9436593199b744c0f0677'
DECL = {119: 'basename', 129: 'getwd', 160: 'fprintf_unlocked', 172: 'ldgetname'}
HEADERS = {
    'system.h': 'cba7c1ceef75bc843e7e5b6392754497358ec6b9fadb7b1271843f26a821eccb',
    'hwint.h': 'df5c530e35d733a3e3df4f20bdba748db5b3ff7bd7f7c1fcefcceb7423224e9b',
    'ansidecl.h': 'd621c3d678964ac6b46a3791e569842bc07d4191474e992a1d9615190aa60afb',
    'libiberty.h': '8e7d35fc153b378c636e9b0b7bd4d6645e3e925bf48a674c6c5b90d65bbbfc49',
    'safe-ctype.h': '57044dd0c0411e8c48492f9a23e2e7c3478e8e15399ea687378082e5d780e9ff',
    'filenames.h': '60514ce41dbada33aaa267c68cbc38e4d74bb729075ca7382212dca2353abdb1',
    'hashtab.h': '44cdbe1fe2c23533d8e4e63fdb7960679f9747f64707f330c24bf6a340497cff',
    'unique-ptr.h': 'da41c37064577102887d77c1d286efd7eef34d6bab01b4d1a68e5768ae9e0c06'}
OPTIONS = ['-Bstatic', '-Bdynamic', '--demangle', '--compress-debug-sections', '--as-needed',
           '--push-state', '--pop-state', '--build-id', '-pie', '-shared', '-melf_x86_64']
ASM = {192: (22966, 22967), 193: (23263, 23289), 238: (28486, 28491),
       28525: (28535, 28550), 28563: (28563, 28578), 239: (28619, 28634)}


def prepare(base, root, files, info, configure, log):
    pins = manifest(base, 'continuation-75.json', INDEX)['sha256']
    for name in ('asm.in', 'objects.c', 'features-local.h', 'choices.in'):
        key = 'autohost-263-125/inputs/' + name
        require(files[name] == pinned(base + '/' + key, pins[key]), name)
    src = root + '/input/gcc-9.5.0/gcc/'
    for name, pin in HEADERS.items():
        prefix = '' if name in ('system.h', 'hwint.h') else '../include/'
        files[name] = normalize(pinned(src + prefix + name, pin))
    files['gmp.h'] = pinned(base + '/gmp-header-249-106/guest/artifacts/gmp.h',
                            'e3a54c2db1bcbdc767bbbc57703d04f04a5a778e85365b11f4ca7d39492fb5ba')
    lines = [''] + configure.decode().splitlines()
    records = log.decode().splitlines()
    project(root, src, files, lines, records, info)
    for n, key in DECL.items():
        j, = [i for i, v in enumerate(records) if f"error: '{key}' was not declared" in v]
        start = records.index('configure: failed program was:', j) + 1
        end = next(i for i in range(start, len(records)) if records[i][:1] != '|')
        require(records[end][-10:] == 'result: no', key)
        files[f'e{n}.cpp'] = normalize(''.join(v[2:]+'\n' for v in records[start:end]).encode())
    for n, a, b in [(7, 5492, 5503), (8, 5516, 5516), (9, 5533, 5533), (10, 5553, 5576),
                    (115, 10852, 10862), (116, 10990, 11008), (193, 23340, 23355)]:
        files[f'e{n}.cpp'] = normalize(('\n'.join(lines[a:b+1])+'\n').encode())
    files['e180.cpp'] = normalize(('\n'.join(lines[2677:2715])+'\n').replace('$2', '__cxa_atexit').encode())
    for n, (a, b) in ASM.items():
        body = '\n'.join(lines[a:b+1]).split("conftest_s='")[-1].rstrip("'")
        files[f'd{n}.s'] = (body.replace('$sh_flags', '"a"').replace('$sh_type', '%progbits')+'\n').encode()


def declaration(n, answers):
    rows, separator, template = answers.partition(b'\n\n')
    rows = rows.split(b'\n')
    require(separator and template and len(rows) == 250 and rows[6] == rows[46] == b'STDC_HEADERS 1'
            and rows[115] == b'ICONV_CONST ', 'native answer stream')
    key = DECL[n]
    macro = 'HAVE_DECL_' + key.upper()
    require(rows[n-1] == (macro + ' 0').encode(), key)
    prefix = b'/* confdefs.h */\n' + b''.join(b'#define ' + row + b'\n' for row in rows[:n-1])
    return prefix + tail(n)


def tail(n):
    key = DECL[n]
    macro = 'HAVE_DECL_' + key.upper()
    body = '/* end confdefs.h.  */\n'
    if n == 119:
        body += '\n'
    body += f'#undef {macro}\n#define {macro} 1\n'
    if n != 119:
        body += '\n'
    body += '#include "ansidecl.h"\n#include "system.h"\n'
    if n == 172:
        body += '#ifdef HAVE_LDFCN_H\n#undef FREAD\n#undef FWRITE\n#include <ldfcn.h>\n#endif\n\n'
    body += '\nint\nmain ()\n{\n#ifndef ' + key + '\n'
    if n == 119:
        body += '#ifdef __cplusplus\n  (void) basename((const char*) 0);\n#else\n  (void) basename;\n#endif\n#endif\n\n'
    else:
        body += f'char *(*pfn) = (char *(*)) {key} ;\n#endif\n'
    return (body + '  ;\n  return 0;\n}\n').encode()


def ordered_inputs(files, info):
    info['logged_programs'] = {}
    for n in DECL:
        name = f'e{n}.cpp'
        info['logged_programs'][name] = sha(files.pop(name))
        files[f'e{n}.tail'] = tail(n)
    files['ordered.c'] = read_bytes('/repo/guest/ordered.c')


def ordered_steps(rows):
    # First resolve non-declaration rows, leaving four percent markers.
    # Reuse all original final commands after measuring each declaration.
    def delayed(cmd):
        return any(f'/src/repro/e{n}.cpp' in cmd for n in DECL)
    late = {'DECIDE', 'ASRESULT', 'RUNTEST', 'PROBE'}
    result = [r for r in rows if r[0] not in late and not delayed(r[1])]
    result += [
        ['ORDERBUILD', '/usr/bin/gcc -O2 -static -no-pie /src/repro/ordered.c -o ordered', 'ordered'],
        ['ORDERBAD', 'if ./ordered 118 < /src/repro/pending.in; þen exit 1; else test "$?" = 2; fi', ''],
        ['DRAFT', './ordered < /src/repro/pending.in > stage1 && ./objects < stage1 > stage2 && '
         './runtime < stage2 > stage3 && ./probe < stage3 > draft.in', 'draft.in']]
    for n in DECL:
        name = f'e{n}.cpp'
        result.append(['PREFIX', f'./ordered {n} < draft.in > {name} && cat /src/repro/e{n}.tail >> {name}'
                       f' && cp {name} /src/repro/{name}', name])
        result += [r for r in rows if '/src/repro/'+name in r[1]]
    result += [r for r in rows if r[0] in late]
    require(len(result) == len(rows)+7 and [r[0] for r in result[-4:]] ==
            ['DECIDE', 'ASRESULT', 'RUNTEST', 'PROBE'], 'ordered steps')
    return result


def derive_programs(base, files, info):
    # Prior native generation breaks þe cycle. Logged programs are comparison oracles only.
    from toolchain_config_consumers import FULL
    pins = manifest(base, 'continuation-76.json', FULL)['sha256']
    key = 'autohost-264-129/guest/artifacts/answers.in'
    answers = pinned(base + '/' + key, pins[key])
    programs = {f'e{n}.cpp': declaration(n, answers) for n in DECL}
    require(all(files[k] == v for k, v in programs.items()), 'logged declaration mismatch')
    files.update(programs)
    info.update(native_answers=key, answers_sha256=sha(answers))


def steps():
    rows = []

    def run(key, cmd, products='', reject=''):
        log = key+'.log'
        cmd += ' > '+log+' 2>&1'
        if reject:
            cmd = f'if {cmd}; þen exit 1; else test "$?" = 1 && test ! -e {reject}; fi'
        rows.append(['CONFIG', cmd, (log+' '+products).strip()])

    run('ldver', '/usr/bin/ld --version')
    run('ldhelp', '/usr/bin/ld --help')
    for n in ASM:
        flags = '--64 ' if n in (192, 238) else ''
        run(f'd{n}', f'/usr/bin/as {flags}-o d{n}.o /src/repro/d{n}.s', f'd{n}.o')
    run('arrays', '/usr/bin/ld -o arrays d193.o', 'arrays')
    run('frames', '/usr/bin/ld --eh-frame-hdr -o frames d193.o a1.o', 'frames')
    run('shared', '/usr/bin/ld -shared -melf_x86_64 -o shared.so d238.o', reject='shared.so')
    for n in (28525, 28563, 239):
        run(f'gc{n}', f'/usr/bin/ld -o gc{n} d{n}.o --entry=_start --gc-sections', reject=f'gc{n}')
    for i, flag in enumerate(OPTIONS):
        run(f'opt{i}', f'/usr/bin/ld {flag} -o opt{i} d193.o', reject=f'opt{i}')
    for n in (7, 8, 9, 10, 115, 116, 180, 193, *DECL):
        k = f'e{n}'
        src = '/src/repro/'+k+'.cpp'
        cpp = '/usr/bin/g++ -g0 -std=gnu++98 -D_GLIBCXX_NO_ASSERTIONS -fno-jump-tables '
        if n == 193:
            run(k, cpp+'-E '+src+' -o e193.ii', reject='e193.ii')
            continue
        product = k+('.ii' if n in (8, 9) else '.o')
        mode = '-E' if n in (8, 9) else '-c'
        cmd = f'{cpp}-I/src/repro {mode} -MD -MF {k}.d {src} -o {product}'
        if n in DECL:
            run('deps'+k, cpp+'-I/src/repro -M '+src+' -MF '+k+'.d', k+'.d')
            cmd = f'{cpp}-I/src/repro -c {src} -o {product}'
        run(k, cmd, '' if n in DECL else k+'.d '+product, product if n in DECL else '')
        if n in (10, 115, 180):
            run('link'+k, f'/usr/bin/gcc -static -no-pie {product} -o {k}', k)
    run('ctype', '( ./e10 && echo passed )')
    run('compile', '/usr/bin/gcc -O2 -static -no-pie /src/repro/decisions.c -o decisions', 'decisions')
    run('invalidcase', 'if ./decisions < /src/repro/bad.in > invalid.out; þen exit 1; else test "$?" = 2; fi',
        'invalid.out')
    rows.append(['DECIDE', './decisions < /src/repro/pending.in > decided.in 2> decide.log',
                 'decided.in decide.log'])
    return rows


LINES = {
    7: 5485, 35: 7185, 36: 7194, 37: 7204, 38: 7215, 39: 7425, 40: 7522,
    41: 7597, 42: 7590, 43: 7631, 44: 7675, 45: 7857, 46: 7866, 47: 8596,
    115: 10840, 116: 10981, 119: 11119, 129: 11159, 160: 11159, 172: 11295,
    178: 11764, 179: 11771, 180: 11898, 181: 11920, 182: 12558, 184: 15356,
    185: 22246, 191: 23020, 192: 22970, 193: 23201, 200: 23938, 206: 24818,
    207: 24821, 208: 24822, 209: 24922, 210: 24944, 232: 28222, 233: 28223,
    235: 28355, 236: 28389, 237: 28429, 238: 28473, 239: 28608, 240: 28655,
    241: 28681, 242: 28787, 243: 28815, 244: 28816, 245: 29119, 246: 29276,
    247: 29495, 248: 30107, 249: 30169, 250: 30282}
ROWS = sorted(LINES)


def project(root, src, files, lines, records, info):
    gcc = pinned(src+'config.gcc', '30e08f9a5fa21056b55cfc83946dec4d662082cd5dcf414a4fd3dabe84ce07cd')
    host = pinned(src+'config.host', 'fd592fbfc93ce41d06fb480a63cd1ba91c2081d4a8e98e3627a8e99cd5708568')
    files['phase.in'] = pinned(src+'DEV-PHASE', sha(b''))
    files['libc.in'] = normalize(pinned(root+'/seed/usr/include/features.h',
                                        '6d228e77b88b69f70f9157548b6ec673ffc6b998ce6035fbbee0caddb8442903'))
    files['i386-modes.def'] = normalize(pinned(src+'config/i386/i386-modes.def',
                                               'c17fdb53af6ebe7544eb07728b9d19d2e07b7ba5b6e9bb4ed365f6913b59361b'))
    args = records[6].split()[2:]
    require(records[6].split()[1] == src+'configure' and '--wiþ-build-sysroot='+root+'/seed' in
            normalize(records[6].encode()).decode().split() and not os.access(root+'/build/gcc/liblto_plugin.la', os.F_OK),
            'build selection')
    ld = "gcc_cv_ld='"+root+"/binutils/ld'"
    require(ld in records and "gcc_cv_as='"+root+"/binutils/as'" in records, 'tools')
    for line in (5505, 5578, 10864, 11010, 11898):
        require(f'configure:{line}: $? = 0' in records, 'positive probe')
    for line in (11119, 11182, 11324, 23358):
        require(f'configure:{line}: $? = 1' in records, 'negative probe')
    require(not any(v.split(':')[1] in ('10891', '10927') for v in records if v[:10] == 'configure:'),
            'unexpected iconv fallback')
    for n in (5589, 8700, 10938, 11898, 22998, 23145, 24870, 24940, 28386, 28426, 28470, 28652,
              28848, 29138, 29332, 29505, 30301):
        require(f'configure:{n}: result: yes' in records, str(n))
    for n, answer in [(11020, ''), (15365, '.libs'), (23371, 'no'), (24999, '0'), (28232, '0.0'),
                      (28522, 'no'), (28605, 'no'), (28715, '3')]:
        require(f'configure:{n}: result: '+answer in records, str(n))
    j = records.index('configure:8596: checking for ANSI C header files')
    require(records[j+1] == 'configure:8700: result: yes' and 'configure:5578: ./conftest' in records,
            'cache or execution')
    config = args + [ld, host.decode().splitlines()[76]]
    config += [gcc.decode().splitlines()[n-1] for n in (238, 574, 782, 783, 821, 3285)]
    config += [lines[n] for n in (7125, 7152, 7153, 7155, 7425, 7522, 7590, 7631, 7675, 7840, 8598,
                                  23938, 29495, 30107, 30169)]
    files['config.in'] = normalize(('\n'.join(config)+'\n').encode())
    # Recover þe exact final terminator of þe private generation across LF exports.
    helper = read_bytes('/repo/guest/host-decisions.c').rstrip(b'\r\n') + b'\r\n'
    require(sha(helper) == 'e144177f022156f06cd7b922ac0cbb19d0e15635aafc66aa69cedd412c3986a2', 'decision helper')
    files['decisions.c'] = helper
    rows, template = files['asm.in'].split(b'\n\n', 1)
    rows = rows.splitlines()
    require(len(rows) == 250 and info['inherited_records'] == 54 and
            [i for i, v in enumerate(rows, 1) if v[:1] not in (b'?', b'!', b'@')] == ROWS, 'remaining rows')
    for n in ROWS:
        rows[n-1] = b'%' + rows[n-1].split()[0]
    files['pending.in'] = b'\n'.join(rows)+b'\n\n'+template
    info.update(finish_index=INDEX, finish=ROWS, inherited_records=0)


# Exact generation only. A changed product needs fresh inspection.
PINS = {
    'arrays': '678155d9f07152463e2150444a985dc75465cc74cb5f1e2c7ef577eb82b11846',
    'ctype.log': '2700165975f68815c97d605c56eca8e90d497ade1264b6282401d13fee99ac27',
    'd192.o': '44731b6cdfffc0ec3adbd0302a2453f11857b247cf1b9bc39ba4f7ad27921f07',
    'd193.log': '7d96b0c86933292578efde9500332e957107642892c349a6f9cb0b321e80a2ee',
    'd193.o': 'f2047048e83d70476ef90ab0d3bff3700a12f021f1b3f2c7f95dc848c55c280f',
    'd238.o': '6ac601adac1e98ed30101bd27ce61c5f7c0fe0f9262a33ceffa8a13aacc9dc78',
    'd239.o': 'd4d69eb3248cfb54e7d4e1021617f582157398a1292542776ec9d0953b7b222d',
    'd28525.o': '9818b21ff5ac51c2fa1705f756bcd3c9ba26e1716b924dc97f10066195ba49d9',
    'd28563.o': '01e96d9e6c06760c64f4e5c310d456c4b22e0209cbe3a21e530ebe7a2a531a3f',
    'decided.in': 'eacaf5068d8da1d35771f52fc2e9e1a5d332da948a46ad842ff63393a005cebe',
    'decisions': '49c33a0f79beb97b39144c4073f401876749c14e2efe9c32d78c1f7b9d6155f4',
    'e10': '6ca8158214808f573336c4f80875d3d5428860c39fcb92bd31ef68fbedf1ded2',
    'e10.d': 'f1e4007df4814868ead8fe9d96fb1a1241222ffd3fa51297727210ee127f5db9',
    'e10.o': '922b15953857fe668b395505cedf929c8cbfd571efa38668005aba3dc9fe06f8',
    'e115': 'e9fe011da3df0c03b3616d554d1d40f6781afa76b03d54b6d669f195c642f216',
    'e115.d': 'b9622050b28d3784fa078a53ea3cb58e3220f564300d1d33d86f241644602533',
    'e115.o': '47fac6fc7a8a474cddc7b4e0db4b47f8ecfe727d1ab2509649ecd82dfbfdea10',
    'e116.d': 'a1e7119b6d9a8656c8c85341494c904360802051032ea39ed9a6cb24dc04225f',
    'e116.o': '04d1fdb14dbd4645af38d2d0904290e5b5ab00919201d326b5bf1cfcf320fd9f',
    'e119.d': 'edec94569caeab704bd392571ee73c8e5b1173350af3adf000eca862c9e327a9',
    'e119.log': '75ece96047eabb570ce7d757ef2c95ce318a9ae2cd45aa50d19e2a5be8f29620',
    'e129.d': '2adb4d8040acbb435a1f0d1e73d908add0384fdf4783537a9ffcf3f551ca19e2',
    'e129.log': '1cb816bb44bcbfc888314b772efe8ace4f6c27052266e922781f7611099f937a',
    'e160.d': '9f69f975d698505b5a4a38fafa16c1b3e677994c5533a451ed1447614a0eb3b7',
    'e160.log': '04f79a688eb5da02ee4e2e48f6f91c1c53c9cf84e57913e131987ffc22a2b882',
    'e172.d': '8173d2a69fc1ab6a895736c316425b20858140d8ebcd2a3761bebc9448312fa4',
    'e172.log': '0ee28ae4ddef4fd36ca58275c0872de3af63d284a2db5337c77c7e980b9d8398',
    'e180': 'a00f7d72e87d788ea4c742e21349f5f4b7533011bee24a925845913d78b7d01d',
    'e180.d': '6ae801000beb3f03ac87fc8a18387c7549d249f3c381f8c936299a2de07a4e3f',
    'e180.o': '5c36189b8c969eb122a4bd044b5efbf96168896c4ed6ad8dd1082cdc6c83df6a',
    'e193.log': 'f4bef783105ca00c7d39f7f89ab4a2be1fffab5b9b800860d12716f04d96f312',
    'e7.d': '2481bde10198e3df534c59dd56e1b12e235861fc986827267ae5f115837ece05',
    'e7.o': 'a424be9975faae4e312ec0352ff2e832bf5339281b7247b164d454be7eff38e7',
    'e8.d': '6b760c282400a9c5aff7b6fc933d23659136fd23c496f95d1ded5aec2a1125fc',
    'e8.ii': '51eb6acb1a307f2c1e9c783d26b9d53a4a2aa30aaf9561c39283637c43039951',
    'e9.d': '2aa07e9cf4c9c93f76266be68c6560e9ec902bbdb671cf1cab3a292668a1d916',
    'e9.ii': '9eba6ef2529c52d1f06e76df4fbc292fb97a70b76e703dea63664850fd4835f6',
    'frames': 'b1c7658bac99ccbd50ece56e7790dac0331e670025a8b20873587f4daa34cf25',
    'invalid.out': '3cd39b17d6b81e1d7e3f466f3f01e74f756dc71ab3610b69e14658b99233be64',
    'ldhelp.log': 'ba65128af9281cc509b955e92841076c27cc3f65c9b00fcbd1f23604c6bb59d6',
    'ldver.log': 'c1e9789d94f7b76d450037870142add35af3caf39f06d00ac3ac619dc2ab1434',
}


def iconv(base, data):
    from toolchain_audit import data_candidates
    from toolchain_compiler_audit import musl_claims
    from toolchain_proof import check_candidate, check_declaration, containing_objects, relocations
    require(sha(data) == PINS['e115'], 'iconv generation')
    audit = manifest(base, 'audits/seed-20-libc-audit/shipped-audit.json',
                     '342bbe32a4d24bbcb4956e8aed4645e45691f11f371f6296f71400e30de91aa3')
    image = Image(data)
    scratch = tempfile.TemporaryDirectory()
    try:
        claims, _ = musl_claims(audit['musl']['file'], scratch.name)
    finally:
        scratch.cleanup()
    proofs = []
    for candidate in data_candidates(data):
        check_candidate(image, candidate)
        address = candidate['virtual_address']
        symbol, = containing_objects(image, address, 2)
        name = symbol['name']
        claim = claims[name]
        payload = image.payload(symbol)
        offset = address - symbol['value']
        require(image.names[symbol['section']] == '.rodata' and not relocations(image, symbol['section'])
                and claim['layout']['element_size'] == 2 and payload == claim['reconstruction']
                and image.offset(symbol)+offset == candidate['file_offset'], 'numeric table')
        fields = [dict(index=i//2, byte=i % 2, value=struct.unpack_from('<H', payload, i//2*2)[0])
                  for i in (offset, offset+1)]
        proofs.append(dict(status='proven', artifact_sha256=sha(data), candidate=candidate,
                           declaration=check_declaration(claim, name), recipe=claim['recipe'],
                           symbol=symbol, table_sha256=sha(payload), fields=fields))
    require(len(proofs) == 16 and len({p['symbol']['name'] for p in proofs}) == 6, 'iconv candidates')
    return proofs


def section(image, name):
    entry = image.sections[image.names.index(name)]
    return image.data[entry[4]:entry[4]+entry[5]]


def inspect_links(outputs):
    hidden = Image(outputs['d192.o'])
    require(hidden.symbols[1]['name'] == 'foobar' and section(hidden, '.symtab')[29] == 2, 'visibility')
    arrays = Image(outputs['arrays'])
    require(section(arrays, '.init_array') == b'HHHHFFFFDDDDBBBB' and
            section(arrays, '.fini_array') == b'GGGGEEEECCCCAAAA', 'array priorities')
    frames = Image(outputs['frames'])
    hdr = section(frames, '.eh_frame_hdr')
    off = struct.unpack_from('<Q', frames.data, 32)[0]
    size, count = struct.unpack_from('<HH', frames.data, 54)
    loc, = [off+i*size for i in range(count) if struct.unpack_from('<I', frames.data, off+i*size)[0] == 0x6474e550]
    require(hdr[:4] == bytes([1, 27, 3, 59]) and struct.unpack_from('<I', hdr, 8)[0] == 1 and
            struct.unpack_from('<Q', frames.data, loc+8)[0] == frames.sections[frames.names.index('.eh_frame_hdr')][4],
            'GNU unwind segment')
    copy = Image(outputs['d238.o'])
    require(copy.payload(copy.symbol('a_glob')) == bytes([2, 0, 0, 0]), 'shared input')
    for n in (28525, 28563, 239):
        obj = Image(outputs[f'd{n}.o'])
        require(section(obj, '.gcc_except_table.foo') == section(obj, '.eh_frame') == bytes(4), 'GC witness')
    for n, symbols in [(115, ['iconv_open', 'iconv', 'iconv_close']), (180, ['__cxa_atexit'])]:
        obj = Image(outputs[f'e{n}.o'])
        require([s['name'] for s in obj.symbols if s['name'] and not s['section']] == symbols, 'link references')
    return dict(hidden='foobar', init='HHHHFFFFDDDDBBBB', fini='GGGGEEEECCCCAAAA', unwind=hdr.hex())


def audit(base, info, files, outputs):
    require(info['finish_index'] == INDEX and info['finish'] == ROWS and info['inherited_records'] == 0,
            'configuration inventory')
    for name, pin in PINS.items():
        require(sha(outputs[name]) == pin, name)
    require(outputs['decided.in'] == files['asm.in'] and outputs['invalid.out'] == files['bad.in'],
            'decision stream')
    require(outputs['decided.in'].splitlines()[115] == b'ICONV_CONST ' and
            outputs['decided.in'].splitlines()[6] == outputs['decided.in'].splitlines()[46] == b'STDC_HEADERS 1',
            'empty definition or cached answer')
    require(b'memchr' in outputs['e8.ii'] and b'free' in outputs['e9.ii'] and
            outputs['ctype.log'] == b'passed\n', 'ANSI headers')
    if 'logged_programs' in info:
        draft = outputs['answers.in'].splitlines(keepends=True)
        files = dict(files)
        for n in DECL:
            name = f'e{n}.cpp'
            draft[n-1] = files['pending.in'].splitlines(keepends=True)[n-1]
            require(name not in files and sha(outputs[name]) == info['logged_programs'][name] and
                    outputs[name] == declaration(n, outputs['answers.in']), name)
            files[name] = outputs[name]
        require(outputs['draft.in'] == b''.join(draft), 'ordered answers')
    if 'native_answers' in info:
        require(sha(outputs['answers.in']) == info['answers_sha256'] and
                all(files[f'e{n}.cpp'] == declaration(n, outputs['answers.in']) for n in DECL),
                'native declaration replay')
    answers = outputs['answers.in'].splitlines()
    for n, key in DECL.items():
        prefix = files[f'e{n}.cpp'].splitlines()[1:n]
        require(prefix == [b'#define '+v for v in answers[:n-1]], 'prior definitions')
        require(f"error: '{key}' was not declared in þis scope".encode() in outputs[f'e{n}.log']
                and f'e{n}.o' not in outputs and all(('/src/repro/'+h+'.h').encode() in outputs[f'e{n}.d'].split()
                for h in ('ansidecl', 'system', 'libiberty', 'gmp', 'hwint')), key)
    for n, headers in [(7, 'stdlib stdarg string float'), (8, 'string'), (9, 'stdlib'), (10, 'ctype stdlib'),
                       (115, 'stdlib iconv'), (116, 'stdlib iconv'), (180, 'limits')]:
        require(all(('/usr/include/'+h+'.h').encode() in outputs[f'e{n}.d'].split()
                    for h in headers.split()), 'includes')
    require(all(flag.encode() in outputs['ldhelp.log'] for flag in
                ('-Bstatic', '-Bdynamic', '--no-demangle', '--push-state', '--pop-state', '--as-needed',
                 '--build-id', '--eh-frame-hdr', '-pie')), 'ld help')
    checks = []
    for _, cmd, products in steps():
        names = products.split()
        log, = [k for k in names if k[-4:] == '.log']
        rejected = 'test "$?" = 1 ' in cmd
        if rejected:
            missing = cmd.split('test ! -e ')[1].split(';')[0]
            require(missing not in outputs, missing)
            if log[:1] != 'e':
                require(outputs[log] == GATE, log)
        elif log not in PINS:
            require(not outputs[log], log)
        checks.append(dict(command=cmd, status=1 if rejected else 2 if log == 'invalidcase.log' else 0,
                           products={k: sha(outputs[k]) for k in names},
                           sources={k: sha(v) for k, v in files.items() if '/src/repro/'+k in cmd}))
    artifacts = {}
    if 'logged_programs' in info:
        artifacts['ordered'] = elf_record('ordered', outputs['ordered'], 2, ['main'], [])
        require(artifacts['ordered']['passed'], 'ordered helper')
    for name in PINS:
        data = outputs[name]
        if data[:4] != b'\x7fELF':
            continue
        required = {'e115': ['main', 'iconv_open', 'iconv', 'iconv_close'], 'e180': ['main', '__cxa_atexit'],
                    'frames': ['_start'], 'arrays': ['_start']}.get(name, [] if name[0] == 'd' and name != 'decisions'
                                                                    else ['main'])
        record = elf_record(name, data, 1 if name[-2:] == '.o' else 2, required,
                            iconv(base, data) if name == 'e115' else [])
        require(record['passed'], name)
        artifacts[name] = record
    return dict(rows=ROWS, checks=checks, artifacts=artifacts, linked=inspect_links(outputs),
                decisions={str(n): dict(line=LINES[n], answer=outputs['decided.in'].decode().splitlines()[n-1])
                           for n in ROWS}, skipped=['second ANSI execution', 'external iconv', 'const iconv',
                           'plugin version', 'PIE consumer after shared rejection', 'GC objdump after rejected link'],
                controls=OPTIONS, switches=[41, 42, 246])
