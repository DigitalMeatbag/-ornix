"""Private scanner generation from pinned native executables."""
import hashlib
import os
import sys
from glyph import normalize
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import pinned
from toolchain_extract import archive_members, put
from toolchain_frontend_guest import MEASURE
from toolchain_gtype import GRAMMAR, LEXER, SEED
from toolchain_lexer_objects import PINS
from toolchain_lexer_seed import SOURCES
from toolchain_pack import enable
from toolchain_reference import read, require
import toolchain_preprocess as tp

TOOLS = {
    'lexer-381-175': ('lexer-link-audit', '958da03bd64f055caac4b1146187391ecca2c664524d2ca0ad9986bcf3af3eac'),
    'lexer-382-179': ('lexer-proven', '346c7a75d4b3b1371deaf2b8aed8e6ab2a86e93d5cc800f0672b7efa33bca54c')}
SCAN = 'f4bc161fee2a375745405a2b82dddb0c87c4a1b5f00b36304f0daa6054dcd527'
REPEAT = {
    'lexer-401-181': ('lexer-link-audit', 'b24fb10dc0c7da3f40866fe66248c0e9f70742cdbceb37058c141b3f0b81bb23'),
    'lexer-402-181': ('lexer-proven', 'c250021536ea6278b380803203f060f7e23a3874aee3ec8ba16aba0fedcb0fb5')}


def tools(base, runs):
    files = {}
    for run, (name, pin) in runs.items():
        folder = base+'/'+run+'/guest/'
        audit = read(folder+name+'.json', pin)
        guest = read(folder+'acceptance.json', audit['session'])
        require(not guest['guest_exit'] and not guest['accepted'] and not audit['accepted']
                and not audit['installed'] and digest(folder+'serial.log') == guest['transcript_sha256'], run)
        for key, row in audit['links'].items():
            data = pinned(folder+'artifacts/'+key, guest['artifacts'][key])
            require(row['passed'] and not row['tables'] and row['elf']['passed']
                    and elf_record(key, data, 2, ['main'], row['elf']['proofs']) == row['elf'], key)
            files[key+'.bin'] = data
    require(set(files) == {'m4.bin', 'flex.bin', 'stage1flex.bin'}, 'private tools')
    return files


def plan(base, number):
    require(number in (384, 385, 386, 405, 406), number)
    producers = REPEAT if number in (386, 406) else TOOLS
    files = tools(base, producers)
    archive = base+'/78-flex-2.6.4.tar.gz'
    require(hashlib.sha512(read_bytes(archive)).hexdigest() == SOURCES['flex-2.6.4'], archive)
    name = 'flex-2.6.4/src/scan.l'
    data = archive_members(archive, {name})[name]
    require(sha(data) == SCAN, name)
    root = read(base+'/seed-23/attempt.json', SEED)['attempt_directory']+'/generator/'
    text = {'scan.l': normalize(data), 'lexer.l': normalize(pinned(root+'lexer.l', GRAMMAR)),
            'run.c': read_bytes('/repo/guest/lexer-run.c'), 'measure.c': MEASURE}
    if number != 384:
        text['name.c'] = read_bytes('/repo/guest/lexer-name.c')
    if number in (405, 406):
        from toolchain_lexer_links import plan as link_plan
        from toolchain_lexer_objects import plan as object_plan
        _, objects = link_plan(base, 381 if number == 405 else 401)
        source, headers = object_plan(base, 380 if number == 405 else 400)
        for file in source['lexer_objects']['u016']['dependencies'][1:]:
            files[file] = headers[file]
        for key in objects['flex.rsp'].decode().splitlines()[:-1]:
            file = key.removeprefix('/src/repro/')
            files[file] = objects[file]
        text['flex.rsp'] = objects['flex.rsp'].replace(b'/src/repro/u016.o', b'u016.result')
    files.update({k: tp.checked(k, v) for k, v in text.items()})
    installed = base+'/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  lexer_native=number, producers={k: v[1] for k, v in producers.items()},
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    enable(base, source, files)
    return source, files, root


def steps(number):
    result = [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', ''],
              ['BUILD', '/usr/bin/gcc -Werror -O2 /src/repro/run.c -o run', 'run']]
    for key in ('m4', 'stage1flex', 'flex'):
        result.append(['COPY', f'cp /usr/bin/gcc {key} && cat /src/repro/{key}.bin > {key} && '
                       f'cmp {key} /src/repro/{key}.bin && ./{key} --version > {key}.txt', key+'.txt'])
    result += [['GRAMMAR', 'cp /src/repro/scan.l scan.l && cp /src/repro/lexer.l lexer.l', ''],
               ['SCANNER', './measure usage.log scan ./run ./m4 ./stage1flex -o stage1scan.c ./scan.l', 'stage1scan.c'],
               ['LEXER', './measure usage.log lexer ./run ./m4 ./flex -o lexer.c lexer.l', 'lexer.c usage.log'],
               ['NAME', './run ./m4 ./flex -o alternate.c lexer.l', 'alternate.c'],
               ['MISSING', 'if ./measure negative.log negative ./run ./absent ./flex -o bad.c lexer.l '
                '> missing.log 2>&1; þen exit 1; else test -s negative.log; fi', 'missing.log negative.log']]
    if number != 384:
        result[5:6] = [
            ['ADAPTER', '/usr/bin/gcc -Werror -O2 /src/repro/name.c -o adapter', 'adapter'],
            ['COLLISION', 'if ./adapter restore < /src/repro/scan.l > collision.log; '
             'þen exit 1; else test "$?" = 2; fi', 'collision.log'],
            ['GRAMMAR', './adapter project < /src/repro/scan.l > scan.l && cp /src/repro/lexer.l lexer.l', 'scan.l']]
        result.insert(9, ['RESTORE', './adapter restore < stage1scan.c > scanner.c', 'scanner.c'])
    if number in (405, 406):
        result[9:10] = [
            ['RESTORE', './adapter restore < stage1scan.c > scanner.c && '
             'cp scanner.c /src/repro/flex-2.6.4/src/stage1scan.c', 'scanner.c'],
            ['COMPILE', 'd=/src/repro/flex-2.6.4/src && ./measure usage.log compile /usr/bin/gcc '
             """-DHAVE_CONFIG_H -I$d '-DLOCALEDIR="/usr/share/locale"' -g0 -O2 -fno-jump-tables """
             '-MD -MF u016.d -c $d/stage1scan.c -o u016.result', 'u016.d u016.result'],
            ['LINK', './measure usage.log link /usr/bin/gcc -O2 -g0 -fno-jump-tables -static -no-pie '
             '-o flex @/src/repro/flex.rsp -lm && cmp flex /src/repro/flex.bin', 'flex']]
    return result


def verify(base, run, number):
    source, outputs = session(base, run)
    expected, files, root = plan(base, number)
    require(source == expected, run)
    tp.check_image(run, source, files)
    wrapper = elf_record('run', outputs['run'], 2, ['main'], [])
    negative = tp.usage_records(outputs['negative.log'])
    require(wrapper['passed'] and outputs['missing.log'] == b'flex: fatal internal error, exec of ./absent failed\n' and
            negative['negative']['wait_status'] in (256, 13), 'M4 control')
    usage = tp.usage_records(outputs['usage.log'])
    stages = {'scan', 'lexer'}
    if number in (405, 406):
        from toolchain_lexer_links import FLEX, FLEX_REPEAT
        run_id, = (FLEX if number == 405 else FLEX_REPEAT)
        root_dir = base+'/'+run_id+'/guest/'
        pins = FLEX if number == 405 else FLEX_REPEAT
        audit = read(root_dir+'lexer-audit.json', pins[run_id])
        previous = read(root_dir+'acceptance.json', audit['session'])
        for key in ('u016.d', 'u016.result'):
            require(sha(outputs[key]) == previous['artifacts'][key], key)
        require(outputs['flex'] == files['flex.bin'], 'native scanner link')
        stages.update(('compile', 'link'))
    require(set(usage) == stages and all(not row['wait_status'] and row['max_rss_kib'] > 0
                                                   for row in usage.values()), 'generation')
    for key, version in [('m4', '1.4.20'), ('flex', '2.6.4'), ('stage1flex', '2.6.4')]:
        require(version.encode() in outputs[key+'.txt'].splitlines()[0], key)
    reference = read(base+'/lexer-inputs-2-80/flex.json', PINS['flex'])['files']
    scanner = reference['flex-2.6.4/src/stage1scan.c']['text'].encode()
    local = outputs['lexer.c']
    actual = b'#include "bconfig.h"\n'+local
    prior = normalize(pinned(root+'lexer.c', LEXER))
    converted = []
    lines = []
    for i, line in enumerate(actual.splitlines(True), 1):
        new = line.replace(b'"lexer.', b'"'+normalize(root.encode())+b'lexer.') if line[:6] == b'#line ' else line
        if new != line:
            lines.append(i)
        converted.append(new)
    alt = outputs['alternate.c']
    require(alt != local and alt.replace(b'"alternate.c"', b'"lexer.c"') == local, 'filename control')
    for key in ('lexer.c', 'stage1scan.c', 'alternate.c'):
        tp.checked(key, outputs[key])
    original, local_name = 'GROUP_WIÞ_PARAMS'.encode(), b'GROUP_OPTIONS'
    prefix = files['scan.l'].split(b'%x '+original, 1)[0]
    require(outputs['collision.log'] == prefix, 'name collision control')
    require(outputs['scan.l'] == files['scan.l'].replace(original, local_name) and
            outputs['stage1scan.c'] == scanner.replace(original, local_name) and
            outputs['scanner.c'] == scanner and
            elf_record('adapter', outputs['adapter'], 2, ['main'], [])['passed'], 'stage1scan')
    oracle = read(base+'/flex-77.json', 'c967a5c2ed1f5fe7ef41a11d4477c09234e29fdf61af2a505edd772c6a0e3046')
    require(b''.join(converted) == prior and len(lines) == 64 and lines == oracle['lines'], 'lexer')
    report = dict(accepted=False, installed=False, wrapper=wrapper, usage=usage, lines=lines, negative=negative,
                  scanner=sha(scanner), lexer=sha(local), projection=sha(prior),
                  session=digest(run+'/guest/acceptance.json'))
    file = run+'/guest/scanner-audit.json'
    if os.access(file, os.F_OK):
        require(read(file) == report, file)
    else:
        save(file, report)
    print('NATIVE_SCANNER_PASSED')


if __name__ == '__main__':
    base, run, arg = sys.argv[1:4]
    if sys.argv[4:] == ['--audit']:
        verify(base, run, int(arg))
    else:
        require(len(sys.argv) == 4, 'arguments')
        source, files, _ = plan(base, int(arg))
        os.mkdir(run)
        for name, data in files.items():
            put(run+'/inputs/'+name, data)
        save(run+'/inputs/projections.json', source)
        package(base, run, source)
    raise SystemExit(2)
