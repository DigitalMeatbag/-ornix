"""Private offline static link trials. No installation or candidate execution."""
import os
import sys
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
from toolchain_frontend_guest import MEASURE
from toolchain_lexer_objects import SDK
from toolchain_pack import enable
from toolchain_reference import read, require
import toolchain_preprocess as tp

FLEX = {'lexer-380-173': 'f6218034af5f1d6b77415ac523aca1d173aaf27f15e4d4b6c40b108649b752bb'}
M4 = {
    'lexer-370-173': 'a23d5ccc9f2b9aa5ea1501a321eebff5cd44b02349d97eac1b501ebda01d583e',
    'lexer-371-174': '6bdbcbe25d1057a6e5317cfa1cc0ded7e9e9e5c7a8abff6b2445bab08f1e57f2',
    'lexer-372-174': '01cd19e8361667fc2925f31ddf951aca50c1081645b3c429c004d0c6773b6255',
    'lexer-373-174': 'c24b15de04ba2918df2b17c639068961cf16e3351bf4b0b8ff836d5f36480bed',
    'lexer-374-174': '74db6c7f4999e9a606d726470438906747cc5e1a0536f5454f972a2e73bb07ca',
    'lexer-375-174': 'e8dde876f923787c7fa85ac6b7bb352bfcba4b7e3776a2ba2ed3cb370fe843f9',
    'lexer-376-174': 'd42ba8a3abdc87fe862c0e76cd0def75e6c19027b3539404d629063266ed014d',
    'lexer-377-174': 'f9090842cbab22ac2f67e88e9b0b31bb5556b863ae39facc25d36c2998a22cd2',
    'lexer-378-174': '584b4192b7f5be1318277c7b76f4a96fd725be467fe37b1766f73a51ea820649',
    'lexer-379-173': '6ef9f50a53750074ff51d1f4817390a963c9196526dc9e0fedd2b5df38d35217',
    'lexer-383-177': '63a9fdc775b7296ddf3a4f36cda296658745c332382d40b63b02b3fda9ef590d',
}


M4_REPEAT = {
    'lexer-390-178': 'dd0ac2f00a8c3186ca771b3cd159af21c437b4d17f4e7404b2bc72cc74aa34bd',
    'lexer-391-178': '649d0eec5d4f812de206de8beedb909a59800fcf34075fb115687316e272daec',
    'lexer-392-178': '974bd1f914752f82c4bbfcbd34e2dc3072a3f2e2e78c0edb517ad24c3eb7d381',
    'lexer-393-178': 'ff2706c404322d3a5013d991b6b120e384fcf8398137eb5ff7a48a91e141644c',
    'lexer-394-178': '5794dfbab4dfae3f3388bc0f94315da1141d8c392315f5d283b45ef1504cdf22',
    'lexer-395-178': '7669a97835c606868313712e8d14037da62b0f8d1b8397c3d85515b9bdebb153',
    'lexer-396-178': '139b7002054aedd429cad268567db79593cd76693d5e4ae4405db03d9d0a900f',
    'lexer-397-178': '773cbe70b8536e3c813dd61016e9ce4ea8424edbb11de4f471b24a3c07f06d89',
    'lexer-398-178': 'fe1f715ca51947d7778fb8c332358a1eef4820ef8e6941b8927fce306d107b6a',
    'lexer-399-178': '77978eaab775bf28ec486195f7854dc5658783e14d8804d7e1cc43b6aee6214e',
}
FLEX_REPEAT = {
    'lexer-400-178': 'bc1f0c3f2f895e66d8b769dc2d95abe83c0264df0259eda6069a81d51d114a92',
}


def objects(base, runs):
    files = {}
    for run, pin in runs.items():
        root = base+'/'+run+'/guest/'
        audit = read(root+'lexer-audit.json', pin)
        guest = read(root+'acceptance.json', audit['session'])
        require(not audit['accepted'] and not audit['installed'] and not guest['guest_exit']
                and digest(root+'serial.log') == guest['transcript_sha256'], run)
        for stem, row in audit['objects'].items():
            if not row['passed']:
                from toolchain_lexer_objects import REPAIR
                require(int(stem[1:]) in REPAIR and row['usage']['wait_status'] and
                        read_bytes(root+'artifacts/'+stem+'.result') == b'REJECTED\n', stem)
                continue
            require(row['passed'] and row['elf']['passed'] and not row['unexpected'] and
                    not row['usage']['wait_status'] and not row['tables'], stem)
            data = read_bytes(root+'artifacts/'+stem+'.result')
            file = stem+'.o'
            require(sha(data) == guest['artifacts'][stem+'.result'] == row['elf']['sha256']
                    and file not in files and elf_record(file, data, 1, [], []) == row['elf'], file)
            files[file] = data
    return files


def plan(base, number):
    runs = {381: FLEX, 382: M4, 401: FLEX_REPEAT, 402: M4_REPEAT}[number]
    flex = number in (381, 401)
    files = objects(base, runs)
    require(sorted(files) == ['u%03d.o' % i for i in range(22 if flex else 191)], number)
    if flex:
        shared = [i for i in range(22) if i not in (12, 16)]
        links = dict(stage1flex=[12]+shared, flex=shared+[16])
    else:
        links = dict(m4=list(range(180, 191)))
    for key, order in links.items():
        files[key+'.rsp'] = ''.join('/src/repro/u%03d.o\n' % i for i in order).encode()
    files['measure.c'] = MEASURE
    installed = base+'/native-pair-2'
    read(installed+'/package/package.json', SDK)
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  lexer_links=links, producers=runs, sdk=SDK,
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    enable(base, source, files)
    return source, files


def steps(source):
    rows = [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']]
    for key in source['lexer_links']:
        tail = '-lm'
        if key == 'm4':
            for start in range(0, 180, 90):
                names = ' '.join('u%03d.o' % i for i in range(start, start+90))
                rows.append(['ARCHIVE', 'cd /src/repro && /usr/bin/ar rcsD libm4.a '+names, ''])
            rows.append(['RETURN', 'cp /src/repro/libm4.a libm4.a', 'libm4.a'])
            tail = 'libm4.a'
        cmd = (f'./measure usage.log {key} /usr/bin/gcc -O2 -g0 -fno-jump-tables -static -no-pie '
               f'-o {key} @/src/repro/{key}.rsp {tail} 2> {key}.log')
        rows.append(['LINK', cmd, f'{key} {key}.log usage.log'])
    return rows


def verify(base, run, number, prove=False):
    source, outputs = session(base, run)
    expected, inputs = plan(base, number)
    require(source == expected, run)
    tp.check_image(run, source, inputs)
    usage = tp.usage_records(outputs['usage.log'])
    require(set(usage) == set(source['lexer_links']), run)
    if 'm4' in usage:
        from toolchain_proof import archive_members
        names = ['u%03d.o' % i for i in range(180)]
        require(archive_members(outputs['libm4.a']) == [(name, inputs[name]) for name in names], run)
    results = {}
    for key in usage:
        data = outputs[key]
        require(not outputs[key+'.log'] and not usage[key]['wait_status'] and usage[key]['max_rss_kib'] > 0, key)
        evidence = []
        if prove:
            from toolchain_driver_proofs import proofs
            evidence = proofs(base, {key: data})[key]
            require(key == 'm4' and len(evidence) == 16 and
                    all(v['status'] == 'proven' for v in evidence), key)
        record = elf_record(key, data, 2, ['main'], evidence)
        errors = tp.declared_tables(tp.Image(data), data)
        results[key] = dict(elf=record, tables=errors, passed=record['passed'] and not errors)
        print(key, results[key]['passed'], record['candidates'])
    report = dict(accepted=False, installed=False, links=results, usage=usage,
                  session=digest(run+'/guest/acceptance.json'))
    file = run+('/guest/lexer-proven.json' if prove else '/guest/lexer-link-audit.json')
    if os.access(file, os.F_OK):
        require(read(file) == report, file)
    else:
        save(file, report)


if __name__ == '__main__':
    base, run, arg = sys.argv[1:4]
    if sys.argv[4:] in (['--audit'], ['--prove']):
        verify(base, run, int(arg), sys.argv[4:] == ['--prove'])
    else:
        require(len(sys.argv) == 4, 'arguments')
        source, files = plan(base, int(arg))
        os.mkdir(run)
        for name, data in files.items():
            put(run+'/inputs/'+name, data)
        save(run+'/inputs/projections.json', source)
        package(base, run, source)
    raise SystemExit(2)
