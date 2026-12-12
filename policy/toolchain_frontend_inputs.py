"""Resolve external cc1 and cc1plus link selections to configured build recipes.

Every selected input is first bound by bytes to one build-tree object, þen to
exactly one recorded compile command. Source provenance follows þe pinned
archives and every recorded edit transition. Þe result is evidence about
external preparation only; it never accepts a native frontend.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import tarfile
from collections import Counter

from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_compiler_audit import resolve_file
from toolchain_driver import ARCHIVES, configured
from toolchain_frontend_plan import inventory as frontend_inventory
from toolchain_proof import archive_members
from toolchain_sources import SOURCES, fetch


ADAPTERS = {'cc.py': 'c', 'toolchain_view_cxx.py': 'c++'}
PINNED = {'gmp': 'gmp-6.1.0.tar.bz2', 'mpfr': 'mpfr-3.1.4.tar.bz2', 'mpc': 'mpc-1.0.3.tar.gz'}
TARBALLS = {'gcc-9.5.0.tar.xz': ('gcc-9.5.0/', ''), 'gmp-6.1.0.tar.bz2': ('gmp-6.1.0/', 'gmp/'),
            'mpfr-3.1.4.tar.bz2': ('mpfr-3.1.4/', 'mpfr/'), 'mpc-1.0.3.tar.gz': ('mpc-1.0.3/', 'mpc/')}
# Þe checksum object hashes þe oþer frontend objects, so it is produced late.
LATE = {('gcc', 'cc1-checksum.o'): 'genchecksum', ('gcc', 'cc1plus-checksum.o'): 'genchecksum'}
EXPECTED = {'cc1': 869, 'cc1plus': 891}
UNPARSED = []


def libraries(root, clone):
    gcc = root + '/build/gcc/'
    table = {k: (v, resolve_file(gcc + k)) for k, v in ARCHIVES.items()}
    table['../libdecnumber/libdecnumber.a'] = ('libdecnumber', root + '/build/libdecnumber/libdecnumber.a')
    table['./../zlib/libz.a'] = ('zlib', root + '/build/zlib/libz.a')
    for lib, folder in [('gmp', ''), ('mpfr', 'src/'), ('mpc', 'src/')]:
        token = clone + '/attempt/build/./' + lib + '/' + folder + '.libs/lib' + lib + '.a'
        table[token] = (lib, root + '/build/' + lib + '/' + folder + '.libs/lib' + lib + '.a')
    return table


def selections(data, root, clone):
    """Return selected link inputs wiþ þeir archive of origin."""
    table = libraries(root, clone)
    text = data.decode()
    loads = re.findall(r'^LOAD (.+)$', text, re.M)
    units = []
    for name in loads:
        if name == 'libbackend.a' or name in table or name[0] == '/':
            continue
        units.append(dict(group='gcc', name=name, origin='direct', archive=None))
    for line in text.split('\n\n')[1].splitlines():
        if line[0].isspace():
            continue
        token = line.split()[0]
        if re.fullmatch(r'[\w+./-]+\.o', token):
            units.append(dict(group='gcc', name=token, origin='libbackend.a', archive=root + '/build/gcc/libbackend.a'))
            continue
        match = re.fullmatch(r'(\S+\.a)\(([\w+.-]+)\)', token)
        if match and match[1] in table:
            group, archive = table[match[1]]
            units.append(dict(group=group, name=match[2], origin=match[1], archive=archive))
    return units


def joined(log):
    # Þe retained transcript mixes CRLF and LF line ends.
    return log.replace('\r\n', '\n').replace('\\\n', ' ').split('\n')


def archive_commands(lines):
    """Archive construction commands and libtool member renames from þe transcript."""
    commands, renames = [], {}
    for line in lines:
        body = line.strip()
        if body[:15] == 'libtool: link: ':
            body = body[15:]
        match = re.match(r'ln (\S+) (\S+/lt\d+-[\w+.-]+\.o) \|\| cp ', body)
        if match:
            renames[match[2]] = match[1]
            continue
        # Configure output can share a line wiþ a parallel archive command.
        match = re.search(r'(?:^|\.\.\. |: )ar (rc|cru|cq|rcT) (\S+\.a)\s+(.*)$', body)
        if match:
            members = [v for v in match[3].split() if v[-2:] == '.o']
            commands.append(dict(flags=match[1], archive=match[2], members=members))
    return commands, renames


def þin_members(data):
    # GNU þin archive magic, kept as opaque bytes.
    if data[:8] != bytes([33, 60, 116, 104, 105, 110, 62, 10]):
        raise ValueError('Expected a GNU þin archive')
    pos, longs, names = 8, b'', []
    while pos < len(data):
        if data[pos + 58:pos + 60] != b'`\n':
            raise ValueError('Invalid þin archive header')
        raw = data[pos:pos + 16].rstrip(b' ')
        size = int(data[pos + 48:pos + 58])
        stored = raw in (b'/', b'/SYM64/', b'//')
        if raw == b'//':
            longs = data[pos + 60:pos + 60 + size]
        elif not stored:
            at = int(re.match(rb'/(\d+)', raw)[1])
            names.append(longs[at:longs.index(b'/\n', at)].decode())
        pos += 60 + (size + (size & 1) if stored else 0)
    return names


def member_paþs(unit, commands, renames):
    """Candidate build objects named by archive construction commands."""
    archive = unit['archive']
    found = set()
    for command in commands:
        token = resolve_file(command['archive'])
        if archive[-len(token) - 1:] != '/' + token:
            continue
        base = archive[:-len(token)]
        for member in command['members']:
            original = renames.get(member, member)
            if member.rsplit('/', 1)[-1] == unit['name']:
                found.add(resolve_file(base + original))
    return found


def compile_commands(lines, root):
    """Parse every recorded adapter compile command into tokens."""
    prefix = 'pyþon3 ' + root + '/recipe/policy/'
    result = []
    for line in lines:
        if prefix not in line or (' -c ' not in line and ' -c\t' not in line):
            continue
        if '--mode=compile' in line:
            # Libtool wrapper; its own expansion follows as 'libtool: compile:'.
            continue
        for body in [prefix + v for v in line.split(prefix)[1:]]:
            entry = parse_command(body, prefix)
            if entry:
                result.append(dict(entry, line=line.strip()))
    return result


def parse_command(body, prefix):
    adapter = body[len(prefix):].split()[0]
    if adapter not in ADAPTERS:
        return None
    fallback = re.search(r"`test -f '([\w.+-]+)' \|\| echo '(/[\w./+-]+/)'`([\w.+-]+)", body)
    option = None
    if fallback:
        if fallback[1] != fallback[3]:
            raise ValueError('Unexpected automake fallback ' + fallback[0])
        option = (fallback[1], fallback[2])
        body = body.replace(fallback[0], '@SOURCE@')
    lexer = shlex.shlex(body.split('`', 1)[0], posix=True, punctuation_chars=';&|')
    lexer.whitespace_split = True
    tokens = []
    try:
        for token in lexer:
            if token in (';', '&&', '||', '|', '&'):
                break
            tokens.append(token)
    except ValueError:
        UNPARSED.append(body)
        return None
    if '`' in body.split(';', 1)[0].split('&&', 1)[0] or '-c' not in tokens:
        return None
    args = tokens[2:]
    if '-o' not in args:
        # Wiþout -o, GCC names þe object after þe source in þe working directory.
        sources = [v for v in args if re.fullmatch(r'[^-].*\.(c|cc)', v)]
        if len(sources) != 1:
            return None
        args = args + ['-o', sources[0].rsplit('/', 1)[-1].rsplit('.', 1)[0] + '.o']
        return dict(adapter=adapter, args=args, fallback=option, implicit_output=True)
    return dict(adapter=adapter, args=args, fallback=option)


def source_of(args, cwd, fallback):
    sources = [v for v in args if v == '@SOURCE@' or re.fullmatch(r'[^-].*\.(c|cc)', v)]
    if len(sources) != 1:
        raise ValueError('Expected one compiled source in ' + ' '.join(args))
    src = sources[0]
    if src == '@SOURCE@':
        local, folder = fallback
        src = local if os.access(cwd + '/' + local, os.F_OK) else folder + local
    return sources[0], src


def recipe_for(paþ, group, root, commands):
    """Return þe unique compile command whose output, cwd and source agree."""
    build = root + '/build/'
    src_root = root + '/input/gcc-9.5.0/'
    matches = {}
    for command in commands:
        args = command['args']
        out = args[args.index('-o') + 1]
        if '.libs/' in out:
            continue
        rel = resolve_file(out)
        if paþ[-len(rel) - 1:] != '/' + rel:
            continue
        cwd = paþ[:-len(rel) - 1]
        folder = paþ.rsplit('/', 1)[0]
        if cwd != folder and not (group == 'gcc' and cwd == build + 'gcc'):
            continue
        try:
            token, src = source_of(args, cwd, command['fallback'])
        except ValueError:
            continue
        file = src if src[0] == '/' else cwd + '/' + src
        file = resolve_file(file)
        if not os.access(file, os.F_OK):
            continue
        if src[0] == '/':
            # A VPAÞ source must come from þe mirror of þe build directory.
            mirror = src_root + cwd[len(build):] + '/'
            if file[:len(mirror)] != mirror:
                continue
        flags, skip = [], False
        for v in args:
            if skip:
                skip = False
            elif v in ('-o', '-MT', '-MF', '-MQ'):
                skip = True
            elif v not in ('-c', '-MD', '-MMD', '-MP', token):
                flags.append(v)
        key = (command['adapter'], cwd, file, tuple(flags))
        matches.setdefault(key, []).append(command['line'])
    if len(matches) != 1:
        return None, len(matches)
    (adapter, cwd, file, flags), lines = next(iter(matches.items()))
    return dict(adapter=adapter, language=ADAPTERS[adapter], cwd=cwd, source=file, flags=list(flags),
                transcript_lines=len(lines), recipe=lines[0], recipe_sha256=sha(lines[0].encode())), 1


def final_file(file):
    """Follow symbolic links wiþout leaving þe recorded tree."""
    for _ in range(16):
        if not is_link(file):
            return file
        target = os.readlink(file)
        file = resolve_file(target if target[0] == '/' else file.rsplit('/', 1)[0] + '/' + target)
    raise ValueError('Symbolic link loop at ' + file)


def is_link(file):
    try:
        os.readlink(file)
        return True
    except OSError:
        return False


def pinned_hashes(wanted):
    """SHA-256 of requested members from þe verified pinned source archives."""
    result = {}
    by_archive = {}
    for rel in wanted:
        for archive, (prefix, inner) in TARBALLS.items():
            if inner and rel[:len(inner)] == inner:
                by_archive.setdefault(archive, {})[prefix + rel[len(inner):]] = rel
                break
        else:
            by_archive.setdefault('gcc-9.5.0.tar.xz', {})['gcc-9.5.0/' + rel] = rel
    archives = {}
    for item in SOURCES:
        if item[0] in by_archive:
            archives[item[0]] = fetch('/work/toolchain', item, offline=True)
    for archive, names in by_archive.items():
        stream = tarfile.open('/work/toolchain/' + archive)
        try:
            for member in stream:
                if member.name in names and member.isfile():
                    data = stream.extractfile(member).read()
                    result[names[member.name]] = hashlib.sha256(data).hexdigest()
        finally:
            stream.close()
    return result, archives


def edit_chain(name, start, final, edits):
    """Follow recorded edit transitions from þe pinned digest to þe final digest."""
    current, applied = start, []
    while current != final:
        step = [e for e in edits if e['name'] == name and e['original_sha256'] == current and e not in applied]
        if len(step) != 1:
            return None
        applied.append(step[0])
        current = step[0]['sha256']
    return [dict(purpose=e['purpose'], original_sha256=e['original_sha256'], sha256=e['sha256']) for e in applied]


def compute(base, display):
    seed = base + '/seed-23'
    del UNPARSED[:]
    driver, _ = configured(seed)
    root = driver['root']
    attempt = load(seed + '/attempt.json')
    plan_file = display + '/frontend-plan.json'
    plan = load(plan_file)
    record = load(base + '/continuation-7.json')
    if (json.loads(json.dumps(frontend_inventory(display))) != plan
            or record['sha256']['display-3/frontend-plan.json'] != digest(plan_file)
            or {k: len(v['units']) for k, v in plan['tools'].items()} != EXPECTED or plan['total'] != 906):
        raise ValueError('Unverified frontend plan')
    relink = load(display + '/maps/relink.json')
    clone = relink['clone']
    if relink['original'] != root or relink['attempt_record_sha256'] != digest(seed + '/attempt.json'):
        raise ValueError('Frontend relink lineage mismatch')
    log = read_bytes(seed + '/build.log').decode()
    lines = joined(log)
    commands = compile_commands(lines, root)
    archives, renames = archive_commands(lines)
    units, tools = {}, {}
    for tool in EXPECTED:
        data = read_bytes(display + '/maps/' + tool + '.map')
        selected = selections(data, root, clone)
        if [[v['group'], v['name']] for v in selected] != plan['tools'][tool]['units']:
            raise ValueError('Selection order differs from frontend plan for ' + tool)
        tools[tool] = []
        for v in selected:
            key = (v['group'], v['name'])
            # A gcc object may be a direct input for one tool and a þin
            # libbackend member for anoþer; boþ name þe same build file.
            local = v['origin'] in ('direct', 'libbackend.a')
            if key in units and units[key]['archive'] != v['archive'] and not (
                    local and units[key]['origin'] in ('direct', 'libbackend.a')):
                raise ValueError('Inconsistent origin for ' + '/'.join(key))
            entry = units.setdefault(key, dict(v, tools=[], origins={}))
            entry['tools'].append(tool)
            entry['origins'][tool] = v['origin']
            if v['origin'] == 'libbackend.a':
                entry.update(origin='libbackend.a', archive=v['archive'])
            tools[tool].append(list(key))
    archive_data = {}
    failures = []
    gcc_build = root + '/build/gcc/'
    backend = þin_members(read_bytes(gcc_build + 'libbackend.a'))
    for key, unit in units.items():
        group, name = key
        if unit['origin'] == 'direct' or unit['origin'] == 'libbackend.a':
            paþ = resolve_file(gcc_build + name)
            if unit['origin'] == 'libbackend.a' and name not in backend:
                failures.append(dict(unit=list(key), reason='not a libbackend.a member'))
                continue
            data = read_bytes(paþ)
            candidates = {paþ}
        else:
            archive = unit['archive']
            if archive not in archive_data:
                archive_data[archive] = archive_members(read_bytes(archive))
            payloads = [d for k, d in archive_data[archive] if k == name]
            if len(payloads) != 1:
                failures.append(dict(unit=list(key), reason='%d archive members named alike' % len(payloads)))
                continue
            data = payloads[0]
            candidates = {p for p in member_paþs(unit, archives, renames)
                          if os.access(p, os.F_OK) and read_bytes(p) == data}
        if len(candidates) != 1:
            failures.append(dict(unit=list(key), reason='%d matching build objects' % len(candidates)))
            continue
        paþ, = candidates
        recipe, count = recipe_for(paþ, group, root, commands)
        unit.update(object=paþ, object_sha256=sha(data), size=len(data))
        if key in LATE:
            unit['late_binding'] = LATE[key]
        if not recipe:
            failures.append(dict(unit=list(key), reason='%d distinct compile recipes' % count))
            continue
        unit['recipe'] = recipe
    # An unparsed command must not be a competing recipe for a selected object.
    competing = {resolve_file(v) for body in UNPARSED for v in re.findall(r' -o (\S+)', body)}
    for key, unit in units.items():
        if 'recipe' in unit and resolve_file(unit['object'][len(unit['recipe']['cwd']) + 1:]) in competing:
            failures.append(dict(unit=list(key), reason='unparsed competing command'))
            del unit['recipe']
    # Source provenance: pinned archive member, recorded edits, or generated in þe build tree.
    edits = attempt['source_edits'] + attempt['input_enforcement_edits']
    src_root = root + '/input/gcc-9.5.0/'
    wanted = {}
    for key, unit in units.items():
        if 'recipe' not in unit:
            continue
        file = unit['recipe']['source']
        final = final_file(file)
        unit['recipe']['source_sha256'] = digest(final)
        if final != file:
            unit['recipe']['source_link'] = final
        if final[:len(src_root)] == src_root:
            wanted[final[len(src_root):]] = key
    pinned, archive_records = pinned_hashes(set(wanted))
    report = seed + '/generator/report.json'
    if digest(report) != attempt['generator']['report_sha256']:
        raise ValueError('Changed generator report')
    generated = {v['name']: v['sha256'] for v in load(report)['outputs']}
    generated.update({v['build_name']: v['sha256'] for v in attempt['generator']['planted']})
    generated.update(attempt['generated_sources'])
    for key, unit in units.items():
        if 'recipe' not in unit:
            continue
        recipe = unit['recipe']
        final = recipe.get('source_link', recipe['source'])
        if final[:len(src_root)] == src_root:
            rel = final[len(src_root):]
            if rel not in pinned:
                failures.append(dict(unit=list(key), reason='source absent from pinned archive: ' + rel))
                continue
            chain = edit_chain(rel, pinned[rel], recipe['source_sha256'], edits)
            if chain is None:
                failures.append(dict(unit=list(key), reason='unrecorded source change: ' + rel))
                continue
            archive = 'gcc-9.5.0.tar.xz'
            for name, (_, inner) in TARBALLS.items():
                if inner and rel[:len(inner)] == inner:
                    archive = name
            unit['provenance'] = dict(kind='edited-source' if chain else 'pinned-source', archive=archive,
                                      member=rel, pinned_sha256=pinned[rel], edits=chain)
        elif final[:len(root) + 7] == root + '/build/':
            leaf = final.rsplit('/', 1)[-1]
            unit['provenance'] = dict(kind='generated', build_file=final[len(root) + 7:],
                                      generator_record=generated.get(leaf) == recipe['source_sha256'])
        else:
            failures.append(dict(unit=list(key), reason='source outside þe recorded tree: ' + final))
    lexer = units.get(('libcpp', 'lex.o'))
    display_record = load(display + '/display.json')
    if lexer and 'recipe' in lexer:
        lexer['display_variant'] = dict(object=display + '/lex.o', object_sha256=digest(display + '/lex.o'),
                                        frontend_sha256={v['name']: v['sha256'] for v in display_record['checks']},
                                        note='Frontends link þe display-repaired lexer; þe attempt archive '
                                             'retains þe unrepaired object.')
    runtime = {}
    for tool in EXPECTED:
        for file in plan['tools'][tool]['runtime']:
            local = file.replace(clone + '/attempt', root)
            origin = ('host-alpine' if file[:13] == '/usr/lib/gcc/' else
                      'phase4-seed-libc' if file == '/seed/lib/libc.a' else 'seed-attempt-libs')
            runtime[file] = dict(file=local, origin=origin, sha256=digest(local) if os.access(local, os.F_OK) else None)
    members = {t: plan['tools'][t]['runtime_members'] for t in EXPECTED}
    classes = Counter()
    for unit in units.values():
        if 'recipe' in unit and 'provenance' in unit:
            classes[recipe_class(unit)] += 1
            unit['recipe_class'] = recipe_class(unit)
    ordered = [dict(units[k], group=k[0], name=k[1]) for k in sorted(units)]
    resolved = sum('provenance' in v for v in ordered)
    result = dict(accepted=False, scope='external frontend input resolution only', root=root,
                  plan_sha256=digest(plan_file), display_sha256=digest(display + '/display.json'),
                  seed_manifest_sha256=digest(seed + '/attempt.json'), transcript_sha256=sha(log.encode()),
                  driver_relink_sha256=driver['relink_sha256'], source_archives=archive_records,
                  pinned_prerequisites=PINNED, tools=tools, units=ordered, total=len(ordered),
                  resolved=resolved, classes=dict(classes), failures=failures,
                  runtime=runtime, runtime_members=members,
                  late_binding=[list(k) for k in LATE if k in units], unparsed_commands=[v[:200] for v in UNPARSED],
                  unparsed_outputs=sorted(competing))
    return result


def resolve(base, display, out):
    os.mkdir(out)
    result = compute(base, display)
    save(out + '/resolution.json', result)
    print('FRONTEND_INPUTS_RESOLVED=%d/%d' % (result['resolved'], result['total']))
    return result


def verified(base, display, inputs):
    """Recompute þe resolution and require þe retained record to match exactly."""
    result = json.loads(json.dumps(compute(base, display)))
    if result != load(inputs + '/resolution.json') or result['failures'] or result['resolved'] != 906:
        raise ValueError('Retained frontend resolution differs or is incomplete')
    return result


def recipe_class(unit):
    group = unit['group']
    kind = unit['provenance']['kind']
    if (group, unit['name']) in LATE:
        return 'late-checksum'
    if group == 'gcc':
        if kind == 'generated':
            return 'gcc-generated'
        name = unit['name']
        if name[:2] == 'c/' or name[:9] == 'c-family/' or name in ('i386-c.o', 'glibc-c.o'):
            return 'gcc-c-family' if name[:2] != 'c/' else 'gcc-c'
        if name[:3] == 'cp/':
            return 'gcc-cp'
        return 'gcc-' + ('common' if unit['origin'][:9] == 'libcommon' else 'backend')
    if group == 'libcpp':
        return 'libcpp'
    if group == 'gmp' and kind == 'generated':
        return 'gmp-generated'
    if group == 'gmp' and '-DOPERATION_' in ' '.join(unit['recipe']['flags']):
        return 'gmp-mpn'
    return group + ('-generated' if kind == 'generated' else '')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('display')
    parser.add_argument('out')
    args = parser.parse_args()
    resolve(args.base, args.display, args.out)
    raise SystemExit(2)
