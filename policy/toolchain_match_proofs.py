"""Reconstruct native pattern generator pointer and numeric candidates."""
import tempfile
from toolchain_as import elf_record, sha
from toolchain_audit import data_candidates
from toolchain_compiler_audit import musl_claims, strip_record
from toolchain_driver_proofs import iconv_input, placement
from toolchain_join_proofs import sources, pointer, TABLES
import toolchain_proof as proof

PIN = '05f2d1a636ea4fd8e496c8ff4b67f4fb050b5adcc2f4f2e6215c03eb8974b47c'
TOKEN = (PIN, '276bfe73c524f440edbe363fee493e29d0e8eb05d70bc1f3275004079ae08980',
         'libcpp.a(f666.o)', '_ZL15token_spellings', 'libcpp/lex.c',
         'static const struct token_spelling token_spellings[N_TTYPES] = { TTYPE_TABLE };',
         16, 84, ('name',), 84, 16, 8, '||')
OPERATOR = (PIN, *TABLES['genopinit'][1:10], 46, 8, '||')


def verified(base, data, cpp, liberty):
    if sha(data) != PIN:
        raise ValueError('Unknown pattern generator generation')
    files, archive = sources({'libcpp/lex.c', 'libcpp/include/cpplib.h',
                              'libiberty/cp-demangle.c', 'libiberty/cp-demangle.h'})
    if (b'const unsigned char *name;' not in files['libcpp/lex.c'] or
            b'#define OP(e, s) { SPELL_OPERATOR, UC s  },' not in files['libcpp/lex.c'] or
            b'OP(OR_OR, "||")' not in b' '.join(files['libcpp/include/cpplib.h'].split()) or
            b'const char *name;' not in files['libiberty/cp-demangle.h'] or
            b'{ "oo", NL ("||"),' not in files['libiberty/cp-demangle.c']):
        raise ValueError('Missing logical OR source')
    token, operator, *numeric = data_candidates(data)
    records = [pointer(TOKEN, data, proof.archive_member(cpp, 'f666.o'), files, archive,
                       token, 8, 'token_spellings'),
               pointer(OPERATOR, data, proof.archive_member(liberty, 'f680.o'), files, archive, operator)]
    source, libc, member = iconv_input(base)
    row, section = placement(data, member)
    scratch = tempfile.TemporaryDirectory()
    try:
        claims, _ = musl_claims(source, scratch.name)
    finally:
        scratch.cleanup()
    for candidate in numeric:
        owner, = candidate['objects']
        claim = dict(claims[owner], artifact_sha256=PIN,
                     input=dict(name=row['input'], data=member, sha256=sha(member)))
        record = proof.prove(data, candidate, claim, [row])
        record.update(archive_sha256=libc, input_section_sha256=section)
        records.append(strip_record(record))
    result = elf_record('genmatch', data, 2, ['main'], records)
    if len(records) != 18 or not result['passed']:
        raise ValueError('Unverified pattern generator ELF')
    return result
