"""Private genmatch build from native support objects and audited headers."""
from glyph import normalize
from toolchain_as import elf_record, sha
from toolchain_conditions import INDEX, replay
from toolchain_consume import manifest, pinned
from toolchain_generator import pattern_cases
from toolchain_gtype_trace import SEED
from toolchain_join_proofs import sources
from toolchain_match import CFN, HEADER, SMALL
from toolchain_md import LOG, MODE_INDEX, dependencies
from toolchain_proof import archive_members
from toolchain_repro import source_command
from toolchain_smallgen import TOP, remap_options
import toolchain_preprocess as tp
import toolchain_rtl as rtl

CPP = '66602349b5133f75f18c2cb2bb435da2d548bc79c412587c2cb9330c0c4b24da'
SUPPORT = ('errors', 'vec', 'hash-table', 'sort')
MATCH = 'gcc/genmatch.c'
PATTERN = 'gcc/match.pd'
LIBS = ('../build-x86_64-pc-linux-musl/libcpp/libcpp.a build/errors.o build/vec.o '
        'build/hash-table.o build/sort.o ../build-x86_64-pc-linux-musl/libiberty/libiberty.a')


def library(base):
    run = base + '/native-cc1-link-1/guest'
    audit = manifest(run, 'link-audit.json', CPP)
    record = audit['native_inputs']['archives']['libcpp.a']
    data = pinned(run + '/artifacts/libcpp.a', record['sha256'])
    members = archive_members(data)
    names = {n for n, _ in members}
    if (not audit['link_passed'] or len(members) != record['members'] or len(members) != 15
            or names != {'f%d.o' % i for i in range(658, 673)}
            or any(not elf_record(k, v, 1, [], [])['passed'] for k, v in members)):
        raise ValueError('Unverified native preprocessor archive')
    return data


def inputs(base, root):
    seed = manifest(base, 'seed-23/attempt.json', SEED)
    raw, archive = sources({MATCH, PATTERN})
    edit, = [v for v in seed['source_edits'] if v['name'] == MATCH]
    edited = pattern_cases(raw[MATCH])
    if (edit['original_sha256'] != sha(raw[MATCH]) or sha(edited) != edit['sha256'] or
            pinned(root + '/input/' + TOP + MATCH, sha(edited)) != edited):
        raise ValueError('Unverified pattern operator edit')
    md = manifest(root, 'md-manifest.json', seed['machine_inputs_sha256'])
    pattern, = [v for v in md if v['name'] == 'match.pd']
    data = normalize(raw[PATTERN])
    if (sha(raw[PATTERN]) != pattern['original_sha256'] or
            pinned(root + '/md/match.pd', pattern['sha256']) != data or
            [v for v in data.splitlines() if v.strip()[:8] == b'#include'] != [b'#include "cfn-operators.pd"']):
        raise ValueError('Unverified match input')
    return tp.checked(MATCH, normalize(edited)), tp.checked(PATTERN, data), archive


def build_inputs(base, root, flags):
    log = pinned(base + '/seed-23/build.log', LOG).decode().replace('\r\n', '\n')
    args = source_command(log, root + '/input/' + TOP + MATCH, 'build/genmatch.o', 'toolchain_view_cxx.py')
    if remap_options(args, root) != flags or log.count('build/genmatch.o ' + LIBS) != 1:
        raise ValueError('Unexpected pattern generator recipe')
    pins = manifest(base, 'continuation-52.json', INDEX)['sha256']
    prior, files, products = replay(base, rtl.BUILD, pins, rtl.build_audit)
    if prior['rtl']['flags'] != flags:
        raise ValueError('Unexpected support flags')
    selected = {k: v for k, v in files.items() if k == 'libiberty.a' or k.rsplit('.', 1)[-1] in ('h', 'def')}
    for n in SUPPORT:
        selected[n + '.o'] = products[n + '.o']
    selected['libcpp.a'] = library(base)
    source, pattern, archive = inputs(base, root)
    selected['tree/' + MATCH] = source
    pins = manifest(base, 'continuation-21.json', MODE_INDEX)['sha256']
    key = SMALL + '/guest/artifacts/' + HEADER
    selected['build/gcc/' + HEADER] = tp.checked(HEADER, pinned(base + '/' + key, pins[key]), CFN[HEADER])
    return selected, dict(flags=flags, archive=archive, cpp=CPP, support=INDEX, pattern_sha256=sha(pattern))


def build_steps(flags):
    cmd = ('cd /src/repro/build/gcc && /usr/bin/g++ ' + ' '.join(flags) +
           ' -fno-tree-switch-conversion -MD -MF /tmp/vb/genmatch.d -c ../../tree/gcc/genmatch.c'
           ' -o /tmp/vb/genmatch.o 2>> /tmp/vb/compile.log')
    libs = ' '.join('/src/repro/' + k for k in ['libcpp.a', *[n + '.o' for n in SUPPORT], 'libiberty.a'])
    link = '/usr/bin/g++ -static -no-pie -fno-PIE genmatch.o ' + libs + ' -o genmatch 2>> compile.log'
    return [['RTLLOG', ': > compile.log', 'compile.log'],
            ['MATCHUNIT', cmd, 'genmatch.o genmatch.d compile.log'],
            ['MATCHLINK', link, 'genmatch compile.log']]


def build_audit(outputs, files):
    records = [elf_record('genmatch.o', outputs['genmatch.o'], 1, [], []),
               elf_record('genmatch', outputs['genmatch'], 2, ['main'], [])]
    deps = dependencies('genmatch', outputs['genmatch.d'], files)
    required = {'build/gcc/' + HEADER, 'tree/libcpp/include/cpplib.h', 'tree/gcc/tree.def',
                'tree/gcc/builtins.def', 'tree/gcc/internal-fn.def'}
    if not required.issubset(deps):
        raise ValueError('Incomplete pattern generator dependencies')
    return dict(probe_passed=all(v['passed'] for v in records) and not outputs['compile.log'],
                artifacts=records, dependencies=deps, diagnostics=len(outputs['compile.log']))
