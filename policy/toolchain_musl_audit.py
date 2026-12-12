"""Audit þe exact outputs of þe isolated static musl build."""
import argparse
from collections import Counter
import os
import re
import struct
import subprocess
import tempfile

from bootstrap_evidence import extract_files
from elf import canonical_archive
from glyph import normalize
from toolchain_compiler_audit import musl_claims, verified_musl
from toolchain_evidence import Image, sha
from toolchain_guest import load
from toolchain_libc_audit import (audit_members, extract, literal_payload, numeric_claims,
                                  read_file, strip)
from toolchain_musl import (ARTIFACTS, HEADER_MARK, PROBE_MARKS, R24_MARK, STARTUP,
                            r24_inputs, save, stage_source)
from toolchain_proof import archive_members
from toolchain_seed_scan import inspect, proven_index
from toolchain_sources import digest
from toolchain_target import elf_programs


def member_inventory(members):
    return Counter(name.rsplit('.', 1)[0] for name, _ in members)


def reference_objects(source, scratch):
    tree = scratch + '/view'
    distribution = source.get('distribution')
    folder = distribution['cache'] if distribution else None
    if folder:
        observed = r24_inputs(folder)
        if any(observed[key] != distribution[key] for key in ('revision', 'recipe_sha256', 'patches')):
            raise ValueError('Alpine source manifest differs from pinned inputs')
    records = stage_source(source['pinned_source']['file'], tree, folder)
    if records != source['files']:
        raise ValueError('Packaged source manifest differs from pinned source')
    recipe = b"list-libc:\n\t@printf '%s\\n' $(AOBJS)\n"
    items = subprocess.check_output(
        ['make', '-rRs', '--no-print-directory', '-f', tree + '/Makefile', '-f', '-',
         'ARCH=x86_64', 'srcdir=' + tree, 'list-libc'], input=recipe, cwd=scratch).decode().splitlines()
    if not items or not all(v[:8] == 'obj/src/' and v[-2:] == '.o' for v in items):
        raise ValueError('Unexpected pinned static object list')
    return Counter(v.rsplit('/', 1)[-1][:-2] for v in items)


def defined_symbols(members):
    return {v['name'] for _, body in members for v in Image(body).symbols
            if v['section'] and v['info'] >> 4 in (1, 2)}


def nonexec_stack(data):
    start = struct.unpack_from('<Q', data, 32)[0]
    size, count = struct.unpack_from('<HH', data, 54)
    flags = [perm for i in range(count)
             for kind, perm in [struct.unpack_from('<II', data, start + i * size)]
             if kind == 0x6474E551]
    return len(flags) == 1 and not flags[0] & 1


def archive_proofs(data, source, scratch):
    info = verified_musl(source)
    root = extract(source, scratch)
    rules = {(name[:-3] + '.o', symbol): claim
             for (name, symbol), claim in numeric_claims(info, root, scratch).items()}
    iconv, _ = musl_claims(source, scratch)
    rules.update({('iconv.o', symbol): dict(claim, kind='member-table') for symbol, claim in iconv.items()})
    outputs = audit_members(data, rules)
    literal, _ = literal_payload(read_file(root + 'src/network/gai_strerror.c'), 'msgs', 'static const char', scratch)
    message = Image(next(body for name, body in archive_members(data) if name == 'gai_strerror.o'))
    text_proven = message.payload(message.symbol('msgs')) == normalize(literal)
    return dict(archive_sha256=sha(data), pinned_source_sha256=info['sha256'], canonical_msgs=text_proven,
                outputs=strip(outputs))


def audit(attempt, guest, seed):
    source_file = attempt + '/source.json'
    source = load(source_file)
    package_file = attempt + '/package/package.json'
    package = load(package_file)
    distribution = source.get('distribution')
    if package.get('distribution') != (distribution['revision'] if distribution else None):
        raise ValueError('Package and source distributions differ')
    apps = ('probe', 'probe-cxx') + (('compat',) if distribution else ())
    checked = ARTIFACTS + (('compat', 'compat.o') if distribution else ())
    markers = PROBE_MARKS + ((R24_MARK.encode() + b'\n',) if distribution else ())
    run = load(guest + '/build.json')
    serial = read_file(guest + '/serial.log')
    lines = serial.replace(b'\r', b'')
    transported = extract_files(serial, set(checked))
    complete_run = (run['build_status'] == 0 and HEADER_MARK.search(lines)
                    and b'\nMUSL_ARCHIVE_BUILT\n' in lines
                    and b'\nMUSL_BUILD_STATUS=0\n' in lines
                    and b'\nMUSL_TRANSPORT_STATUS=0\n' in lines
                    and b'reboot: Power down' in lines and all(v in lines for v in markers)
                    and b'warning:' not in lines and b'error:' not in lines)
    isolation = load(guest + '/isolation.json')[0]
    host = isolation['HostConfig']
    dest = guest + '/artifacts/'
    archive = read_file(dest + 'lib/libc.a')
    members = archive_members(archive)
    original = read_file(load(seed + '/audit/acceptance.json')['seed'] + '/usr/lib/libc.a')
    checks = dict(
        isolated_guest=(isolation['Image'] == run['runtime_image'] and host['NetworkMode'] == 'none'
                        and host['ReadonlyRootfs'] and not isolation['Mounts']
                        and 'MEMORY=1024M' in isolation['Config']['Env']
                        and isolation['Config']['Labels'].get('org.glyph.package-sha256') == digest(package_file)),
        native_build_and_transport=(bool(complete_run) and run['verified_transport'] and run['guest_exit'] == 0
                                    and run['package_sha256'] == digest(package_file)
                                    and package['source_manifest_sha256'] == digest(source_file)
                                    and run['transcript_sha256'] == sha(serial)
                                    and set(run['artifacts']) == set(checked)
                                    and all(sha(body) == digest(dest + name) == run['artifacts'][name]['sha256']
                                            for name, body in transported.items())),
        new_archive=(sha(archive) != sha(original)),
        archive_metadata=(canonical_archive(archive) == archive),
    )
    checks['generated_headers'] = all(
        source['reference_headers'][name] == digest(dest + 'obj/include/bits/' + name)
        for name in ('alltypes.h', 'syscall.h'))
    scratch = tempfile.TemporaryDirectory(prefix='native-libc-audit-')
    try:
        expected_members = reference_objects(source, scratch.name)
        proof = archive_proofs(archive, source['pinned_source']['file'], scratch.name)
    finally:
        scratch.cleanup()
    built_members = member_inventory(members)
    checks['complete_pinned_member_inventory'] = built_members == expected_members
    proof_file = guest + '/libc-proofs.json'
    save(proof_file, proof)
    proven = proven_index([proof_file])
    records = [inspect(name, body, proven) for name, body in members]
    records.extend(inspect(v, transported[v], {}) for v in STARTUP + apps + tuple(v + '.o' for v in apps))
    checks['artifact_audit'] = all(v['passed'] for v in records) and proof['canonical_msgs']
    for app in apps:
        data = read_file(dest + app)
        kind, segments = elf_programs(data)
        checks[app + '_static'] = kind == 2 and 2 not in segments and 3 not in segments and nonexec_stack(data)
    negative = transported['missing-libc.log']
    negative.decode('utf8')
    checks['no_seed_fallback'] = (b'undefined reference' in negative and normalize(negative) == negative)
    log = transported['build.log']
    log.decode('utf8')
    diagnostics = [v.decode('utf8') for v in log.splitlines() if re.search(rb'(^|: )(warning|error|fatal error):', v)]
    checks['build_diagnostics'] = not diagnostics and normalize(log) == log
    inherited_members = archive_members(original)
    inherited, rebuilt = defined_symbols(inherited_members), defined_symbols(members)
    if distribution:
        checks['inherited_abi'] = inherited <= rebuilt and (
            member_inventory(inherited_members) == built_members)
        symbols = {v['name'] for v in Image(transported['compat']).symbols if v['section']}
        checks['compatibility_probe_symbols'] = {'posix_getdents', 'pþread_mutexattr_setprioceiling'} <= symbols
    accepted = all(checks.values())
    report = dict(accepted=accepted, scope='x86-64 static musl', checks=checks, members=len(members),
                  distribution=distribution['revision'] if distribution else None,
                  archive_sha256=sha(archive), candidate_count=sum(v['candidates'] for v in records),
                  transcript_sha256=sha(serial), transported_files=len(transported),
                  missing_pinned_members=sorted((expected_members - built_members).elements()),
                  extra_pinned_members=sorted((built_members - expected_members).elements()),
                  inherited_only_members=sorted((member_inventory(inherited_members) - built_members).elements()),
                  inherited_only_definitions=sorted(inherited - rebuilt),
                  rebuilt_only_definitions=sorted(rebuilt - inherited),
                  failing=[v for v in records if not v['passed']], build_diagnostics=diagnostics,
                  artifacts=records)
    save(guest + '/audit.json', report)
    print('NATIVE_MUSL_ACCEPTED=' + str(accepted), json_result(checks), flush=True)
    return 0 if accepted else 2


def json_result(checks):
    return ', '.join(k + '=' + str(v) for k, v in checks.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempt')
    parser.add_argument('guest')
    parser.add_argument('seed')
    args = parser.parse_args()
    if not os.access(args.guest + '/artifacts/lib/libc.a', os.R_OK):
        print('NATIVE_MUSL_ACCEPTED=False: archive was not produced', flush=True)
        return 2
    try:
        return audit(args.attempt, args.guest, args.seed)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        save(args.guest + '/audit.json', dict(accepted=False, failure=str(error)))
        print('NATIVE_MUSL_ACCEPTED=False', str(error), flush=True)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
