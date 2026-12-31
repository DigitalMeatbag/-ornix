"""Reproduce c++config.h using inherited answers in a private guest."""
import argparse
import json
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_consume import manifest, pinned, COMPARE
from toolchain_extract import put
from toolchain_version import lineage, INDEX
from toolchain_wrapper import compare
import toolchain_preprocess as tp

NAME = 'c++config.h'


STAMPS = ('namespace-version', 'visibility', 'extern-template', 'dual-abi',
          'cxx11-abi', 'allocator-new', 'float128')


def stamp_values(make):
    lines = make.splitlines()
    result = {}
    for name in STAMPS:
        target = b'stamp-' + name.encode()
        if lines.count(target + b':') != 1:
            raise ValueError('Ambiguous stamp rule')
        i = lines.index(target + b':')
        values = ([b"'define _GLIBCXX_USE_FLOAT128 1'", b"'undef _GLIBCXX_USE_FLOAT128'"]
                  if name == 'float128' else [b'0', b'1'])
        value, = [v for v in values if lines[i+1:i+2] == [b'\techo ' + v + b' > ' + target]]
        result[name] = value.strip(b"'")
    return result


def plan(base,number):
    if number<170:raise ValueError('Reserved selector')
    cfg=lineage(base);key='frontend-sources-2/projections.json'
    root=manifest(base,key,tp.PINS[key])['root'];sub='x86_64-pc-linux-musl/libstdc++-v3/include/'
    folder=root+'/build/'+sub
    make=pinned(folder+'Makefile',cfg['files'][sub+'Makefile'])
    template=pinned(root+'/input/gcc-9.5.0/libstdc++-v3/include/bits/c++config',cfg['files']['libstdc++-v3/include/bits/c++config'])
    stamps = (stamp_values(make) if number in (276, 284, 350) else
              {n: read_bytes(folder+'stamp-'+n).strip() for n in STAMPS})
    date=read_bytes(root+'/input/gcc-9.5.0/gcc/DATESTAMP').strip()
    release=read_bytes(root+'/input/gcc-9.5.0/gcc/BASE-VER').strip().split(b'.')[0]
    config=read_bytes(folder+'../config.h')
    pairs=[(b'define __GLIBCXX__',b'define __GLIBCXX__ '+date),(b'define _GLIBCXX_RELEASE',b'define _GLIBCXX_RELEASE '+release)]
    for name,stamp in [('INLINE_VERSION','namespace-version'),('HAVE_ATTRIBUTE_VISIBILITY','visibility'),('EXTERN_TEMPLATE','extern-template'),('USE_DUAL_ABI','dual-abi'),('USE_CXX11_ABI','cxx11-abi'),('USE_ALLOCATOR_NEW','allocator-new')]:
        old=('define _GLIBCXX_'+name).encode();end=b'\n' if name=='EXTERN_TEMPLATE' else b''
        pairs.append((old+end,b' '+old+b' '+stamps[stamp]+end))
    pairs.append((b'define _GLIBCXX_USE_FLOAT128',stamps['float128']))
    if re.search(rb'^[\t ]*#[\t ]*define[\t ]+_GLIBCXX_LONG_DOUBLE_COMPAT[\t ]+1[\t ]*$',config,re.M):
        pairs.append((b'#undef _GLIBCXX_LONG_DOUBLE_COMPAT\n',b'#define _GLIBCXX_LONG_DOUBLE_COMPAT 1\n'))
    changes=[(n,b'_GLIBCXX_'+(n[1:] if n[:1]==b'_' else n)) for n in [b'HAVE_',b'PACKAGE',b'VERSION',b'WORDS_',b'LT_OBJDIR',b'STDC_HEADERS',b'_DARWIN_USE_64_BIT_INODE',b'_FILE_OFFSET_BITS',b'_LARGE_FILES',b'ICONV_CONST']]
    first=template
    for old,new in pairs:first=first.replace(old,new)
    second=config
    for old,new in changes:second=second.replace(old,new)
    second=b''.join(l for l in second.splitlines(keepends=True) if not re.search(rb'[\t ]_GLIBCXX_LONG_DOUBLE_COMPAT[\t ]',l))
    expected=first+second+b'\n#endif // _GLIBCXX_CXX_CONFIG_H\n'
    item=cfg['headers']['c++config.h']
    if expected!=pinned(item['origin'],item['sha256']) or expected!=pinned(item['view'],item['sha256']):raise ValueError('SDK reconstruction differs')
    def array(n,items):return 'static const char *const '+n+'[] = {'+','.join(json.dumps(normalize(v).decode(),ensure_ascii=False) for v in items)+'};\n'
    settings=(array('keys',[a for a,b in pairs])+array('values',[b for a,b in pairs])+array('config_keys',[a for a,b in changes])+array('config_values',[b for a,b in changes])+'#define COUNT '+str(len(pairs))+'\n#define CONFIG_COUNT '+str(len(changes))+'\n').encode()
    files={'settings.h':settings,'template.in':normalize(template),'config.in':normalize(config),'gmp.c':read_bytes('/repo/guest/cxxconfig.c'),'make-utf8.h':read_bytes('/repo/guest/make-utf8.h')}
    if number == 350:
        # Configured values above are comparison oracles only.
        upstream = root+'/input/gcc-9.5.0/libstdc++-v3/'
        rules = pinned(upstream+'include/Makefile.am',
                       '9600ca6dafefd0d4c56fdf229bdf4ee5478a2bd0d6c09d46e73e648ef5326ca9')
        pinned(upstream+'acinclude.m4', 'aa7f599cfaf3ba089abec2cf56b28e728176ccc498bf0f6af18740b865bb9a58')
        files['stamps.in'] = b''.join(rules.splitlines(True)[1230:1277])
        files['policy.c'] = read_bytes('/repo/guest/sdk-policy.c')
        for j, i in enumerate((2, 4, 5, 6, 7)):
            literal = json.dumps(pairs[i][1].decode()).encode()
            if settings.count(literal) != 1:
                raise ValueError('Changed policy field')
            settings = settings.replace(literal, ('SDK_P%d' % j).encode())
        settings = b'#include <policy-local.h>\n'+settings
    if number in (284, 350):
        files['features.cpp'] = read_bytes('/repo/guest/sdk-features.cpp')
        for i, macro in [(3, b'SDK_VISIBLE'), (8, b'SDK_QUAD')]:
            literal = b'"'+pairs[i][1]+b'"'
            if settings.count(literal) != 1:
                raise ValueError('Changed capability field')
            settings = settings.replace(literal, macro)
        files['settings.h'] = b'#include <features-local.h>\n' + settings
    native_config=None
    if number>=173:
        from toolchain_sdkconfig_inputs import config_input
        native,native_config=config_input(base)
        if native!=files['config.in']:raise ValueError('Native configuration differs')
        files['config.in']=native
    for name,data in files.items():tp.checked(name,data)
    installed=base+'/native-pair-2'
    source=dict(accepted=False,installation=installed,frontends=tp.native_tools(installed),
                cxxconfig=dict(number=number,inherited=True,native_config=native_config,make=sha(make),config=sha(config),stamps={k:sha(v) for k,v in stamps.items()},expected=sha(expected)),
                projections=[dict(file=k,sha256=sha(v)) for k,v in sorted(files.items())])
    if native_config is None:source['cxxconfig'].pop('native_config')
    return source,files,expected


def steps(number=None):
    rows = [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/gmp.c -I/src/repro -o gmpgen 2> cc.log',
             'gmpgen cc.log'],
            ['REJECT', 'if ./gmpgen invalid > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './gmpgen > c++config.h 2> generate.log', 'c++config.h generate.log']]


    if number not in (284, 350):
        return rows
    rows[0][1] = rows[0][1].replace('-I/src/repro', '-I. -I/src/repro')
    if number == 350:
        rows = [
            ['POLICY', '/usr/bin/gcc -Wall -Werror -O2 -static -no-pie /src/repro/policy.c -o policy', 'policy'],
            ['SWITCHES', './policy no yes yes new new > policy-local.h', 'policy-local.h'],
            ['VERSIONED', './policy gnu-versioned-namespace no yes new malloc > versioned.h', 'versioned.h'],
            ['SINGLE', './policy no yes no new new > single.h', 'single.h'],
            ['INVALID', 'if ./policy no yes yes new invalid > invalid.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'invalid.log']] + rows
    return [['FEATURES', '/usr/bin/g++ -Werror -c /src/repro/features.cpp -o features.o', 'features.o'],
            ['FLINK', '/usr/bin/gcc -static -no-pie features.o -o features', 'features'],
            ['FRUN', './features > features-local.h', 'features-local.h']] + rows


def capabilities(outputs):
    from toolchain_evidence import Image
    from toolchain_host_finish import section
    data = outputs['features.o']
    image = Image(data)
    i, = [i for i, v in enumerate(image.symbols) if v['name'] == 'sdk_quad']
    if (image.symbols[i]['size'] != 16 or section(image, '.symtab')[24*i+5] != 2 or
            outputs['features-local.h'] !=
            b'#define SDK_VISIBLE " define _GLIBCXX_HAVE_ATTRIBUTE_VISIBILITY 1"\n'
            b'#define SDK_QUAD "define _GLIBCXX_USE_FLOAT128 1"\n'):
        raise ValueError('Unexpected SDK feature result')
    return [elf_record(k, outputs[k], kind, ['main', 'sdk_quad'], [])
            for k, kind in [('features.o', 1), ('features', 2)]]


def policy_output(values):
    names = ('INLINE_VERSION', 'EXTERN_TEMPLATE', 'USE_DUAL_ABI', 'USE_CXX11_ABI', 'USE_ALLOCATOR_NEW')
    return ''.join('#define SDK_P%d " define _GLIBCXX_%s %s%s"\n' %
                   (i, name, values[i], '\\n' if i == 1 else '') for i, name in enumerate(names)).encode()


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed cxxconfig recipe')
    tp.check_image(run, source, files)
    elf = elf_record('gmpgen', outputs['gmpgen'], 2, ['main'], [])
    checks = {NAME: compare(NAME, outputs[NAME], expected)}
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and all(r['canonical_equal'] for r in checks.values())
    extra = {}
    if number == 350:
        from toolchain_evidence import Image
        data = outputs['policy']
        extra['switches'] = elf_record('policy', data, 2, ['main'], [])
        passed = (passed and extra['switches']['passed'] and not tp.declared_tables(Image(data), data)
                  and not outputs['invalid.log'] and outputs['policy-local.h'] == policy_output('01111')
                  and outputs['versioned.h'] == policy_output('10000')
                  and outputs['single.h'] == policy_output('01001'))
    if number in (284, 350):
        extra['features'] = capabilities(outputs)
        passed = passed and all(v['passed'] for v in extra['features'])
    return dict(**extra, accepted=False, tools_installed=False, cxxconfig_passed=passed, artifact=elf,
                diagnostics=logs, comparisons=checks, session_sha256=digest(run + '/guest/acceptance.json')), outputs


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--audit', action='store_true')
    a = parser.parse_args()
    if a.audit:
        report, data = verify(a.base, a.run, a.number)
        dest = a.run + '/guest/cxxconfig-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained cxxconfig audit')
        save(dest, report)
        print('CXXCONFIG_PASSED', report['cxxconfig_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['cxxconfig'], sorted(files), steps(a.number))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
