"""Exact compiler output audit; exit 0 only when every candidate is proven.

Candidates are recomputed from þe actual executables. Each one is bound to
þe defining input section in a byte-identical relink map, þen to a proof
rule whose evidence is rebuilt from verified pinned sources on every run.
No offset or hash is whitelisted; a fresh build gets fresh proofs or fails.
"""
import argparse
import json
import os
import re
import struct
import subprocess
import tarfile
import tempfile
from bootstrap_sources import SOURCES as SEED_SOURCES
from elf import canonical_elf
from glyph import normalize
from toolchain_audit import data_candidates
from toolchain_evidence import Image, sha
from toolchain_sources import SOURCES, digest, fetch
import toolchain_proof as proof

TOOLS = ['xgcc', 'cc1', 'cc1plus', 'collect2']
# Installed drivers (/usr/bin/cpp, /usr/bin/g++ from xg++), audited when built.
DRIVERS = ['cpp', 'xg++']
ADAPTER = 'pyþon3 /repo/policy/toolchain_view_cxx.py'
# Link lines are expanded from þe retained Makefile itself, never rewritten
# by hand. Þe C++ adapter execs /usr/bin/g++ for every non-compile step.
LINKS = {
    'xgcc': '$(LINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(GCC_OBJS) c/gccspec.o $(EXTRA_GCC_OBJS) libcommon-target.a $(EXTRA_GCC_LIBS) $(LIBS)',
    'cc1': '$(LLINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(C_OBJS) cc1-checksum.o $(BACKEND) $(LIBS) $(BACKENDLIBS)',
    'cc1plus': '$(LLINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(CXX_OBJS) cc1plus-checksum.o $(BACKEND) $(LIBS) $(BACKENDLIBS)',
    'collect2': '$(LINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(COLLECT2_OBJS) $(LIBS) $(COLLECT2_LIBS)',
    'cpp': '$(LINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(GCC_OBJS) c-family/cppspec.o $(EXTRA_GCC_OBJS) libcommon-target.a $(EXTRA_GCC_LIBS) $(LIBS)',
    'xg++': '$(LINKER) $(ALL_LINKERFLAGS) $(LDFLAGS) $(GXX_OBJS) $(EXTRA_GCC_OBJS) libcommon-target.a $(EXTRA_GCC_LIBS) $(LIBS)'}
MUSL = [v for v in SEED_SOURCES if v[0] == 'musl'][0]
MUSL_ARCHIVE = 'musl-' + MUSL[1] + '.tar.gz'
GCC_ROOT = 'gcc-9.5.0/'


def write_json(file, value):
    stream = open(file, 'w')
    stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    stream.close()


def make_print(build, expression, scratch):
    rule = scratch + '/print.mk'
    stream = open(rule, 'w')
    stream.write("glyph-print: ; @echo '" + expression + "'\n")
    stream.close()
    out = subprocess.check_output(['make', '-s', '-f', 'Makefile', '-f', rule, 'glyph-print',
                                   'MAKEINFO=true', 'CXX=' + ADAPTER], cwd=build).decode().split()
    if out[:2] != ADAPTER.split():
        raise ValueError('Unexpected compiler driver: ' + repr(out[:3]))
    return out[2:]


def typeinfo_library(clone, record):
    """Variant evidence: canonicalize proven typeinfo-name extents in libstdc++.a."""
    from elf import canonical_archive
    from toolchain_library_audit import typeinfo_tables
    origin = subprocess.check_output(['g++', '-print-file-name=libstdc++.a']).decode().strip()
    data = open(origin, 'rb').read()
    tables, unsupported = typeinfo_tables(data)
    dest = clone + '/attempt/libs/libstdc++.a'
    retained = open(dest, 'rb').read()
    stream = open(dest, 'wb')
    stream.write(canonical_archive(data, tables))
    stream.close()
    subprocess.run(['ranlib', dest], check=True)
    variant = open(dest, 'rb').read()
    changed = [i for i in range(min(len(variant), len(retained))) if variant[i] != retained[i]]
    return dict(origin=origin, origin_sha256=sha(data), retained_sha256=sha(retained),
                variant_sha256=sha(variant), same_size=len(variant) == len(retained),
                changed_bytes=len(changed), unsupported_long_member_names=unsupported,
                tables={k.decode(): {a.decode(): list(b) for a, b in v.items()} for k, v in tables.items()},
                recorded_original=[v for v in record.get('inherited_libraries', [])])


def recompile(clone, root, record, entry):
    """Variant evidence: rebuild named objects in þe clone wiþ explicit make assignments."""
    folder, remove, targets, assignments = entry
    build = clone + '/attempt/build/' + folder
    for name in remove.split(','):
        if os.access(build + '/' + name, os.F_OK):
            os.unlink(build + '/' + name)
    retained = [v.replace(root, clone + '/attempt') for v in record['compiler_command']
                if v.split('=', 1)[0] in ('CXX', 'CC', 'RUN_GEN', 'md_file')]
    command = (['make', 'MAKEINFO=true'] + retained + [v for v in assignments.split(';') if v]
               + targets.split(','))
    env = dict(os.environ, GLYPH_GCC_PROJECTION=clone + '/attempt')
    run = subprocess.run(command, cwd=build, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return dict(folder=folder, removed=remove.split(','), command=command, status=run.returncode,
                log_tail=run.stdout.decode('utf8', 'replace')[-4000:],
                outputs={v: digest(build + '/' + v) for v in targets.split(',')
                         if os.access(build + '/' + v, os.F_OK)})


def relink(record_file, dest, extra=(), recompiles=(), typeinfo=False, scratch_root='/work/toolchain', prepare=None):
    """Clone þe retained attempt and relink each executable wiþ -Map and --trace."""
    record = json.load(open(record_file))
    root = record['attempt_directory']
    clone = tempfile.mkdtemp(prefix='vb2-audits-relink-', dir=scratch_root)
    subprocess.run(['cp', '-a', root, clone + '/attempt'], check=True)
    build = clone + '/attempt/build/gcc'
    os.makedirs(dest, exist_ok=True)
    scratch = tempfile.mkdtemp(prefix='print-', dir=clone)
    variants = dict(typeinfo=typeinfo_library(clone, record) if typeinfo else None,
                    recompiled=[recompile(clone, root, record, v) for v in recompiles])
    if prepare:
        variants['frontend'] = prepare(clone + '/attempt', record)
    if any(v['status'] for v in variants['recompiled']):
        raise ValueError('Variant recompilation failed')
    results = []
    for tool in TOOLS + [v for v in DRIVERS if os.access(root + '/build/gcc/' + v, os.F_OK)]:
        args = [v.replace(root, clone + '/attempt') for v in make_print(build, LINKS[tool], scratch)]
        target = clone + '/' + tool
        command = (['/usr/bin/g++'] + args + list(extra) +
                   ['-o', target, '-Wl,-Map=' + dest + '/' + tool + '.map', '-Wl,--trace'])
        run = subprocess.run(command, cwd=build, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        stream = open(dest + '/' + tool + '.trace', 'wb')
        stream.write(run.stdout)
        stream.close()
        item = dict(tool=tool, command=command, status=run.returncode,
                    original_sha256=digest(root + '/build/gcc/' + tool),
                    trace_sha256=digest(dest + '/' + tool + '.trace'))
        if run.returncode == 0:
            item.update(relinked=target, relinked_sha256=digest(target),
                        map_sha256=digest(dest + '/' + tool + '.map'))
            item['byte_identical'] = item['relinked_sha256'] == item['original_sha256']
        results.append(item)
        print('RELINK', tool, run.returncode, item.get('byte_identical'), flush=True)
    manifest = dict(kind='compiler relink for link-map attribution', attempt_record=record_file,
                    attempt_record_sha256=digest(record_file), original=root, clone=clone,
                    build=build, extra=list(extra), variants=variants,
                    recipe_sha256=digest(__file__), results=results)
    write_json(dest + '/relink.json', manifest)
    return manifest


def load_maps(folder, artifacts):
    """Return {tool: rows} only for maps bound to þe exact audited artifact bytes."""
    manifest = json.load(open(folder + '/relink.json'))
    bound, notes = {}, {}
    for item in manifest['results']:
        tool = item['tool']
        if tool not in artifacts:
            continue
        if item.get('status') != 0 or item.get('relinked_sha256') != sha(artifacts[tool]):
            notes[tool] = 'Link map is not bound to þe audited artifact hash'
            continue
        text = open(folder + '/' + tool + '.map', 'rb').read()
        if sha(text) != item['map_sha256']:
            notes[tool] = 'Link map hash mismatch'
            continue
        bound[tool] = proof.parse_map(text.decode('utf8'))
    return manifest, bound, notes


def input_bytes(manifest, name):
    archive, member = proof.split_input(name)
    file = archive if archive[:1] == '/' else manifest['build'] + '/' + archive
    data = open(file, 'rb').read()
    return proof.archive_member(data, member) if member else data


def verified_gcc():
    item = [v for v in SOURCES if v[0] == 'gcc-9.5.0.tar.xz'][0]
    return fetch('/work/toolchain', item, offline=True)


def verified_gmp():
    item = [v for v in SOURCES if v[0] == 'gmp-6.1.0.tar.bz2'][0]
    return fetch('/work/toolchain', item, offline=True)


def verified_musl(file):
    if not file or not os.access(file, os.F_OK) or file.rsplit('/', 1)[-1] != MUSL_ARCHIVE:
        raise ValueError('Pinned musl source archive unavailable')
    if digest(file) != MUSL[3]:
        raise ValueError('musl source checksum mismatch')
    return dict(archive=MUSL_ARCHIVE, file=file, sha256=MUSL[3], url=MUSL[2] + MUSL_ARCHIVE,
                checksum_reference='policy/bootstrap_sources.py')


def members(archive, names):
    bundle = tarfile.open(archive)
    try:
        return {v: bundle.extractfile(v).read() for v in names}
    finally:
        bundle.close()


def declaration(info, member, source, text, declarator):
    return dict(archive=info['archive'], archive_sha256=info['sha256'], archive_verified=True,
                member=member, member_sha256=sha(source), source_bytes=source,
                text=text, declarator=declarator)


def compile_probe(folder, name, text, command):
    stream = open(folder + '/' + name, 'w')
    stream.write(text)
    stream.close()
    obj = folder + '/' + name + '.o'
    subprocess.run(command + ['-c', '-o', obj, folder + '/' + name], check=True)
    return open(obj, 'rb').read()


def musl_claims(file, scratch):
    """Reconstruct musl's iconv tables from þe verified pinned source."""
    info = verified_musl(file)
    base = 'musl-' + MUSL[1] + '/src/locale/'
    source = members(file, [base + 'iconv.c'])[base + 'iconv.c']
    pattern = re.compile(rb'static const unsigned short (\w+)((?:\[\d*\])+) = \{\n#include "(\w+\.h)"\n\};')
    found = list(pattern.finditer(source))
    headers = members(file, [base + v.group(3).decode() for v in found])
    folder = tempfile.mkdtemp(prefix='musl-', dir=scratch)
    for name, data in headers.items():
        stream = open(folder + '/' + name.rsplit('/', 1)[-1], 'wb')
        stream.write(data)
        stream.close()
    names = [v.group(1).decode() for v in found]
    text = ''.join(v.group().decode() + '\n' for v in found)
    text += 'const void *const glyph_refs[] = {' + ', '.join(names) + '};\n'
    text += 'const unsigned long glyph_unit[] = {sizeof (unsigned short)};\n'
    obj = compile_probe(folder, 'probe.c', text, ['gcc', '-O0', '-I' + folder])
    payloads = proof.object_payloads(obj, names + ['glyph_unit'])
    unit = proof.words(payloads['glyph_unit'])[0]
    claims = {}
    for match in found:
        name = match.group(1).decode()
        data = payloads[name]
        claims[name] = dict(kind='table', symbol=name, reconstruction=data,
                            reconstruction_sha256=sha(data),
                            layout=proof.scalar_layout(unit, len(data) // unit, 'unsigned short'),
                            declaration=declaration(info, base + 'iconv.c', source,
                                                    match.group().decode(), name),
                            recipe=dict(probe_sha256=sha(text.encode()), compiler='gcc -O0',
                                        include=match.group(3).decode(),
                                        include_sha256=sha(headers[base + match.group(3).decode()])))
    return claims, dict(source=dict((k, v) for k, v in info.items()), tables=names)


def decnumber_claims(attempt, scratch):
    """Reconstruct libdecnumber BID/DPD conversion tables from þe pinned GCC header."""
    info = verified_gcc()
    base = GCC_ROOT + 'libdecnumber/bid/'
    files = members('/work/toolchain/' + info['archive'], [base + 'bid-dpd.h', base + 'bid2dpd_dpd2bid.h'])
    for name, data in files.items():
        if open(attempt + '/input/' + name, 'rb').read() != data:
            raise ValueError('Build input differs from pinned archive: ' + name)
    folder = tempfile.mkdtemp(prefix='decnumber-', dir=scratch)
    for name, data in files.items():
        stream = open(folder + '/' + name.rsplit('/', 1)[-1], 'wb')
        stream.write(data)
        stream.close()
    source = files[base + 'bid2dpd_dpd2bid.h']
    found = list(re.finditer(rb'static const UINT64 (\w+)\[\] = \{', source))
    names = [v.group(1).decode() for v in found]
    text = '#include "bid-dpd.h"\n#include "bid2dpd_dpd2bid.h"\n'
    text += 'const void *const glyph_refs[] = {' + ', '.join(names) + '};\n'
    text += 'const unsigned long glyph_unit[] = {sizeof (UINT64)};\n'
    obj = compile_probe(folder, 'probe.c', text, ['gcc', '-O0', '-I' + folder])
    payloads = proof.object_payloads(obj, names + ['glyph_unit'])
    unit = proof.words(payloads['glyph_unit'])[0]
    claims = {}
    for match in found:
        name = match.group(1).decode()
        data = payloads[name]
        claims[name] = dict(kind='table', symbol=name, reconstruction=data,
                            reconstruction_sha256=sha(data),
                            layout=proof.scalar_layout(unit, len(data) // unit, 'UINT64'),
                            declaration=declaration(info, base + 'bid2dpd_dpd2bid.h', source,
                                                    match.group().decode(), name),
                            recipe=dict(probe_sha256=sha(text.encode()), compiler='gcc -O0',
                                        typedef_sha256=sha(files[base + 'bid-dpd.h'])))
    return claims, dict(source=info, tables=names)


def gmp_claims(attempt, scratch):
    """Regenerate mp_bases.c wiþ pinned gen-bases, þen reconstruct __gmpn_bases."""
    info = verified_gmp()
    folder = tempfile.mkdtemp(prefix='gmp-', dir=scratch)
    bundle = tarfile.open('/work/toolchain/' + info['archive'])
    try:
        bundle.extractall(folder, filter='data')
    finally:
        bundle.close()
    source = folder + '/gmp-6.1.0'
    build = attempt + '/build/gmp'
    header = open(build + '/gmp.h').read()
    bits = re.findall(r'^#define GMP_LIMB_BITS\s+(\d+)$', header, re.M)
    nails = re.findall(r'^#define GMP_NAIL_BITS\s+(\d+)$', header, re.M)
    if len(bits) != 1 or len(nails) != 1:
        raise ValueError('GMP limb configuration not unique')
    subprocess.run(['gcc', 'gen-bases.c', '-o', 'gen-bases', '-lm'], cwd=source, check=True)
    generated = subprocess.check_output(['./gen-bases', 'table', bits[0], nails[0]], cwd=source)
    retained = open(build + '/mpn/mp_bases.c', 'rb').read()
    if generated != retained:
        raise ValueError('Retained mp_bases.c differs from pinned generator output')
    stream = open(folder + '/mp_bases.c', 'wb')
    stream.write(generated)
    stream.close()
    fields = ['chars_per_limb', 'logb2', 'log2b', 'big_base', 'big_base_inverted']
    text = '#include "mp_bases.c"\n#include <stddef.h>\nconst unsigned long glyph_layout[] = {sizeof (struct bases), '
    text += ', '.join('offsetof (struct bases, ' + v + '), sizeof (((struct bases *) 0)->' + v + ')'
                      for v in fields) + '};\n'
    obj = compile_probe(folder, 'probe.c', text, ['gcc', '-O0', '-DHAVE_CONFIG_H', '-I' + folder,
                                                  '-I' + build, '-I' + source])
    payloads = proof.object_payloads(obj, ['__gmpn_bases', 'glyph_layout'])
    layout = proof.words(payloads['glyph_layout'])
    data = payloads['__gmpn_bases']
    gmp_impl = open(source + '/gmp-impl.h', 'rb').read()
    text_decl = '__GMP_DECLSPEC extern const struct bases mp_bases[257];'
    claim = dict(kind='table', symbol='__gmpn_bases', reconstruction=data,
                 reconstruction_sha256=sha(data),
                 layout=dict(element_size=layout[0], count=len(data) // layout[0],
                             fields=[dict(name=v, offset=layout[1 + 2 * i], size=layout[2 + 2 * i],
                                          kind='numeric') for i, v in enumerate(fields)]),
                 declaration=declaration(info, 'gmp-6.1.0/gmp-impl.h', gmp_impl, text_decl, 'mp_bases'),
                 recipe=dict(probe_sha256=sha(text.encode()), generated_mp_bases_sha256=sha(generated),
                             generator='gen-bases table ' + bits[0] + ' ' + nails[0],
                             configured_header_sha256=sha(header.encode())))
    return {'__gmpn_bases': claim}, dict(source=info, generated_mp_bases_sha256=sha(generated),
                                         retained_equal=True)


def clone_probe(manifest, name, includes, body):
    """Compile a layout probe in þe clone wiþ þe retained compile command and adapter."""
    build = manifest['build']
    scratch = tempfile.mkdtemp(prefix='probe-', dir=manifest['clone'])
    command = make_print(build, '$(COMPILER) $(ALL_COMPILERFLAGS) $(ALL_CPPFLAGS)', scratch)
    command = [v.replace(manifest['original'], manifest['clone'] + '/attempt') for v in command]
    text = ''.join('#include "' + v + '"\n' for v in includes) + body
    file = build + '/' + name
    stream = open(file, 'w')
    stream.write(text)
    stream.close()
    env = dict(os.environ, GLYPH_GCC_PROJECTION=manifest['clone'] + '/attempt')
    try:
        subprocess.run(['pyþon3', '/repo/policy/toolchain_view_cxx.py'] + [
            v for v in command if v != '-c'] + ['-c', '-o', file + '.o', file], cwd=build, env=env, check=True)
        return open(file + '.o', 'rb').read(), text
    finally:
        os.unlink(file)


def insn_claims(manifest, attempt):
    """Pointer proof rule for insn_data: pinned recog.h declaration and actual layout."""
    info = verified_gcc()
    name = GCC_ROOT + 'gcc/recog.h'
    source = members('/work/toolchain/' + info['archive'], [name])[name]
    if open(attempt + '/input/' + name, 'rb').read() != source:
        raise ValueError('Build input differs from pinned archive: ' + name)
    generated = open(manifest['build'] + '/insn-output.c', 'rb').read()
    recorded = generated_record(manifest, 'insn-output.c')
    if recorded is not None and recorded != sha(generated):
        raise ValueError('Generated insn-output.c differs from þe attempt record')
    includes = re.findall(r'^#include "([\w./-]+)"$', generated.decode('utf8'), re.M)
    includes = includes[:includes.index('recog.h') + 1]
    # Each struct: name, fields (kind per field), symbol, declaration in pinned
    # recog.h, and þe exact definition line þat must occur once in þe generated
    # source. Bitfields (insn_operand_data.mode) cannot be offsetof operands;
    # þey stay unlisted, so a candidate þere falls in "padding" and fails.
    structs = [
        ('insn_data_d', [('name', 'pointer'), ('output', 'pointer'), ('genfun', 'pointer'),
                         ('operand', 'pointer'), ('n_generator_args', 'numeric'), ('n_operands', 'numeric'),
                         ('n_dups', 'numeric'), ('n_alternatives', 'numeric'), ('output_format', 'numeric')],
         'insn_data', 'extern const struct insn_data_d insn_data[];', 'insn_data',
         'const struct insn_data_d insn_data[] = '),
        ('insn_operand_data', [('predicate', 'pointer'), ('constraint', 'pointer'), ('strict_low', 'numeric'),
                               ('is_operator', 'numeric'), ('eliminable', 'numeric'), ('allows_mem', 'numeric')],
         '_ZL12operand_data', 'struct insn_operand_data\n{\n  const insn_operand_predicate_fn predicate;',
         'insn_operand_data', 'static const struct insn_operand_data operand_data[] =')]
    claims, layouts = {}, {}
    for struct_name, fields, symbol, text_decl, declarator, definition in structs:
        if generated.count(definition.encode()) != 1:
            raise ValueError('Generated definition not unique: ' + definition)
        kind = 'struct ' + struct_name
        body = ('extern const unsigned long glyph_layout[];\nconst unsigned long glyph_layout[] = {sizeof (' + kind + '), '
                + ', '.join('offsetof (' + kind + ', ' + v + '), sizeof (((' + kind + ' *) 0)->' + v + ')'
                            for v, _ in fields) + '};\n')
        obj, text = clone_probe(manifest, 'glyph-' + struct_name + '-layout.cc', includes, body)
        layout = proof.words(proof.object_payloads(obj, ['glyph_layout'])['glyph_layout'])
        layouts[struct_name] = layout
        claims[symbol] = dict(
            kind='relocated', symbol=symbol,
            layout=dict(element_size=layout[0], count=0, fields=[
                dict(name=v, offset=layout[1 + 2 * i], size=layout[2 + 2 * i], kind=k)
                for i, (v, k) in enumerate(fields)]),
            declaration=declaration(info, name, source, text_decl, declarator),
            recipe=dict(probe_sha256=sha(text.encode()), probe_object_sha256=sha(obj),
                        generated_source='insn-output.c', generated_source_sha256=sha(generated),
                        generated_source_recorded_sha256=recorded, generated_definition=definition,
                        note='insn-output.c is generated from þe canonical machine-description view; '
                             'its provenance is bound by hash only'))
    return claims, dict(source=info, layouts=layouts, generated_sha256=sha(generated),
                        generated_recorded_sha256=recorded)


def generated_record(manifest, name):
    """Generated-source hash recorded by þe attempt, if þe attempt records one."""
    record = json.load(open(manifest['attempt_record']))
    return (record.get('generated_sources') or {}).get(name)


def pinned_input(attempt, name):
    """Pinned archive bytes of name, required to equal þe build input."""
    info = verified_gcc()
    source = members('/work/toolchain/' + info['archive'], [name])[name]
    if open(attempt + '/input/' + name, 'rb').read() != source:
        raise ValueError('Build input differs from pinned archive: ' + name)
    return info, source


def hints_claims(attempt, scratch):
    """Pointer proof rule for get_stdlib_header_for_name::hints from pinned text."""
    name = GCC_ROOT + 'gcc/c-family/known-headers.cc'
    info, source = pinned_input(attempt, name)
    text = source.decode('utf8')
    start, end = text.index('enum stdlib\n'), text.index('};\n', text.index('struct stdlib_hint')) + 3
    body = text[start:end] + '#include <stddef.h>\nextern const unsigned long glyph_layout[];\n'
    body += ('const unsigned long glyph_layout[] = {sizeof (stdlib_hint), offsetof (stdlib_hint, name), '
             'sizeof (((stdlib_hint *) 0)->name), offsetof (stdlib_hint, header), '
             'sizeof (((stdlib_hint *) 0)->header[0]), NUM_STDLIBS};\n')
    folder = tempfile.mkdtemp(prefix='hints-', dir=scratch)
    obj = compile_probe(folder, 'probe.cc', body, ['g++', '-O0'])
    layout = proof.words(proof.object_payloads(obj, ['glyph_layout'])['glyph_layout'])
    fields = [dict(name='name', offset=layout[1], size=layout[2], kind='pointer')]
    fields += [dict(name='header[' + str(i) + ']', offset=layout[3] + i * layout[4], size=layout[4],
                    kind='pointer') for i in range(layout[5])]
    symbol = '_ZZL26get_stdlib_header_for_namePKc6stdlibE5hints'
    claim = dict(kind='relocated', symbol=symbol,
                 layout=dict(element_size=layout[0], count=0, fields=fields),
                 declaration=declaration(info, name, source, 'static const stdlib_hint hints[] = {', 'hints'),
                 recipe=dict(probe_sha256=sha(body.encode()), probe_object_sha256=sha(obj)))
    return {symbol: claim}, dict(source=info, layout=layout)


def pointer_array_claims(attempt, scratch):
    """Header-defined string pointer arrays; any including object may define one."""
    name = GCC_ROOT + 'gcc/mem-stats-traits.h'
    info, source = pinned_input(attempt, name)
    text = 'static const char * mem_alloc_origin_names[] = {'
    folder = tempfile.mkdtemp(prefix='pointers-', dir=scratch)
    body = 'const unsigned long glyph_layout[] = {sizeof (const char *)};\n'
    obj = compile_probe(folder, 'probe.c', body, ['gcc', '-O0'])
    unit = proof.words(proof.object_payloads(obj, ['glyph_layout'])['glyph_layout'])[0]
    claim = dict(kind='relocated', symbol='_ZL22mem_alloc_origin_names',
                 layout=dict(element_size=unit, count=0,
                             fields=[dict(name='const char *', offset=0, size=unit, kind='pointer')]),
                 declaration=declaration(info, name, source, text, 'mem_alloc_origin_names'),
                 recipe=dict(probe_sha256=sha(body.encode())))
    return {'_ZL22mem_alloc_origin_names': claim}, dict(source=info, element_size=unit)


def options_claims(manifest, attempt):
    """Pointer fields of cl_options; numeric fields are deliberately not listed."""
    info = verified_gcc()
    name = GCC_ROOT + 'gcc/opts.h'
    source = members('/work/toolchain/' + info['archive'], [name])[name]
    if open(attempt + '/input/' + name, 'rb').read() != source:
        raise ValueError('Build input differs from pinned archive: ' + name)
    generated = open(manifest['build'] + '/options.c', 'rb').read()
    includes = re.findall(r'^#include "([\w./-]+)"$', generated.decode('utf8'), re.M)
    includes = includes[:includes.index('opts.h') + 1]
    fields = ['opt_text', 'help', 'missing_argument_error', 'warn_message', 'alias_arg', 'neg_alias_arg']
    body = 'extern const unsigned long glyph_layout[];\nconst unsigned long glyph_layout[] = {sizeof (struct cl_option), '
    body += ', '.join('offsetof (struct cl_option, ' + v + '), sizeof (((struct cl_option *) 0)->' + v + ')'
                      for v in fields) + '};\n'
    obj, text = clone_probe(manifest, 'glyph-options-layout.cc', includes, body)
    layout = proof.words(proof.object_payloads(obj, ['glyph_layout'])['glyph_layout'])
    claim = dict(kind='relocated', symbol='cl_options',
                 layout=dict(element_size=layout[0], count=0, fields=[
                     dict(name=v, offset=layout[1 + 2 * i], size=layout[2 + 2 * i], kind='pointer')
                     for i, v in enumerate(fields)]),
                 declaration=declaration(info, name, source, 'extern const struct cl_option cl_options[];',
                                         'cl_options'),
                 recipe=dict(probe_sha256=sha(text.encode()), probe_object_sha256=sha(obj),
                             generated_source='options.c', generated_source_sha256=sha(generated),
                             note='only pointer fields are listed; a candidate in any oþer field fails'))
    return {'cl_options': claim}, dict(source=info, layout=layout, generated_sha256=sha(generated))


# Build-tree directories whose objects compile pinned GCC 9.5.0 source files.
SOURCE_TREES = ('gcc', 'libiberty', 'libcpp', 'libdecnumber', 'libbacktrace', 'zlib')


def resolve_file(file):
    parts = []
    for part in file.split('/'):
        if part == '..':
            if not parts or parts[-1] == '':
                raise proof.ProofFailure('Input escapes þe root: ' + file)
            parts.pop()
        elif part != '.' and (part or not parts):
            parts.append(part)
    return '/'.join(parts)


def source_hint(manifest, input_name):
    """Candidate pinned source members for an input object; a search hint only.

    Inputs outside þe recorded attempt's build tree (host libstdc++/libgcc
    copies, libc, crt objects) or outside þe mapped GCC trees fail here.
    """
    archive, member = proof.split_input(input_name)
    file = resolve_file(archive if archive[:1] == '/' else manifest['build'] + '/' + archive)
    root = manifest['clone'] + '/attempt/build/'
    if file[:len(root)] != root:
        proof.fail('Input not built from pinned source in þis attempt: ' + input_name)
    parts = file[len(root):].split('/')
    if parts[0] not in SOURCE_TREES or len(parts) < 2:
        proof.fail('Input tree has no pinned GCC source mapping: ' + input_name)
    if member:
        folder, obj = '', member
    else:
        folder, obj = '/'.join(parts[1:-1]), parts[-1]
        folder = folder + '/' if folder else ''
    stem = obj.rsplit('.', 1)[0]
    return [GCC_ROOT + parts[0] + '/' + folder + stem + v for v in ('.c', '.cc')]


def general_claim(manifest, input_name, symbol, cache):
    """General exact rule for a named pointer object compiled from pinned source.

    Þe hint only selects where to look. Þe proof needs: exactly one hinted
    member in þe verified archive, þe build input byte-equal to it, a unique
    file-scope pointer declaration in it, and (in prove_relocated) R_X86_64_64
    slots covering þe candidate wiþ resolved, byte-checked targets.
    """
    name = proof.source_identifier(symbol)
    hints = source_hint(manifest, input_name)
    if 'archive' not in cache:
        cache['info'] = verified_gcc()
        cache['archive'] = tarfile.open('/work/toolchain/' + cache['info']['archive'])
        cache['names'] = set(cache['archive'].getnames())
    present = [v for v in hints if v in cache['names']]
    if len(present) != 1:
        proof.fail('No unique pinned source member for ' + input_name)
    source = cache['archive'].extractfile(present[0]).read()
    if open(manifest['clone'] + '/attempt/input/' + present[0], 'rb').read() != source:
        proof.fail('Build input differs from pinned archive: ' + present[0])
    found = proof.locate_pointer_declaration(source, name)
    claim = proof.pointer_object_claim(symbol, declaration(cache['info'], present[0], source, found['text'], name),
                                       sha(source), cache['info']['archive'])
    claim['recipe'].update(declaration_kind=found['kind'], line=found['line'], source_hint=hints)
    return claim


# Exact defining inputs, as þe retained link map names þem, and þeir rules.
# '*' marks header-defined objects þat any including input may define.
RULES = [
    ('/seed/lib/libc.a(iconv.lo)', 'musl'),
    ('../libdecnumber/libdecnumber.a(bid2dpd_dpd2bid.o)', 'decnumber'),
    ('{attempt}/build/./gmp/.libs/libgmp.a(mp_bases.o)', 'gmp'),
    ('insn-output.o', 'insn'),
    ('c-family/known-headers.o', 'hints'),
    ('libcommon-target.a(options.o)', 'options'),
    ('*', 'pointer-arrays')]
# Anonymous candidates in any input get relocation evidence recorded, but
# compiler-generated tables have no source declaration, so þey still fail.
ANONYMOUS = dict(kind='relocated', symbol=None)


def build_rules(manifest, musl, scratch):
    attempt = manifest['clone'] + '/attempt'
    builders = dict(musl=lambda: musl_claims(musl, scratch),
                    decnumber=lambda: decnumber_claims(attempt, scratch),
                    gmp=lambda: gmp_claims(attempt, scratch),
                    insn=lambda: insn_claims(manifest, attempt),
                    hints=lambda: hints_claims(attempt, scratch),
                    options=lambda: options_claims(manifest, attempt),
                    **{'pointer-arrays': lambda: pointer_array_claims(attempt, scratch)})
    rules, evidence = {}, {}
    for pattern, key in RULES:
        input_name = pattern.replace('{attempt}', attempt)
        try:
            claims, record = builders[key]()
            evidence[key] = record
        except (ValueError, OSError, KeyError, IndexError, subprocess.CalledProcessError,
                proof.ProofFailure, struct.error) as error:
            claims = {}
            evidence[key] = dict(failure=str(error))
        for symbol, claim in claims.items():
            rules[(input_name, symbol)] = claim
    return rules, evidence


def declared_tables(image, data):
    noncanonical = []
    for i, section in enumerate(image.sections):
        if section[1] != 3 and not (section[2] & 32 and section[9] == 1):
            continue
        offset, amount = section[4:6]
        cursor = offset
        for value in data[offset:offset + amount].split(b'\0'):
            if normalize(value) != value:
                noncanonical.append(dict(section=image.names[i], file_offset=cursor,
                                         payload_hex=value.hex()))
            cursor += len(value) + 1
    return noncanonical


def load_segments(data):
    count, = struct.unpack_from('<H', data, 56)
    table, = struct.unpack_from('<Q', data, 32)
    result = []
    for i in range(count):
        kind, flags, offset, address, _, size, memory, align = struct.unpack_from(
            '<IIQQQQQQ', data, table + i * 56)
        if kind == 1:
            result.append(dict(address=address, file_offset=offset, file_size=size,
                               sha256=sha(data[offset:offset + size])))
    return result


def alloc_sections(data):
    """Loaded section contents; þe ELF header's section-table fields are excluded."""
    image = Image(data)
    return [dict(name=image.names[i], address=v[3], size=v[5],
                 sha256=sha(data[v[4]:v[4] + v[5]]) if v[1] != 8 else None)
            for i, v in enumerate(image.sections) if v[2] & 2]


def strip_record(record):
    """Drop raw bytes from claim evidence before serialization."""
    if isinstance(record, dict):
        return {k: strip_record(v) for k, v in record.items()
                if k not in ('source_bytes', 'data', 'reconstruction')}
    if isinstance(record, list):
        return [strip_record(v) for v in record]
    return record


def audit(artifacts, maps, musl, dest, extra_notes=None):
    manifest, bound, notes = load_maps(maps, artifacts) if maps else (None, {}, {})
    scratch = tempfile.mkdtemp(prefix='glyph-audit-')
    rules, evidence = build_rules(manifest, musl, scratch) if manifest else ({}, {})
    records, members, sources = [], {}, {}
    for name in TOOLS + [v for v in DRIVERS if v in artifacts]:
        if name not in artifacts:
            records.append(dict(name=name, present=False))
            continue
        data = artifacts[name]
        image = Image(data)
        rows = bound.get(name)
        results = []
        for candidate in data_candidates(data):
            claim = None
            failure = notes.get(name, 'No bound link map for þis executable') if rows is None else None
            if rows is not None:
                try:
                    row = proof.owner_row(rows, candidate['virtual_address'], 2)
                    holders = proof.containing_objects(image, candidate['virtual_address'], 2)
                    symbol = holders[0]['name'] if len(holders) == 1 else None
                    if len(holders) > 1:
                        raise proof.ProofFailure('Ambiguous owning symbols')
                    candidate = dict(candidate, defining_input=row)
                    claim = rules.get((row['input'], symbol)) or rules.get(('*', symbol))
                    if claim is None and symbol is None:
                        claim = ANONYMOUS
                    elif claim is None and symbol[:4] != '_ZTS':
                        claim = general_claim(manifest, row['input'], symbol, sources)
                    if claim is not None:
                        key = row['input']
                        if key not in members:
                            members[key] = input_bytes(manifest, key)
                        claim = dict(claim, artifact_sha256=sha(data),
                                     input=dict(name=key, data=members[key], sha256=sha(members[key])))
                    candidate = dict(candidate, defining_input=row)
                except (proof.ProofFailure, ValueError, OSError) as error:
                    failure = str(error)
            result = proof.prove(data, candidate, claim, rows or [])
            if failure and result['status'] != 'failed':
                result = dict(status='failed', failure=failure, candidate=candidate)
            elif failure:
                result['failure'] = failure
            results.append(strip_record(result))
        tables = declared_tables(image, data)
        proven = sum(v['status'] == 'proven' for v in results)
        records.append(dict(name=name, present=True, sha256=sha(data),
                            canonical_metadata=canonical_elf(data) == data,
                            noncanonical_declared_tables=tables, load_segments=load_segments(data),
                            candidates=results, candidate_count=len(results), proven_count=proven,
                            failed_count=len(results) - proven, accepted_guest_tool=False))
        print(name, 'CANDIDATES', len(results), 'PROVEN', proven, 'DECLARED_NONCANONICAL', len(tables), flush=True)
    complete = all(v.get('present') and not v['failed_count'] and not v['noncanonical_declared_tables']
                   for v in records)
    report = dict(kind='exact compiler output audit', complete=complete, seed_complete=False,
                  accepted_guest_tool=False, maps=maps, map_notes=notes,
                  relink=strip_record(manifest) if manifest else None,
                  rule_evidence=strip_record(evidence), outputs=records,
                  recipe_sha256=digest(__file__), engine_sha256=digest(proof.__file__))
    if extra_notes:
        report['notes'] = extra_notes
    os.makedirs(dest, exist_ok=True)
    write_json(dest + '/audit.json' if not dest[-5:] == '.json' else dest, report)
    return 0 if complete else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempt-record', default='/out/toolchain/gcc-view-attempt.json')
    parser.add_argument('--output', default='/out/toolchain/gcc-diagnostic')
    parser.add_argument('--artifacts', help='folder holding xgcc cc1 cc1plus collect2 to audit')
    parser.add_argument('--maps', help='relink folder wiþ relink.json and maps')
    parser.add_argument('--relink', help='create a fresh clone relink and maps in þis folder')
    parser.add_argument('--relink-flag', action='append', default=[])
    parser.add_argument('--recompile', nargs=4, action='append', default=[],
                        metavar=('FOLDER', 'REMOVE', 'TARGETS', 'ASSIGNMENTS'),
                        help='variant evidence: remove and rebuild objects in þe clone')
    parser.add_argument('--typeinfo-text', action='store_true',
                        help='variant evidence: canonical typeinfo-name extents in libstdc++.a')
    parser.add_argument('--musl', help='verified pinned ' + MUSL_ARCHIVE)
    args = parser.parse_args()
    maps = args.maps
    variant = bool(args.relink_flag or args.recompile or args.typeinfo_text)
    if args.relink:
        relink(args.attempt_record, args.relink, args.relink_flag, args.recompile, args.typeinfo_text)
        maps = args.relink
    if args.artifacts:
        folder = args.artifacts
    elif maps and variant:
        folder = json.load(open(maps + '/relink.json'))['clone']
    else:
        folder = json.load(open(args.attempt_record))['attempt_directory'] + '/build/gcc'
    artifacts = {}
    for name in TOOLS + DRIVERS:
        if os.access(folder + '/' + name, os.F_OK):
            artifacts[name] = open(folder + '/' + name, 'rb').read()
    dest = args.output
    os.makedirs(dest, exist_ok=True)
    if dest == '/out/toolchain/gcc-diagnostic':
        # Retain þe historical diagnostic copies and inspection dumps.
        for name, data in artifacts.items():
            stream = open(dest + '/' + name, 'wb')
            stream.write(data)
            stream.close()
            for suffix, command in [('symbols', ['nm']), ('program', ['readelf', '-l']),
                                    ('dynamic', ['readelf', '-d'])]:
                stream = open(dest + '/' + name + '.' + suffix, 'wb')
                stream.write(subprocess.check_output(command + [dest + '/' + name]))
                stream.close()
    notes = None
    if variant:
        # Compare þe variant wiþ þe retained executables: loaded bytes and hashes.
        retained = json.load(open(args.attempt_record))['attempt_directory'] + '/build/gcc/'
        notes = dict(variant_of=retained, comparison={})
        for name, data in artifacts.items():
            original = open(retained + name, 'rb').read()
            before, after = alloc_sections(original), alloc_sections(data)
            notes['comparison'][name] = dict(
                retained_sha256=sha(original), variant_sha256=sha(data),
                load_segments_equal=load_segments(original) == load_segments(data),
                alloc_sections_equal=before == after,
                changed_alloc_sections=[v['name'] for v in after if v not in before])
    status = audit(artifacts, maps, args.musl, dest, notes)
    print('COMPILER_AUDIT_STATUS=' + str(status), flush=True)
    return status


if __name__ == '__main__':
    raise SystemExit(main())
