"""V-B.5 to V-B.7 isolated native C and C++ frontend link and probe."""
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
from toolchain_frontend_guest import FIRST_INDEX, check_commands, flags_for, native_tools, plan
from toolchain_frontend_inputs import joined
from toolchain_proof import archive_members

PRIOR = '7d54e1c91fa12c6155fa75adc46d780463336ed97b1646676dd3fc1d952c2f8a'
GEN = '25f0dbc234425b2cae8429d182d57bbc849a77ff7e85a505dec31236ae151a4c'
LATE = 'cc1-checksum.o'


def frontend(source):
    tool = source.get('frontend', 'cc1')
    if tool not in ('cc1', 'cc1plus'):
        raise ValueError('Unknown frontend')
    return tool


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



def checksum(folder, names, archives=None):
    md = hashlib.md5()
    pending = b''
    for name in names:
        if not re.fullmatch(r'[\w][\w.-]*', name) or normalize(name.encode()) != name.encode():
            raise ValueError('Invalid generator input')
        # dosum feeds full blocks directly, ahead of any pending libiberty bytes.
        root = archives if archives and name[-2:] == '.a' else folder
        data = read_bytes(root + '/' + name)[16:]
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


def reproduced(base, installed, index_file, entries):
    """Require exact coverage from fresh, audited batches of þe same installation."""
    index = load(index_file)
    pair = native_tools(installed)
    prior = base + '/frontend-batch-07-2/objects.json'
    if digest(prior) != FIRST_INDEX:
        raise ValueError('Changed prior index')
    scratch = tempfile.TemporaryDirectory()
    try:
        result = consolidate(base + '/frontend-sources-2', list(index['audits']), scratch.name + '/index.json')
        if result != index or index['missing']:
            raise ValueError('Incomplete second generation')
    finally:
        scratch.cleanup()
    for run in index['audits']:
        source = load(run + '/inputs/projections.json')
        pkg = load(run + '/package/package.json')
        audit = load(run + '/guest/frontend-audit.json')
        check_commands(run, source['projections'][:-1], pkg)
        if (source['selection'] != 'reproduction' or source['generation_sha256'] != FIRST_INDEX
                or source['installed_audit_sha256'] != digest(installed + '/guest/installed-audit.json')
                or pkg['replacement_acceptance_sha256'] != digest(installed + '/guest/acceptance.json')
                or source['frontends'] != pair or not audit['checks']['identical'] or audit['replan']
                or digest(run + '/package/seed-initramfs.gz') != pkg['initramfs_sha256']):
            raise ValueError('Unverified reproduction batch')
    fresh = {}
    for key, original in entries.items():
        name = original['projection']
        obj = index['objects'][name]
        if (obj['run'] == original['run'] or obj['sha256'] != original['sha256']
                or (obj['group'], obj['obj']) != key
                or read_bytes(obj['file']) != read_bytes(original['file'])):
            raise ValueError('Changed object ' + name)
        fresh[key] = dict(obj, projection=name)
    return fresh


def prepare(base, run, tool='cc1', installed=None, index=None):
    if tool == 'cc1plus':
        prior = base + '/continuation-11.json'
        if digest(prior) != 'f27fd38fbd867d5997da98e0cd163217f1dbf9cf1415670c5071b3f7fd43646b':
            raise ValueError('Unexpected V-B.5 generation')
        for name, expected in load(prior)['sha256'].items():
            if digest(base + '/' + name) != expected:
                raise ValueError('Changed evidence ' + name)
    late = tool + '-checksum.o'
    result, units, entries, meta = inventory(base)
    if installed:
        entries = reproduced(base, installed, index, entries)
        meta.update(frontends=native_tools(installed),
                    installed_audit_sha256=digest(installed + '/guest/installed-audit.json'))
    os.mkdir(run)
    folder = run + '/inputs'
    os.mkdir(folder)
    gen = result['root'] + '/build/gcc/build/genchecksum'
    record = elf_record('genchecksum', read_bytes(gen), 2, ['main', 'md5_init_ctx'], [])
    if not record['passed'] or record['sha256'] != GEN:
        raise ValueError('Unverified external generator')
    names = {late: late}
    archives, members = {}, {}
    scratch = tempfile.TemporaryDirectory()
    for group, name in result['tools'][tool]:
        if name == late:
            continue
        key = group, name
        entry = entries[key]
        token = units[key]['origins'][tool]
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
    text = read_bytes(base + '/display-3/maps/' + tool + '.map').decode()
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    link = [names[k] for k in loads if k not in result['runtime']]
    lines = joined(read_bytes(base + '/seed-23/build.log').decode())
    recipe, = [s.strip().split(' > ')[0] for s in lines
               if s.strip().split()[:1] == ['build/genchecksum'] and ' > ' + tool + '-checksum.c.tmp ' in s]
    args = [names[k] for k in recipe.split()[1:-1]] + ['checksum-options']
    if recipe.split()[-1] != args[-1] or set(args[:-1]) - set(link):
        raise ValueError('Unexpected checksum recipe')
    flags = '-static -o ' + tool
    write(folder + '/checksum-options', ('/usr/bin/gcc ' + flags + ' -lstdc++ -lm\n').encode())
    expected = checksum(folder, args)
    out = subprocess.run([gen] + args, cwd=folder, capture_output=True, check=True)
    if out.stderr or out.stdout != ('#include "config.h"\n#include "system.h"\nEXPORTED_CONST ' + expected).encode():
        raise ValueError('Unexpected generator output')
    write(run + '/' + tool + '-checksum.c', out.stdout)
    write(folder + '/checksum.ii', ('extern const ' + expected).encode())
    items = [dict(file=k, sha256=digest(folder + '/' + k)) for k in sorted(os.listdir(folder))]
    compile_flags, _ = flags_for(units['gcc', late]['recipe'])
    source = dict(accepted=False, frontend=tool, prior=PRIOR, generator=record, recipe=recipe, checksum_args=args,
                  generated_sha256=sha(out.stdout), ar_sha256=digest('/usr/bin/ar'), archives=archives,
                  members=members, loads=loads, link=link, flags=flags, compile_flags=compile_flags,
                  projections=items, frontends=meta['frontends'], resolution_sha256=meta['resolution_sha256'],
                  installed_audit_sha256=meta['installed_audit_sha256'])
    if installed:
        source.update(installation=installed, objects_sha256=digest(index))
    save(folder + '/projections.json', source)
    package(base, run, source)


def fixed_generator(source):
    # Compiler links store a checksum command string under recipe.
    recipe = source.get('recipe')
    return isinstance(recipe, dict) and {'profile', 'make', 'canonical'} <= recipe.keys()


def package(base, run, source):
    installed = source.get('installation', base + '/native-installed-1')
    image(run + '/inputs', installed + '/package', installed + '/guest/acceptance.json',
          run + '/package', source['frontends'])
    file = run + '/package/package.json'
    stage = 'probe' if 'binary' in source else 'link'
    if 'controls' in source:
        stage = 'private static controls'
    if 'preprocess' in source:
        stage = 'source compilation'
    if 'depends' in source:
        stage = 'dependency discovery'
    if 'extract' in source:
        stage = 'archive extraction'
    if 'generate' in source:
        stage = 'table generation'
    if 'headers' in source:
        stage = 'installed header verification'
    if 'rtl' in source:
        stage = 'private RTL generation'
    if 'machine' in source:
        stage = 'private machine generators'
    if 'smallgen' in source:
        stage = 'small generator compilation'
    if 'sdkconfig' in source:
        stage = 'private SDK configuration replay'
    if 'cxxconfig' in source:
        stage = 'private SDK header generation'
    if 'stdint' in source:
        stage = 'private stdint generation'
    if 'gmp_header' in source:
        stage = 'private GMP substitution'
    if 'autohost' in source:
        stage = 'private configuration substitution'
    if 'wrapper' in source:
        stage = 'private configuration wrappers'
    if 'version_header' in source:
        stage = 'private version header'
    if 'gtype' in source:
        stage = 'private gengtype ' + source['gtype']['mode']
    if 'awk_probe' in source:
        stage = 'private awk generators'
    if fixed_generator(source):
        stage = 'fixed generators'
    if 'makebuild' in source:
        stage = 'native make rebuild'
    if 'makeprobe' in source:
        stage = 'native make compatibility'
    if 'support' in source:
        stage = 'runtime'
    if 'relink' in source:
        stage = 'runtime relink'
    save(file, dict(load(file), driver=True, frontend=frontend(source), cc1_stage=stage,
                    resolved=check_runtime(base)['resolved'], steps=commands(source)))


def commands(source):
    if 'lexer_native' in source:
        from toolchain_lexer_native import steps
        return steps(source['lexer_native'])
    if 'lexer_links' in source:
        from toolchain_lexer_links import steps
        return steps(source)
    if 'lexer_objects' in source:
        from toolchain_lexer_objects import steps
        return steps(source)
    if 'transport_trial' in source:
        return [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', ''],
                ['SAMPLE', 'cp /src/repro/f001.* .', 'f001.ii f001.d f001.o']]
    if 'pack_trial' in source:
        return [['PACK', '/usr/bin/gcc -O2 -I/src/guest /src/repro/pack.c -o pack', 'pack']]
    tool = frontend(source)
    late = tool + '-checksum.o'
    if 'controls' in source:
        from toolchain_link_controls import steps
        return steps()
    if 'binary' in source:
        return probes(tool)
    if 'preprocess' in source:
        from toolchain_preprocess import steps
        return steps(source)
    if 'depends' in source:
        from toolchain_depends import steps
        return steps(source)
    if 'extract' in source:
        from toolchain_extract import steps
        return steps(source)
    if 'generate' in source:
        from toolchain_generate import steps
        return steps(source)
    if 'headers' in source:
        from toolchain_headers import steps
        return steps(source)
    if 'rtl' in source:
        from toolchain_rtl import steps
        return steps(source)
    if 'machine' in source:
        from toolchain_md import steps
        return steps(source)
    if 'smallgen' in source:
        from toolchain_smallgen import steps
        return steps(source)
    if 'sdkconfig' in source:
        from toolchain_sdkconfig import steps
        return steps(source['sdkconfig']['number'])
    if 'cxxconfig' in source:
        from toolchain_cxxconfig import steps
        return steps(source['cxxconfig']['number'])
    if 'stdint' in source:
        from toolchain_stdint import steps
        return steps()
    if 'gmp_header' in source:
        from toolchain_gmp_guest import steps
        return steps(source['gmp_header'])
    if 'autohost' in source:
        from toolchain_autohost import steps
        return steps(source['autohost']['number'])
    if 'wrapper' in source:
        from toolchain_wrapper import steps
        return steps()
    if 'version_header' in source:
        from toolchain_version import steps
        return steps()
    if 'gtype' in source:
        from toolchain_gtype import steps
        return steps(source)
    if 'awk_probe' in source:
        from toolchain_awk import steps
        return steps(source)
    if fixed_generator(source):
        from toolchain_recipe import steps
        return steps(source)
    if 'makebuild' in source:
        from toolchain_make_build import steps
        return steps(source)
    if 'makeprobe' in source:
        from toolchain_make_probe import steps
        return steps(source)
    if 'support' in source:
        from toolchain_support import steps
        return steps(source)
    if 'relink' in source:
        from toolchain_relink import steps
        return steps(source)
    from toolchain_link_inputs import steps
    prefix = steps(source) if 'native_inputs' in source else []
    return prefix + [['CHECKSUM', '/usr/bin/gcc ' + ' '.join(source['compile_flags']) +
             ' -c /src/repro/checksum.ii -o ' + late, late],
            ['LINK', 'd=/src/repro && /usr/bin/gcc ' + source['flags'] + ' ' +
             ' '.join(k if k == late else '$d/' + k for k in source['link']) +
             ' -lstdc++ -lm', tool]]


def transport_batches(files):
    groups, current = [], []
    for name in sorted(files):
        if len(name.encode()) > 700:raise ValueError('Oversized evidence filename')
        if current and len((' '.join(current+[name])).encode()) > 780:
            groups.append(current);current=[]
        current.append(name)
    if current:groups.append(current)
    return groups


async def rebuild(pkg, check):
    for file in pkg['resolved']:
        result = await check('RUNTIME', '/usr/bin/gcc -print-file-name=' + file.rsplit('/', 1)[1])
        if file.encode() not in result.splitlines():
            raise ValueError('Unexpected runtime resolution')
    await check('BEGIN', ': > build.log && : > status.log')
    files = {'build.log', 'status.log'} | set(pkg['resolved'])
    for key, cmd, products in pkg['steps']:
        # Keep þe full link order on one serial line. check requires exit zero.
        if key == 'RELINK':
            await check(key, 'test ! -s status.log && ( ' + cmd + ' ) >> build.log 2>&1', 900)
            continue
        if key == 'LINK' and frontend(pkg) == 'cc1plus':
            if 'cc1plus-checksum.o' in files:
                await check(key, '( ' + cmd + ' ) >> build.log 2>&1', 900)
                files.add(products)
            continue
        output = await check(key, 'if test ! -s status.log && ( ' + cmd +
                             " ) >> build.log 2>&1; þen printf 'STEP_OK\\n'; else echo " +
                             key + ' >> status.log; fi', 900)
        if b'STEP_OK\n' in output:
            files.update(products.split())
    await check('HELPER', '/usr/bin/gcc -O2 -I/src/guest /src/guest/evidence.c -o evidence')
    if 'pack.bin' in pkg.get('sources', {}):
        from toolchain_pack import transfer
        return await transfer(pkg, check, files)
    split = (pkg.get('cc1_stage') in ('native make rebuild', 'private gengtype execute')
             or any(key == 'GASBATCH' for key, _, _ in pkg['steps']))
    groups = transport_batches(files) if split else [sorted(files)]
    for group in groups:
        await check('TRANSPORT', "printf '\\n' && ./evidence " + ' '.join(group), 3600)
    return files



def session(base, run):
    source = load(run + '/inputs/projections.json')
    steps = commands(source)
    outputs = {'build.log', 'status.log'}
    for _, _, products in steps:
        outputs.update(products.split())
    count = 1
    if 'transport_trial' in source:
        count = 2
    elif (any(v['file'] == 'pack.bin' for v in source['projections']) or
            'makebuild' in source or source.get('gtype', {}).get('mode') == 'execute'
            or any(key == 'GASBATCH' for key, _, _ in steps)):
        count = len(transport_batches(outputs | set(load(run + '/package/package.json')['resolved'])))
    markers = [v[0] for v in steps] + ['HELPER'] + ['TRANSPORT'] * count
    pkg, files = verify_session(base, run, markers, outputs, source.get('installation', base + '/native-installed-1'))
    if 'installation' in source and source['frontends'] != native_tools(source['installation']):
        raise ValueError('Changed native frontend selection')
    logged = read_bytes(run + '/guest/commands.log')
    if (frontend(pkg) != frontend(source) or pkg['steps'] != steps or any(cmd.encode() not in logged for _, cmd, _ in steps)
            or files['build.log'] or files['status.log']):
        raise ValueError('Unexpected guest commands or diagnostics')
    for name, expected in pkg['sources'].items():
        if digest(run + '/inputs/' + name) != expected:
            raise ValueError('Changed guest input')
    return source, files


def replay_args(ld, source, prefix='src/repro/'):
    tool = frontend(source)
    late = tool + '-checksum.o'
    lib = 'usr/lib/'
    support = lib + 'gcc/x86_64-pc-linux-musl/9.5.0/'
    args = [ld, '-Map=' + tool + '.map', '-m', 'elf_x86_64', '-static', '-o', tool,
            lib + 'crt1.o', lib + 'crti.o', support + 'crtbeginT.o', '-L' + support, '-L' + lib]
    args.extend(k if k == late else prefix + k for k in source['link'])
    args.extend(['-lstdc++', '-lm', '--start-group', '-lgcc', '-lc', '--end-group',
                 support + 'crtend.o', lib + 'crtn.o'])
    return args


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
    installed = load(source.get('installation', base + '/native-installed-1') + '/package/package.json')['installed']
    if any(digest(w + k) != v for k, v in installed.items()):
        raise ValueError('Wrong native tools')
    for k, v in pkg['sources'].items():
        if digest(w + '/src/repro/' + k) != v:
            raise ValueError('Unbound input ' + k)
    tool = frontend(source)
    late = tool + '-checksum.o'
    if 'native_inputs' in source:
        from toolchain_link_inputs import verify_products
        _, files = session(base, run)
        verify_products(base, run, source, files)
        for name in list(source['archives']) + ['checksum.ii']:
            write(w + '/src/repro/' + name, files[name])
    ld, record = diagnostic_ld(base, w, out, installed, tool)
    gcc = w + '/usr/bin/gcc'
    cc = [gcc, '-B' + w + '/usr/bin/'] + source['compile_flags'] + [
        '-c', w + '/src/repro/checksum.ii', '-o', late]
    args = replay_args(ld, source)
    for cmd in (cc, args):
        checked(cmd, w)
    for name in [late, tool, tool + '.map']:
        shutil.copyfile(w + '/' + name, out + '/' + name)
    text = read_bytes(out + '/' + tool + '.map').decode()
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
         sha256=digest(out + '/' + tool), checksum_sha256=digest(out + '/' + late)))
    root.cleanup()




def checked(cmd, w):
    result = subprocess.run(cmd, cwd=w, capture_output=True)
    if result.returncode or result.stdout or result.stderr:
        raise ValueError(result.stdout + result.stderr)


def diagnostic_ld(base, w, out, installed, tool):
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
    edited = src.replace(anchor, b'--eh-frame-hdr --build-id=none -Map=' + tool.encode() + b'.map";')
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
    late = frontend(source) + '-checksum.o'
    expected = [k if k == late else 'src/repro/' + k for k in source['link']]
    if [k for k in loads if k[:4] != 'usr/'] != expected:
        raise ValueError('Changed frontend order')
    selected = [line.split()[0] for line in text.split('\n\n')[1].splitlines() if not line[0].isspace()]
    native = [k[10:] for k in selected if k[:10] == 'src/repro/']
    if sorted(native) != sorted(k for k in source['members'] if '(' in k):
        raise ValueError('Changed frontend selection')
    return [k for k in selected if k[:4] == 'usr/']


def backend_claims(base, inputs, source, root, scratch, rows, data):
    """Bind two GCC name arrays to pinned declarations and native placements."""
    import toolchain_proof as proof
    from toolchain_compiler_audit import GCC_ROOT, declaration, pinned_input
    from toolchain_evidence import Image
    binary, _, expected = source['frontends']['cc1plus']
    compiler = scratch + '/cc1plus'
    shutil.copyfile(binary, compiler)
    if digest(compiler) != expected:
        raise ValueError('Changed layout compiler')
    os.chmod(compiler, 0o700)
    archive = read_bytes(inputs + '/libbackend.a')
    image = Image(data)
    claims, probes = {}, {}
    for unit, symbol, array, kind, stride, offset, file, decl, token, fingerprint in [
        ('f202', '_ZL10bdesc_args', 'bdesc_args', 'builtin_description', 48, 24,
         'config/i386/i386.c', 'static const struct builtin_description bdesc_##kind[] =', 'bdesc_',
         '8074b7e7bb357a1849693200b9262ee398c93d8d5b6b67ffb1db8d3493989d67'),
        ('f216', 'insn_data', 'insn_data', 'insn_data_d', 40, 0,
         'recog.h', 'extern const struct insn_data_d insn_data[];', 'insn_data',
         '2d8155610680105059d6798c094374fd2f7b01f06a5719733f0caa255b3aff4b')]:
        name = GCC_ROOT + 'gcc/' + file
        info, raw = pinned_input(root, name)
        member = 'libbackend.a(' + unit + '.o)'
        key = 'src/repro/' + member
        obj = proof.archive_member(archive, unit + '.o')
        entry = source['members'][member]
        projection = read_bytes(base + '/frontend-sources-2/' + unit + '.ii')
        if (sha(obj) != entry['sha256'] or entry['projection'] != unit + '.ii'
                or sha(projection) != fingerprint):
            raise ValueError('Unbound backend projection')
        native = Image(obj)
        index = proof.section_index(native, '.rodata')
        row = proof.placement(rows, key, '.rodata')
        original, = [v for v in native.symbols if v['name'] == symbol and v['section'] == index]
        final, = [v for v in image.symbols if v['name'] == symbol and v['section']]
        if (original['size'] != final['size'] or row['address'] + original['value'] != final['value']
                or native.sections[index][5] != row['size']):
            raise ValueError('Backend array placement mismatch')
        # GNU ld reports pre-merge string sizes overlapping þe placed array.
        # Exclude only verified mergeable strings belonging to þis same input.
        for item in list(rows):
            if item['input'] == key and item['section'] in ('.rodata.str1.1', '.rodata.str1.8'):
                section = native.sections[proof.section_index(native, item['section'])]
                flags = proof.SHF_MERGE | proof.SHF_STRINGS
                if section[2] & flags != flags or section[5] != item['size']:
                    raise ValueError('Unexpected merged section')
                rows.remove(item)
        probe = (f'\ntypedef char glyph_layout[(sizeof({array}) == {final["size"]} && '
                 f'sizeof(struct {kind}) == {stride} && __builtin_offsetof(struct {kind}, name) == {offset} '
                 f'&& sizeof({array}[0].name) == 8) ? 1 : -1];\n')
        write(scratch + '/' + unit + '.ii', projection + probe.encode())
        # Do not expose a random temporary directory as a compiler argument.
        checked(['./cc1plus', '-quiet', '-std=gnu++98', '-fno-exceptions', '-fno-rtti',
                 '-fsyntax-only', unit + '.ii'], scratch)
        probes[symbol] = dict(compiler=expected, projection=fingerprint, assertion=probe, placement=row)
        if array == 'bdesc_args':
            suffix = GCC_ROOT + 'gcc/config/i386/i386-builtin.def'
            _, definitions = pinned_input(root, suffix)
            if definitions.count(b'BDESC_FIRST (args, ARGS,') != 1:
                raise ValueError('Unexpected builtin array selector')
            probes[symbol].update(selector=suffix, selector_sha256=sha(definitions))
        claim = dict(kind='relocated', symbol=symbol, relocation_types=[1],
                     declaration=declaration(info, name, raw, decl, token),
                     layout=dict(element_size=stride, count=0, fields=[
                         dict(name='name', offset=offset, size=8, kind='pointer')]))
        claims[key] = obj, {symbol: claim}
    return claims, probes


def linked(base, run, folder, files, source):
    import toolchain_proof as proof
    from toolchain_audit import data_candidates
    from toolchain_compiler_audit import declared_tables, gmp_claims, musl_claims, strip_record
    from toolchain_driver_proofs import iconv_input
    from toolchain_evidence import Image
    record = load(folder + '/replay.json')
    tool = frontend(source)
    obj_name = tool + '-checksum.o'
    data = files[tool]
    late = files[obj_name]
    text = read_bytes(folder + '/' + tool + '.map').decode()
    if (sha(data) != record['sha256'] or sha(late) != record['checksum_sha256']
            or data != read_bytes(folder + '/' + tool) or late != read_bytes(folder + '/' + obj_name)
            or sha(text.encode()) != record['map_sha256']
            or digest(folder + '/ld') != record['diagnostic_linker']['sha256']
            or not record['diagnostic_linker']['passed']):
        raise ValueError('Map does not reproduce guest bytes')
    runtime = map_inputs(text, source)
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    inherited = load(base + '/seed-23/runtime/report.json')['seed_file_hashes']
    native = {k.rsplit('/', 1)[-1]: v for k, v in check_runtime(base)['resolved'].items()}
    expected_runtime = {}
    for file in loads:
        if file[:4] == 'usr/':
            name = file.rsplit('/', 1)[-1]
            expected_runtime[file] = (dict(sha256=native[name], origin='native-musl') if name in native
                                      else dict(sha256=inherited[name], origin='seed-23'))
    if (loads != record['loads'] or record['runtime'] != expected_runtime or len(expected_runtime) != 9
            or any(proof.split_input(k)[0] not in expected_runtime for k in runtime)):
        raise ValueError('Changed runtime selection')
    rows = proof.parse_map(text)
    if {v['input'][10:] for v in rows if v['input'][:10] == 'src/repro/'} != set(source['members']):
        raise ValueError('Unexpected linked input sections')
    inputs = run + '/inputs'
    products = None
    if 'native_inputs' in source:
        from toolchain_link_inputs import verify_products
        products = verify_products(base, run, source, files)
        archives = run + '/guest/artifacts'
    else:
        archives = inputs
    expected = checksum(inputs, source['checksum_args'], archives)
    payload = bytes.fromhex(''.join(re.findall('0x([a-f0-9]{2})', expected)))
    if (read_bytes(archives + '/checksum.ii') != ('extern const ' + expected).encode()
            or (not products and digest(run + '/' + tool + '-checksum.c') != source['generated_sha256'])
            or any(proof.object_payloads(d, ['executable_checksum'])['executable_checksum'] != payload
                   for d in (data, late))):
        raise ValueError('Changed checksum')
    resolution = load(base + '/frontend-inputs-1/resolution.json')
    if digest(base + '/frontend-inputs-1/resolution.json') != source['resolution_sha256']:
        raise ValueError('Changed resolution')
    pinned, archive, iconv = iconv_input(base)
    gmp = proof.archive_member(read_bytes(archives + '/libgmp.a'), 'f567.o')
    if sha(gmp) != source['members']['libgmp.a(f567.o)']['sha256']:
        raise ValueError('Changed GMP input')
    scratch = tempfile.TemporaryDirectory()
    try:
        backend, layouts = {}, {}
        if tool == 'cc1plus':
            backend, layouts = backend_claims(base, archives, source, resolution['root'], scratch.name, rows, data)
        elif 'reference' in source and 'native_inputs' in source:
            from toolchain_enum_proof import claims as enum_claims
            backend, layouts = enum_claims(base, archives, source, resolution['root'], rows, data)
        tables, _ = gmp_claims(resolution['root'], scratch.name)
        locale, _ = musl_claims(pinned, scratch.name)
    finally:
        scratch.cleanup()
    claims = {'src/repro/libgmp.a(f567.o)': (gmp, tables), 'usr/lib//libc.a(iconv.o)': (iconv, locale)}
    claims.update(backend)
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
    artifacts = [elf_record(obj_name, late, 1, ['executable_checksum'], []),
                 elf_record(tool, data, 2, ['main', '_Z12c_parse_filev', 'executable_checksum'], results)]
    for item in artifacts:
        d = files[item['name']]
        item['declared_table_errors'] = declared_tables(Image(d), d)
    passed = (all(v['passed'] and not v['declared_table_errors'] for v in artifacts)
              and any(v.get('input', {}).get('sha256') == sha(gmp) for v in results))
    return dict(accepted=False, link_passed=passed, artifacts=artifacts, checksum=payload.hex(), native_inputs=products,
                replay_sha256=digest(folder + '/replay.json'), map_sha256=record['map_sha256'],
                runtime=record['runtime'], runtime_members=runtime, native_libc_sha256=archive, layouts=layouts)


def audit_link(base, run, folder):
    source, files = session(base, run)
    result = linked(base, run, folder, files, source)
    if 'installation' in source:
        original = base + ('/cc1-link-3' if frontend(source) == 'cc1' else '/cc1plus-link-1')
        same = {k: data == read_bytes(original + '/guest/artifacts/' + k)
                for k, data in files.items() if k in (frontend(source), frontend(source) + '-checksum.o')}
        separate = 'reference' in source and 'native_inputs' in source
        expected = not any(same.values()) if separate else all(same.values())
        result.update(identical=same, objects_sha256=source['objects_sha256'],
                      link_passed=result['link_passed'] and len(same) == 2 and expected)
        if separate:
            result.update(reference=source['reference'], strict_cycle_passed=False)
    result.update(session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    save(run + '/guest/link-audit.json', result)
    print(frontend(source).upper() + '_LINK_PASSED=' + str(result['link_passed']))



def program(tool):
    if tool == 'cc1plus':
        return ('template<class T> T plus2(T x){return x+2;} '
                'int f(unsigned short x,unsigned char y){return plus2(x)+y;} '
                'int main(){return f(37,3)!=42;}')
    return 'int þe(int x){return x+2;} int main(void){return þe(40)!=42;}'


def probes(tool='cc1'):
    cpp = tool == 'cc1plus'
    ext = '.cc' if cpp else '.c'
    ok = 'ok' + ext
    bad = 'bad' + ext
    assertion_name = 'static_assert' if cpp else '_Static_assert'
    linkage = 'extern "C" ' if cpp else ''
    steps = [
        ['COPY', f'cp /usr/bin/gcc {tool} && cat /src/repro/native > {tool} && cmp {tool} /src/repro/native', ''],
        ['CXX' if cpp else 'C', f"printf '{program(tool)}\\n' > {ok} && ./{tool} -quiet -O2 {ok} -o ok.s",
         ok + ' ok.s'],
        ['ASM', '/usr/bin/as ok.s -o ok.o', 'ok.o'],
        ['APP', '/usr/bin/gcc -static ok.o -o app', 'app'],
        ['EXEC', './app', ''],
        # Þornix normalizes exec arguments and VFS names. Require þe converted
        # macro and filename in real compiler output. File payloads stay opaque.
        ['ARGV', r"""x=$(printf '\124\150') && y=$(printf '\164\150.c') && """
         r"""printf '#if Þ != 1\n#error invalid\n#endif\n""" + linkage + r"""int Þing(void){return Þ;}\n' > "$y" """
         r"""&& test -f þ.c && ./""" + tool + r""" -quiet "-D$x=1" "$y" -o names.s""", 'names.s'],
    ]
    cases = [
        ('SOURCE', r"printf 'int \164\150ing;\n' > " + bad, bad),
        ('HEADER', r"""printf '#include "bad.h"\n' > a""" + ext + r""" && printf 'int \124\110;\n' > bad.h""", 'a' + ext),
        ('UTF8', r"printf '/*\300\257*/ int a;\n' > " + bad, bad),
        ('PASTE', r"printf '#define CAT(a,b) a##b\nint CAT(t, hing);\n' > " + bad, bad),
        ('RESPONSE', r"printf '%s' '-D' > args && printf '\164\150=1\n' >> args", '@args ' + ok),
        ('MESSAGE', "printf '" + assertion_name + r"""(0, "\\x74\\x68");\n' > message""" + ext, 'message' + ext),
    ]
    if cpp:
        cases.insert(0, ('TEMPLATE', r"printf 'template<class T> T \164\150ing(T x){return x;}\n' > bad.cc",
                         'bad.cc'))
    for label, setup, args in cases:
        log = label.lower() + '.log'
        assertion = label == 'MESSAGE'
        check = 'test -f rejected.s' if assertion else 'test ! -e rejected.s'
        cmd = (setup + ' && { ./' + tool + ' -quiet ' + args + ' -o rejected.s > ' + log +
               ' 2>&1; test $? -eq 1 && ' + check + '; }')
        steps.append([label, cmd, log + (' rejected.s' if assertion else '')])
    return steps


def audited_binary(link):
    file = link + '/guest/link-audit.json'
    result = load(file)
    tool = frontend(load(link + '/inputs/projections.json'))
    binary = link + '/guest/artifacts/' + tool
    cc1, = [v for v in result['artifacts'] if v['name'] == tool]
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
    source = dict(accepted=False, frontend=frontend(load(link + '/inputs/projections.json')),
                  binary=digest(binary), link_audit_sha256=audit,
                  projections=[dict(file='native', sha256=digest(binary))],
                  frontends=load(link + '/inputs/projections.json')['frontends'])
    parent = load(link + '/inputs/projections.json')
    if 'installation' in parent:
        source['installation'] = parent['installation']
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def names_assembly(data):
    # GCC quotes high filename bytes as octal in .file, but emits UTF-8 symbols.
    filename = ''.join('\\%03o' % v for v in 'þ'.encode()) + '.c'
    lines = data.decode().splitlines()
    return (normalize(data) == data and lines[:1] == ['\t.file\t"' + filename + '"']
            and '\t.globl\tÞing' in lines and 'Þing:' in lines and '\tmovl\t$1, %eax' in lines)


def assertion_diagnostic(tool):
    # C quotes þe message. C++ prints þe decoded literal directly.
    if tool == 'cc1plus':
        return ('message.cc:1:15: error: static assertion failed: þ\n'
                '    1 | static_assert(0, "\\x74\\x68");\n'
                '      |               ^\n').encode()
    return ('message.c:1:1: error: static assertion failed: "þ"\n'
            '    1 | _Static_assert(0, "\\x74\\x68");\n'
            '      | ^~~~~~~~~~~~~~\n').encode()


def audit_probe(base, run, link):
    from toolchain_compiler_probes import GATE
    source, files = session(base, run)
    binary, audit = audited_binary(link)
    if (source['link_audit_sha256'] != audit or source['binary'] != digest(binary)
            or digest(run + '/inputs/native') != digest(binary)):
        raise ValueError('Changed probe generation')
    tool = frontend(source)
    symbol = '_Z1fþ' if tool == 'cc1plus' else 'þe'
    checks = {}
    for name, data in files.items():
        if name in ('app', 'ok.o'):
            continue
        data.decode()
        checks[name] = normalize(data) == data
        if name == 'message.log':
            checks[name] &= data == assertion_diagnostic(tool)
        elif name == 'rejected.s':
            checks[name] &= data == (b'\t.file\t"message.cc"\n' if tool == 'cc1plus' else b'\t.file\t"message.c"\n')
        elif name == 'ok.s':
            checks[name] &= all(k in data for k in [(symbol + ':').encode(), b'main:'])
        elif name == 'names.s':
            checks[name] &= names_assembly(data)
        elif name in ('ok.c', 'ok.cc'):
            checks[name] &= data == (program(tool) + '\n').encode()
        elif name not in ('build.log', 'status.log'):
            checks[name] &= data == GATE
    artifacts = [elf_record(name, files[name], kind, ['main', symbol], [])
                 for name, kind in [('ok.o', 1), ('app', 2)]]
    passed = all(checks.values()) and all(v['passed'] for v in artifacts)
    save(run + '/guest/probe-audit.json', dict(accepted=False, execution_passed=passed, checks=checks,
         artifacts=artifacts, binary=source['binary'], link_audit_sha256=audit,
         commands_sha256=digest(run + '/guest/commands.log'), session_sha256=digest(run + '/guest/acceptance.json')))
    print(tool.upper() + '_EXECUTION_PASSED=' + str(passed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['image', 'native', 'replay', 'audit', 'probe', 'verify'])
    parser.add_argument('--frontend', choices=['cc1', 'cc1plus'], default='cc1')
    parser.add_argument('--reference', choices=['first', 'last', 'packed-first', 'packed-second'])
    parser.add_argument('--cycle', nargs=2, metavar=('INSTALLATION', 'OBJECTS'))
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('evidence', nargs='?')
    args = parser.parse_args()
    if args.action == 'native':
        from toolchain_link_inputs import prepare_native
        prepare_native(args.base, args.run, args.frontend, args.reference)
    elif args.action == 'image':
        prepare(args.base, args.run, args.frontend, *(args.cycle or []))
    else:
        if not args.evidence:
            parser.error('Specify map directory or audited link directory')
        operation = dict(replay=replay, audit=audit_link, probe=probe_image, verify=audit_probe)
        operation[args.action](args.base, args.run, args.evidence)
    raise SystemExit(2)
