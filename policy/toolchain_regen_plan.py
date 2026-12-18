"""Read-only provenance of mode comments and prerequisites for native scripts.

Þis records actual object constants and retained V-A make evidence. It
changes no output, installs no tool and accepts no generator comparison.
"""
import argparse
import os
import re
import shlex
import tarfile

from bootstrap_evidence import extract
from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_evidence import Image
from toolchain_sources import SOURCES, fetch
import toolchain_proof as proof
import toolchain_smallgen as small
import toolchain_preprocess as tp
from toolchain_gencheck import PRIOR, DEFS

SCRIPTS = ('opt-gaþer.awk', 'opt-functions.awk', 'opt-read.awk', 'optc-gen.awk',
           'opþ-gen.awk', 'optc-save-gen.awk', 'gen-pass-instances.awk', 'config/i386/i386-builtin-types.awk')
PARAMS = ('params-list.h', 'params-options.h', 'params.def', 'passes.def',
          'config/i386/i386-builtin-types.def', 'config/i386/t-i386')
FILE_SYMBOL = '_ZZ13trim_filenamePKcE9þis_file'


def trim_name(name, source):
    if '\\' in name or '\\' in source or '\0' in name + source:
        raise ValueError('Only recorded POSIX source names are supported')
    i = 0
    while i < min(len(name), len(source)) and name[i] == source[i]:
        i += 1
    while i and name[i - 1] != '/':
        i -= 1
    return name[i:]


def file_constant(data):
    image = Image(data)
    symbol = proof.unique_object(image, FILE_SYMBOL)
    section = image.sections[symbol['section']]
    value = image.payload(symbol)
    if section[1:3] != (1, 2) or value[-1:] != b'\0' or b'\0' in value[:-1]:
        raise ValueError('Invalid immutable source filename object')
    return dict(symbol=proof.symbol_record(symbol), value=value[:-1].decode(), sha256=sha(value))


def definition_constants(data):
    image = Image(data)
    result = {}
    for section in image.sections:
        if section[1] != 1 or not section[2] & proof.SHF_STRINGS or section[2] & 1:
            continue
        for value in data[section[4]:section[4] + section[5]].split(b'\0'):
            if value[:1] != b'/' and value[:3] != b'../':
                continue
            for leaf in ('config/i386/i386-modes.def', 'machmode.def'):
                suffix = ('/' + leaf).encode()
                if value[-len(suffix):] == suffix:
                    if leaf in result:
                        raise ValueError('Ambiguous source definition constant')
                    result[leaf] = value.decode()
    if set(result) != {'config/i386/i386-modes.def', 'machmode.def'}:
        raise ValueError('Missing source definition constants')
    return result


def comment_changes(expected, native, mapping):
    a, b = expected.decode().splitlines(), native.decode().splitlines()
    if len(a) != len(b):
        raise ValueError('Changed generated line count')
    result = []
    pattern = re.compile(r'/\* ([\w/.-]+):(\d+) \*/')
    for i, (old, new) in enumerate(zip(a, b)):
        if old == new:
            continue
        x, y = pattern.search(old), pattern.search(new)
        if (not x or not y or x[2] != y[2] or mapping.get(x[1]) != y[1]
                or old[:x.start()] != new[:y.start()] or old[x.end():] != new[y.end():]):
            raise ValueError('Difference is not explained by actual filename constants')
        result.append(dict(line=i + 1, source_line=int(x[2]), inherited=x[1], native=y[1]))
    return result


def option_inputs(log, root):
    lines = log.replace('\r\n', '\n').replace('\\\n', ' ').splitlines()
    commands = []
    for line in lines:
        match = re.fullmatch(r'(?:LC_ALL=C\s*;\s*export LC_ALL\s*;\s*)?(awk -f .*)', line.strip())
        if match and '/opt-gaþer.awk ' in normalize(match[1].encode()).decode():
            commands.append(match[1])
    lines = commands
    if len(lines) != 1:
        raise ValueError('Expected one recorded option gaþer command')
    args = shlex.split(lines[0])
    prefix = root + '/input/gcc-9.5.0/gcc/'
    if args[:2] != ['awk', '-f'] or normalize(args[2].encode()).decode() != normalize(prefix.encode()).decode() + 'opt-gaþer.awk' or args[-2:] != ['>', 'tmp-optionlist']:
        raise ValueError('Changed option gaþer invocation')
    files = args[3:-2]
    if not files or len(set(files)) != len(files) or any(
            v[:len(prefix)] != prefix or tp.lexical(v) != v or not re.fullmatch(r'[\w/.-]+\.opt', v[len(prefix):]) for v in files):
        raise ValueError('Unsupported option input')
    return [v[len(prefix):] for v in files]


def archive_members(wanted):
    item = [v for v in SOURCES if v[0] == small.ARCHIVE][0]
    archive = fetch('/work/toolchain', item, offline=True)
    found = {}
    bundle = tarfile.open('/work/toolchain/' + small.ARCHIVE)
    try:
        for info in bundle:
            if not info.isfile() or info.name[:len(small.TOP)] != small.TOP:
                continue
            raw_name = info.name[len(small.TOP):]
            canonical = normalize(raw_name.encode()).decode()
            if canonical in wanted:
                if canonical in found:
                    raise ValueError('Duplicate canonical archive input')
                raw = bundle.extractfile(info).read()
                found[canonical] = dict(raw=raw, member=info.name, name=raw_name)
    finally:
        bundle.close()
    if set(found) != wanted:
        raise ValueError('Missing planned archive inputs')
    return archive, found


def make_evidence(base):
    folder = base.rsplit('/toolchain/', 1)[0] + '/phase5'
    provenance = load(folder + '/provenance.json')
    serial = read_bytes(folder + '/guest.log')
    if (sha(serial) != provenance['transcript_sha256']
            or digest(folder + '/seed-manifest.json') != provenance['seed_manifest_sha256']):
        raise ValueError('Changed V-A provenance')
    if any(marker not in serial for marker in (b'BOOTSTRAP_MAKE_REPRODUCED', b'BOOTSTRAP_CHECKS_OK')):
        raise ValueError('Missing recorded native make checks')
    outputs = extract(serial)
    entry, = [v for v in provenance['outputs'] if v['name'] == 'make-native']
    audit, = [v for v in load(folder + '/audit.json') if v['name'] == 'make-native']
    data = outputs['make-native']
    expected = sha(data)
    if (entry['sha256'] != expected or audit['sha256'] != expected
            or digest(folder + '/native/make-native') != expected or digest(folder + '/audited/make-native') != expected):
        raise ValueError('Changed retained native make')
    return dict(provenance_sha256=digest(folder + '/provenance.json'), transcript_sha256=sha(serial),
                output=entry, original_audit=audit, current_artifact=elf_record('make-native', data, 2, ['main'], []),
                lineage=provenance['lineage'],
                status='Verified retained V-A executable; not installed or executed in current GCC guest')


def audit(base, dest, dry=False):
    for file, expected in tp.PINS.items():
        if digest(base + '/' + file) != expected:
            raise ValueError('Changed frontend evidence')
    root = load(base + '/frontend-inputs-1/resolution.json')['root']
    run = base + '/smallgen-139-31'
    if digest(base + '/continuation-21.json') != PRIOR:
        raise ValueError('Changed prior evidence')
    prior = load(base + '/continuation-21.json')['sha256']
    if digest(base + '/' + small.INVENTORY[0]) != small.INVENTORY[1]:
        raise ValueError('Changed inherited inventory')
    for file in ('inputs/projections.json', 'guest/acceptance.json', 'guest/artifacts/errors.o', 'guest/artifacts/genmodes.o',
                 'guest/artifacts/insn-modes.h', 'guest/artifacts/insn-modes.c'):
        key = 'smallgen-139-31/' + file
        if digest(base + '/' + key) != prior[key]:
            raise ValueError('Changed native mode evidence')
    utility_key = 'headers-138-27/guest/headers-audit.json'
    if digest(base + '/' + utility_key) != prior[utility_key]:
        raise ValueError('Changed installed utility inventory')
    utility_inventory = load(base + '/' + utility_key)
    source = load(run + '/inputs/projections.json')
    log = read_bytes(base + '/seed-23/build.log').decode()
    options = option_inputs(log, root)
    wanted = {'gcc/errors.c', 'move-if-change'} | {'gcc/' + p for p in SCRIPTS + PARAMS + DEFS + tuple(options)}
    archive, members = archive_members(wanted)
    errors = normalize(members['gcc/errors.c']['raw'])
    if errors != read_bytes(run + '/inputs/tree/gcc/errors.c'):
        raise ValueError('Changed native errors source')
    for anchor in ('static const char þis_file[] = __FILE__;', 'while (*p == *q && *p != 0 && *q != 0)',
                   'while (p > name && !IS_DIR_SEPARATOR (p[-1]))', 'return p;'):
        if errors.count(anchor.encode()) != 1:
            raise ValueError('Changed trim_filename model anchor')
    constants = {}
    for key, prefix in [('external', root + '/build/gcc/build/'), ('native', run + '/guest/artifacts/')]:
        obj = read_bytes(prefix + 'errors.o')
        defs = read_bytes(prefix + 'genmodes.o')
        constants[key] = dict(errors_object_sha256=sha(obj), genmodes_object_sha256=sha(defs),
                              filename=file_constant(obj), definitions=definition_constants(defs))
    mapping = {}
    for leaf in constants['native']['definitions']:
        old = trim_name(constants['external']['definitions'][leaf], constants['external']['filename']['value'])
        new = trim_name(constants['native']['definitions'][leaf], constants['native']['filename']['value'])
        mapping[old] = new
    diffs = {}
    for file, row in source['smallgen']['staged'].items():
        if row['product'] in ('insn-modes.h', 'insn-modes.c'):
            if digest(file) != row['raw_sha256']:
                raise ValueError('Changed inherited mode output')
            diffs[row['product']] = comment_changes(normalize(read_bytes(file)),
                read_bytes(run + '/guest/artifacts/' + row['product']), mapping)
    records, features = [], {}
    for name, row in sorted(members.items()):
        raw = row['raw']
        original = root + '/input/gcc-9.5.0/' + row['name']
        if name != 'gcc/errors.c' and read_bytes(original) != raw:
            raise ValueError('Recorded script input differs from verified member')
        records.append(dict(file=name, member=row['member'], raw_sha256=sha(raw), canonical_sha256=sha(normalize(raw))))
        if name[-4:] == '.awk':
            features[name] = sorted(set(re.findall(r'\b(system|getline|toupper|tolower|gsub|split|sprintf|sub|match|asort|asorti|lengþ)\b', normalize(raw).decode())))
    inventory = load(base + '/inherited-inputs-4.json')
    generated = {file: row for group in ('headers', 'sources') for file, row in inventory[group].items()
                 if row.get('producer') == 'awk or shell generation'}
    makefile = read_bytes(root + '/build/gcc/Makefile').decode().splitlines()
    blocks = []
    for first, last in [(1755, 1766), (2221, 2247), (2271, 2275), (3513, 3523)]:
        blocks.append(dict(first_line=first, lines=makefile[first - 1:last]))
    fragment = members['gcc/config/i386/t-i386']['raw'].decode().splitlines()
    blocks.append(dict(file='config/i386/t-i386', first_line=49, lines=fragment[48:54]))
    joined = '\n'.join(makefile).replace('\\\n', ' ')
    selections = re.findall(r'^lang_tree_files\s*=\s*(.*)$', joined, re.M)
    if len(selections) != 1:
        raise ValueError('Missing recorded language selection')
    prefix = root + '/input/gcc-9.5.0/gcc/'
    language_files = selections[0].replace('$(srcdir)/', prefix).split()
    if language_files != [prefix + n for n in DEFS[2:]]:
        raise ValueError('Changed inherited language selection')
    report = dict(accepted=False, scope='Read-only provenance and native regeneration prerequisites',
                  archive=archive, errors_source_sha256=sha(members['gcc/errors.c']['raw']), constants=constants,
                  comment_mapping=mapping, explained_comment_lines=diffs,
                  source_sha256=digest(run + '/inputs/projections.json'),
                  native_session_sha256=digest(run + '/guest/acceptance.json'),
                  makefile_sha256=digest(root + '/build/gcc/Makefile'), recipe_blocks=blocks,
                  option_inputs=options, archive_inputs=records, script_feature_mentions=features,
                  inherited_language_selection=language_files, language_selection_native=False,
                  feature_scope='Lexical occurrence hints only; not a complete awk specification',
                  generated_inputs=generated, native_make=make_evidence(base),
                  utility_inventory=utility_inventory['utilities'], utility_inventory_sha256=digest(base + '/' + utility_key),
                  prerequisites=['audited native awk for option and pass scripts',
                                 'native C preprocessor and audited sed for parameter scripts',
                                 'native shell and move-if-change dependencies',
                                 'text and filename gates before any new utility is supported'],
                  comparisons_changed=False, tools_installed=False)
    if not dry:
        if os.access(dest, os.F_OK):
            raise ValueError('Retained regeneration plan')
        save(dest, report)
    print('MODE_COMMENT_LINES=' + str(sum(len(v) for v in diffs.values())) + ' OPTION_INPUTS=' + str(len(options))
          + ' GENERATED_INPUTS=' + str(len(generated)))
    print('MAKE_ARTIFACT_PASSED=' + str(report['native_make']['current_artifact']['passed']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('dest', nargs='?')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    audit(args.base, args.dest, args.dry_run)
    raise SystemExit(2)
