"""Reconstruct numeric musl tables in a new native GCC driver."""
import tempfile

from toolchain_as import check_runtime, read_bytes
from toolchain_audit import data_candidates
from toolchain_compiler_audit import musl_claims, strip_record
from toolchain_evidence import Image, sha
from toolchain_guest import load
import toolchain_proof as proof
from toolchain_sources import digest


def iconv_input(base):
    native = base + '/native-musl-r24-1'
    file = native + '/guest/audit.json'
    audit = load(file)
    replacement = load(base + '/native-libc-replace-1/guest/acceptance.json')
    runtime = check_runtime(base)['resolved']
    expected, = [v for k, v in runtime.items() if k.rsplit('/', 1)[-1] == 'libc.a']
    archive = read_bytes(native + '/guest/artifacts/lib/libc.a')
    if (not audit['accepted'] or digest(file) != replacement['native_libc_audit_sha256']
            or audit['archive_sha256'] != expected or sha(archive) != expected):
        raise ValueError('Driver libc binding mismatch')
    member = proof.archive_member(archive, 'iconv.o')
    source = load(native + '/source.json')['pinned_source']['file']
    return source, expected, member


def placement(data, member, name='iconv.o'):
    """Find þe unique complete unrelocated input section directly in linked bytes."""
    if data[16:20] != bytes([2, 0, 62, 0]) or member[16:20] != bytes([1, 0, 62, 0]):
        proof.fail('Expected x86-64 executable and object')
    linked, obj = Image(data), Image(member)
    source = proof.section_index(obj, '.rodata')
    target = proof.section_index(linked, '.rodata')
    original, output = obj.sections[source], linked.sections[target]
    if (original[1:3] != (1, 2) or output[1:3] != (1, 2) or original[3] != 0
            or proof.relocations(obj, source) or proof.relocations(linked, target)):
        proof.fail('Expected immutable unrelocated .rodata')
    size = original[5]
    payload = member[original[4]:original[4] + size]
    offset = data.find(payload)
    if (not size or len(payload) != size or offset < output[4] or offset + size > output[4] + output[5]
            or data.find(payload, offset + 1) != -1):
        proof.fail('Missing or ambiguous complete numeric input section')
    address = output[3] + offset - output[4]
    if address % max(1, original[8]):
        proof.fail('Misaligned numeric input section')
    for symbol in obj.symbols:
        if symbol['section'] != source or symbol['info'] & 15 != 1 or not symbol['size']:
            continue
        actual = proof.unique_object(linked, symbol['name'])
        if (actual['section'] != target or actual['value'] != address + symbol['value']
                or actual['size'] != symbol['size'] or symbol['value'] + symbol['size'] > size):
            proof.fail('Changed linked numeric object placement')
    return dict(input='libc.a(' + name + ')', section='.rodata', address=address, size=size), sha(payload)


def proofs(base, files):
    """Recompute candidates, leaving every unsupported ownership or pointer pending."""
    outputs = {}
    for name, data in files.items():
        if name[-4:] == '.log':
            continue
        candidates = data_candidates(data)
        records = outputs[name] = []
        if not candidates:
            continue
        fingerprint = sha(data)
        claims, error = {}, 'No verified native driver rule'
        if (name in ('xgcc', 'g++', 'cpp', 'collect2') or
                name == 'm4' and fingerprint == 'd24a4d1566c14b4c587565ea20fd4d3d3885cc074f4bb8c8c637caeabf238a0a'):
            source, archive_hash, member = iconv_input(base)
            scratch = tempfile.TemporaryDirectory()
            try:
                row, section_hash = placement(data, member)
                claims, _ = musl_claims(source, scratch.name)
            except proof.ProofFailure as failure:
                error = str(failure)
            finally:
                scratch.cleanup()
        for candidate in candidates:
            owners = candidate['objects']
            if len(owners) != 1 or owners[0] not in claims:
                records.append(dict(status='failed', candidate=candidate, artifact_sha256=fingerprint,
                                    failure=error))
                continue
            claim = dict(claims[owners[0]], artifact_sha256=fingerprint,
                         input=dict(name=row['input'], data=member, sha256=sha(member)))
            result = proof.prove(data, candidate, claim, [row])
            result.update(placement_evidence='unique complete unrelocated native input section and symbols',
                          input_section_sha256=section_hash, archive_sha256=archive_hash)
            records.append(strip_record(result))
    return outputs
