"""Reproduce auto-host.h using external probe answers in a private guest."""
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

LOG = 'fd58b62f221c6f1b8ea4eb631959ff3d27196e642208d588a57935be4b5ce5d5'
CONFIGURE = 'c3b3cd0ed310cbf00486cb86339012e61bb98d7cb93b8e21eeafc3b2ec06e2cd'
NAME = 'auto-host.h'


def project(template, status, log):
    answers = []
    definitions = {}
    names = {}
    for line in status.splitlines():
        if line[:3] != b'D["':
            continue
        match = re.fullmatch(rb'D\["([A-Za-z_]\w*)"\]=(".*")', line)
        if not match:
            raise ValueError('Unexpected configuration assignment')
        key, quoted = match.groups()
        value = json.loads(quoted).encode()
        if (value[:1] != b' ' or value.splitlines() != [value] or
                definitions.setdefault(key, value) != value):
            raise ValueError('Conflicting or malformed answer')
        answers.append(key + value)
    logged = [v[8:] for v in log.splitlines() if v[:8] == b'#define ']
    if not answers or answers != logged:
        raise ValueError('Different probe answers')
    result = [b'/* auto-host.h.  Generated from config.in by configure.  */']
    used = set()
    missing = 0
    for key in definitions:
        names[normalize(key)] = key
    if len(names) != len(definitions):
        raise ValueError('Projected definition collision')
    for line in template.splitlines():
        match = re.fullmatch(rb'(# *)undef ([A-Za-z_]\w*)', line)
        if match:
            prefix, key = match.groups()
            if names.setdefault(normalize(key), key) != key:
                raise ValueError('Projected template collision')
            if key in definitions:
                line = prefix + b'define ' + key + definitions[key]
                used.add(key)
            else:
                line = b'/* ' + line + b' */'
                missing += 1
        elif re.match(rb'# *undef\b', line):
            raise ValueError('Unsupported directive')
        result.append(line)
    data = normalize(b'\n'.join(answers) + b'\n\n' + template)
    if any(len(row) > 254 for row in data.splitlines()) or len(answers) > 256:
        raise ValueError('Oversized configuration')
    return data, b'\n'.join(result) + b'\n', dict(records=len(answers), distinct=len(definitions),
                                                 used=len(used), missing=missing)


def plan(base, number):
    if number not in (164, 251, 252, 253, 254, 255, 256, 260, 261, 262, 263, 264, 268, 285):
        raise ValueError('Reserved selector')
    config = lineage(base)
    key = 'frontend-sources-2/projections.json'
    root = manifest(base, key, tp.PINS[key])['root']
    src = root + '/input/gcc-9.5.0/gcc/'
    build = root + '/build/gcc/'
    configure = pinned(src + 'configure', CONFIGURE)
    template = pinned(src + 'config.in', config['files']['gcc/config.in'])
    status = pinned(build + 'config.status', config['files']['gcc/config.status'])
    data, expected, counts = project(template, status, pinned(build + 'config.log', LOG))
    item = config['headers'][NAME]
    if (item['origin'] != build + NAME or item['view'] != root + '/host/' + NAME or
            expected != pinned(item['origin'], item['sha256']) or
            expected != pinned(item['view'], item['sha256'])):
        raise ValueError('Different raw header')
    key = 'external-inputs-1.json'
    units = manifest(base, key, tp.PINS[key])['units']
    covered = manifest(base, 'preprocess-compare-6.json', COMPARE)['products']
    users = sorted(u['file'] for u in units if u['file'] in covered and item['view'] in u['dependencies'])
    if len(users) != 448 or not set(item['users']) <= set(users):
        raise ValueError('Changed configuration consumers')
    files = {'answers.in': data, 'autohost.c': read_bytes('/repo/guest/autohost.c'),
             'invalid': b'A 1\nA 2\n\n#undef A\n'}
    extra = {}
    if number in (251, 252, 253, 254, 255, 256, 260, 261, 262, 263, 264, 268, 285):
        import toolchain_host_probe as probe
        extra['probe'] = probe.prepare(files, number >= 252, number >= 253)
    if number >= 255:
        import toolchain_host_runtime as runtime
        runtime.prepare(base, files, extra['probe'])
    if number >= 256:
        import toolchain_host_asm as asm
        asm.prepare(base, root, files, extra['probe'], configure, pinned(build + 'config.log', LOG))
    if number >= 260:
        import toolchain_host_maps as maps
        maps.prepare(base, root, files, extra['probe'], configure, pinned(build + 'config.log', LOG))
    if number >= 261:
        import toolchain_host_gas as gas
        gas.prepare(base, root, files, extra['probe'], configure, pinned(build + 'config.log', LOG), min(number, 262))
    if number >= 263:
        import toolchain_host_batch as batch
        batch.prepare(base, root, files, extra['probe'], configure, pinned(build + 'config.log', LOG))
    if number in (264, 268, 285):
        import toolchain_host_finish as finish
        finish.prepare(base, root, files, extra['probe'], configure, pinned(build + 'config.log', LOG))
        if number == 285:
            finish.ordered_inputs(files, extra['probe'])
        if number == 268:
            finish.derive_programs(base, files, extra['probe'])
    for name, raw in files.items():
        tp.checked(name, raw)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  autohost=dict(index=INDEX, number=number, inherited=True, log=LOG, configure=CONFIGURE,
                                status=sha(status), template=sha(template), counts=counts, users=users, **extra),
                  projections=[dict(file=k, sha256=sha(v)) for k, v in sorted(files.items())])
    return source, files, expected


def steps(number=164):
    rows = [['DRIVER', '/usr/bin/gcc -O2 -static -no-pie /src/repro/autohost.c -o autohost 2> cc.log',
             'autohost cc.log'],
            ['REJECT', 'if ./autohost < /src/repro/invalid > reject.log 2>&1; þen exit 1; else test "$?" = 2; fi',
             'reject.log'],
            ['GENERATE', './autohost < /src/repro/answers.in > auto-host.h 2> generate.log', 'auto-host.h generate.log']]
    if number in (251, 252, 253, 254, 255, 256, 260, 261, 262, 263, 264, 268, 285):
        import toolchain_host_probe as probe
        rows[-1][1] = rows[-1][1].replace('/src/repro/answers.in', 'answers.in')
        links = probe.links.steps() if number >= 253 else []
        checks = probe.steps(number >= 252)
        if number >= 254:
            checks[:1] = probe.links.retain_object()
        if number >= 255:
            import toolchain_host_runtime as runtime
            checks[-1][1] = checks[-1][1].replace('/src/repro/partial.in', 'partial.in')
            checks = runtime.steps() + checks
        if number >= 256:
            import toolchain_host_asm as asm
            checks[1][1] = checks[1][1].replace('/src/repro/runtime.in', 'runtime.in')
            if number >= 260:
                import toolchain_host_maps as maps
                offset = len(maps.TESTS)
                units = []
                if number >= 261:
                    import toolchain_host_gas as gas
                    units = gas.steps(offset, min(number, 262))
                    if number >= 263:
                        import toolchain_host_batch as batch
                        units += batch.steps()
                    if number in (264, 268, 285):
                        import toolchain_host_finish as finish
                        units += finish.steps()
                    offset += gas.count(min(number, 262))
                assembly = asm.steps(offset)
                if number in (264, 268, 285):
                    assembly[-1][1] = assembly[-1][1].replace('/src/repro/asm.in', 'decided.in')
                checks = maps.steps() + assembly[:1] + units + assembly[1:] + checks
            else:
                checks = asm.steps() + checks
        if number == 285:
            checks = finish.ordered_steps(checks)
        return links + checks + rows
    return rows


def verify(base, run, number):
    actual, outputs = session(base, run)
    source, files, expected = plan(base, number)
    if actual != source:
        raise ValueError('Changed autohost recipe')
    if number >= 260:
        import toolchain_host_maps as maps
        tp.check_image(run, source, files, maps.HEADERS)
    else:
        tp.check_image(run, source, files)
    elf = elf_record('autohost', outputs['autohost'], 2, ['main'], [])
    checks = {NAME: compare(NAME, outputs[NAME], expected)}
    logs = {n: len(outputs[n]) for n in ('cc.log', 'reject.log', 'generate.log')}
    passed = elf['passed'] and not any(logs.values()) and all(r['canonical_equal'] for r in checks.values())
    extra = {}
    if number in (251, 252, 253, 254, 255, 256, 260, 261, 262, 263, 264, 268, 285):
        import toolchain_host_probe as probe
        from toolchain_autohost_inputs import add_autohost
        native = {}
        add_autohost(base, native)
        if outputs[NAME] != native['host/' + NAME]['data']:
            raise ValueError('Different native configuration')
        evidence = {}
        if number >= 254:
            evidence = probe.links.pointer_proof(outputs, files['probes.h'], digest(run + '/package/seed-initramfs.gz'))
        extra['probe'] = probe.audit(source['autohost']['probe'], outputs, evidence)
    if number >= 255:
        import toolchain_host_runtime as runtime
        extra['runtime'] = runtime.audit(source['autohost']['probe'], outputs)
    if number >= 256:
        import toolchain_host_asm as asm
        info = source['autohost']['probe']
        offset = 0
        if number >= 260:
            if number in (264, 268, 285):
                import toolchain_host_finish as finish
                extra['finish'] = finish.audit(base, info, files, outputs)
                info = dict(info, inherited_records=info['inherited_records'] + len(finish.ROWS))
            if number >= 263:
                import toolchain_host_batch as batch
                extra['batch'] = batch.audit(info, files, outputs)
                info = dict(info, inherited_records=info['inherited_records'] + len(batch.ROWS))
            extra['maps'] = maps.audit(info, outputs)
            offset = len(maps.TESTS)
        if number >= 261:
            import toolchain_host_gas as gas
            extra['gas'] = gas.audit(info, outputs, offset, min(number, 262))
            offset += gas.count(min(number, 262))
        extra['assembler'] = asm.audit(info, outputs, offset)
    return dict(**extra, accepted=False, tools_installed=False, autohost_passed=passed, artifact=elf,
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
        dest = a.run + '/guest/autohost-audit.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained autohost audit')
        save(dest, report)
        print('AUTOHOST_PASSED', report['autohost_passed'], report['comparisons'])
    else:
        source, files, expected = plan(a.base, a.number)
        if a.dry_run:
            print(source['autohost']['counts'], sorted(files), steps(a.number))
        else:
            os.mkdir(a.run)
            for name, data in files.items():
                put(a.run + '/inputs/' + name, data)
            save(a.run + '/inputs/projections.json', source)
            package(a.base, a.run, source)
    raise SystemExit(2)
