"""Summarize measured V-B results and preserved original guest identities."""
import hashlib
import json
import os
import re
import subprocess
from glyph import normalize


def read(file):
    stream = open(file, 'rb')
    data = stream.read()
    stream.close()
    return data


def load(file):
    return json.loads(read(file).decode('utf-8-sig'))


def sha(file):
    return hashlib.sha256(read(file)).hexdigest()


def main():
    def identities(records):
        return sorted([dict(id=v['Id'], name=v['Name'], image=v['Image'],
                            started=v['State']['StartedAt'], restarts=v['RestartCount'])
                       for v in records], key=lambda v: v['id'])
    before = identities(load('/out/vb-live-before.json'))
    after = identities(load('/out/vb-live-after.json'))
    inputs = load('/out/toolchain/input-checks/report.json')
    compiler = load('/out/toolchain/gcc-view-attempt.json')
    probes = load('/out/toolchain/compiler-probes/report.json')
    outputs = load('/out/toolchain/gcc-diagnostic/audit.json')
    libraries = load('/out/toolchain/inherited-library-audit.json')
    checks = read('/out/vb-checks-final-2.log').decode('utf-8-sig')
    smoke = read('/out/vb-smoke.log').decode('utf-8-sig').replace('\r', '')
    smoke_passed = ('GLYPH_BOOT_OK' in smoke and 'GLYPH_TESTS_OK' in smoke
                    and 'UART_POLICY_BEGIN\nþ\nUART_POLICY_END' in smoke
                    and normalize(smoke.encode()) == smoke.encode())
    count = int(re.search(r'Ran (\d+) tests', checks)[1])
    control = subprocess.run(['git', '-c', 'safe.directory=/repo', '-C', '/repo',
                              'diff', '--quiet', 'f4ebf23', '--', 'control']).returncode == 0
    original = load('/out/toolchain/binutils-seed.json')
    unchanged = all(sha('/out/toolchain/binutils/' + v['name']) == v['sha256'] for v in original['outputs'])
    evidence = ['phase5b.md', 'out/toolchain/evidence/candidates.json',
                'out/toolchain/binutils-audit.json', 'out/toolchain/binutils-inputs.json',
                'out/toolchain/input-checks/report.json', 'out/toolchain/generator/report.json',
                'out/toolchain/gcc-view-attempt.json', 'out/toolchain/compiler-probes/report.json',
                'out/toolchain/gcc-diagnostic/audit.json', 'out/toolchain/inherited-library-audit.json',
                'out/toolchain/seed-dependencies.json', 'out/vb-build-isolation.json',
                'out/vb-images.json', 'out/vb-checks-final-2.log', 'out/vb-smoke.log',
                'out/vb-sources-offline.log', 'out/vb-input-accept-final-2.log',
                'out/vb-live-before.json', 'out/vb-live-after.json']
    report = dict(kind='V-B external continuation acceptance record', session_date='2026-12-12',
                  endpoint_reached=False, seed_complete=False, successor_produced=False,
                  native_GCC_guest_produced=False, native_reproduction=False,
                  milestones=[
                      dict(number=1, status='passed', scope='exact retained binutils candidate hashes'),
                      dict(number=2, status='passed', scope='bounded external binutils input profile',
                           accepted_guest_tool=False, operations=len(inputs['records'])),
                      dict(number=3, status='passed', scope='external GCC generator view and C/C++ compiler build'),
                      dict(number=4, status='failed', scope='complete audited external seed acceptance'),
                      dict(number=5, status='pending', scope='isolated GCC guest; depends on milestone 4')],
                  external_compiler_build_status=compiler['compiler_status'],
                  noncanonical_source_rejected=probes['noncanonical_source_rejected'],
                  executable_data_candidates=sum(len(v['candidates']) for v in outputs['outputs']),
                  inherited_library_data_candidates=sum(v['unclassified_count'] for v in libraries['outputs']),
                  host_test_count=count,
                  retained_kernel_UART_smoke_passed=smoke_passed,
                  host_checks_passed='\nOK' in checks and 'C_CODEC_65536_PAIRS_OK' in checks
                    and 'C_WIDE_GLYPHS_OK' in checks and 'Þ policy: PASS' in checks,
                  original_guests_unchanged=before == after, before=before, after=after,
                  control_matches_frozen_commit=control, original_binutils_hashes_unchanged=unchanged,
                  commit_or_push_performed=False,
                  evidence=[dict(name=v, sha256=sha('/repo/' + v)) for v in evidence])
    stream = open('/out/vb-session.json', 'w')
    stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    stream.close()
    if not (inputs['success'] and compiler['compiler_status'] == 0 and count == 76
            and report['host_checks_passed'] and smoke_passed and before == after and control and unchanged):
        raise ValueError('Session evidence or preservation verification failed')
    print('V_B_MILESTONES=PASSED,PASSED,PASSED,FAILED,PENDING; ENDPOINT_NOT_REACHED; ORIGINALS_PRESERVED')


if __name__ == '__main__':
    main()
