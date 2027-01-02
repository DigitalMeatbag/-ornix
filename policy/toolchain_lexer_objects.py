"""Native object diagnostics. Do not execute or install any candidate."""
import os
import sys
from toolchain_as import read_bytes, digest, elf_record, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
from toolchain_frontend_guest import MEASURE, usage_records
from toolchain_pack import enable
from toolchain_reference import read, require
import toolchain_preprocess as tp

PINS = dict(m4='555cd81dda5c127bf55a2ad8a7078bb2288e1c9d5f899b2f2593ed276a63784b',
            flex='649d64dc190cefa74c616dd11c5f7107bffd8fd33042101cca23f5e845d44bb0')
SDK = 'c6e815384ed39c09028bf22c4ea0cb58953b4f9047d741662221f5c3fa2afac1'


REPAIR = (86, 88, 93, 99, 107, 121, 135, 173)


def plan(base, number):
    repeat = number in range(390, 401)
    if repeat:
        number -= 20
    require(number in range(370, 381) or number == 383, number)
    tool = 'flex' if number == 380 else 'm4'
    key = '/'+tool+'.json'
    pin = PINS[tool]
    src = read(base+('/lexer-inputs-3-80' if repeat else '/lexer-inputs-2-80')+key, pin)
    require(digest(base+('/lexer-inputs-2-80' if repeat else '/lexer-inputs-3-80')+key) == pin, tool)
    groups = {}
    for obj, deps in src['dependencies'].items():
        row = groups.setdefault(deps[0], dict(units=[], dependencies=deps))
        require(row['dependencies'] == deps, obj)
        row['units'].append(obj)
    require(len(groups) == (22 if tool == 'flex' else 191), tool)
    files = {'measure.c': MEASURE}
    selected = {}
    for i, (name, row) in enumerate(sorted(groups.items())):
        if number == 383:
            if i not in REPAIR:
                continue
        elif tool == 'm4' and i//20 != number-370:
            continue
        selected['u%03d' % i] = row
        for file in row['dependencies']:
            data = src['files'][file]
            files[file] = tp.checked(file, data['text'].encode(), data['canonical'])
    if number == 383 or repeat and any('u%03d' % i in selected for i in REPAIR):
        for key, name in [('stdckdint.h', 'lexer-checked.h'), ('check.c', 'lexer-check.c')]:
            files[key] = tp.checked(key, read_bytes('/repo/guest/'+name))
    installed = base+'/native-pair-2'
    read(installed+'/package/package.json', SDK)
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  lexer_objects=selected, tool=tool, inputs_pin=pin, sdk=SDK,
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    if repeat:
        source['input_generation'] = 3
    enable(base, source, files)
    return source, files


def steps(source):
    result = [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']]
    repair = any(v['file'] == 'stdckdint.h' for v in source['projections'])
    if repair:
        result += [['CONTROL', '/usr/bin/gcc -Werror -O2 -I/src/repro /src/repro/check.c -o check', 'check'],
                   ['RUN', './check', '']]
    for stem, row in source['lexer_objects'].items():
        name = row['dependencies'][0]
        package = name.split('/')[0]
        opts = '-I$d/'+package+'/src ' if '/src/' in name else ''
        if source['tool'] == 'm4':
            opts += '-I$d/'+package+'/lib -D_GNU_SOURCE '
        else:
            opts += """'-DLOCALEDIR="/usr/share/locale"' """
        if repair and int(stem[1:]) in REPAIR:
            opts += '-include stdalign.h ' if stem == 'u099' else '-I$d '
        # Preserve failures as explicit diagnostics in separate result envelopes.
        cmd = (f'd=/src/repro && if ./measure usage.log {stem} /usr/bin/gcc -DHAVE_CONFIG_H ' + opts +
               f'-g0 -O2 -fno-jump-tables -MD -MF {stem}.d -c $d/{name} -o {stem}.result 2> {stem}.log; '
               f'þen test -s {stem}.result && test -s {stem}.d; else echo REJECTED > {stem}.result && '
               f'echo REJECTED > {stem}.d; fi')
        require(len(cmd.encode()) <= 840, name)
        result.append(['COMPILE', cmd, f'{stem}.result {stem}.d {stem}.log usage.log'])
    return result


def verify(base, run, number):
    source, outputs = session(base, run)
    expected, inputs = plan(base, number)
    require(source == expected, run)
    sdk = read(source['installation']+'/package/package.json', SDK)['sdk_sha256']
    headers = {'/'+k: v for k, v in sdk.items()}
    tp.check_image(run, source, inputs, headers)
    usage = usage_records(outputs['usage.log'])
    require(set(usage) == set(source['lexer_objects']), run)
    rows = {}
    if 'check.c' in inputs:
        require(elf_record('check', outputs['check'], 2, ['main'], [])['passed'], 'ariþmetic')
    for stem, item in source['lexer_objects'].items():
        data = outputs[stem+'.result']
        deps = outputs[stem+'.d']
        log = outputs[stem+'.log']
        row = dict(usage=usage[stem], diagnostics=sha(log), passed=False)
        if usage[stem]['wait_status']:
            require(data == deps == b'REJECTED\n' and log, stem)
        else:
            record = elf_record(stem+'.o', data, 1, [], [])
            names = [tp.lexical(k) for k in deps.decode().replace('\\\n', ' ').split(':', 1)[1].split()]
            allowed = set(headers) | {'/src/repro/'+file for file in item['dependencies']}
            if 'check.c' in inputs and int(stem[1:]) in REPAIR:
                target = '/usr/include/stdalign.h' if stem == 'u099' else '/src/repro/stdckdint.h'
                require(target in names, stem)
                allowed.add(target)
            extra = sorted(set(names)-allowed)
            errors = tp.declared_tables(tp.Image(data), data)
            row.update(elf=record, actual=names, unexpected=extra, tables=errors,
                       passed=bool(record['passed'] and not errors and not log and not extra and
                                   usage[stem]['max_rss_kib'] > 0 and
                                   names[0] == '/src/repro/'+item['dependencies'][0]))
        rows[stem] = row
    report = dict(accepted=False, installed=False, objects=rows, session=digest(run+'/guest/acceptance.json'),
                  passed=all(v['passed'] for v in rows.values()))
    file = run+'/guest/lexer-audit.json'
    if os.access(file, os.F_OK):
        require(read(file) == report, file)
    else:
        save(file, report)
    print('OBJECTS', sum(v['passed'] for v in rows.values()), len(rows))


if __name__ == '__main__':
    base, run, arg = sys.argv[1:4]
    if sys.argv[4:] == ['--audit']:
        verify(base, run, int(arg))
    else:
        require(len(sys.argv) == 4, 'arguments')
        source, files = plan(base, int(arg))
        os.mkdir(run)
        for name, data in files.items():
            put(run+'/inputs/'+name, data)
        save(run+'/inputs/projections.json', source)
        package(base, run, source)
    raise SystemExit(2)
