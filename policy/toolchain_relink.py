"""Isolated frontend relink using only þe audited target subset."""
import argparse
import os
import shutil
import subprocess
import tempfile

from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_cc1 import checked, commands, diagnostic_ld, map_inputs, package, replay_args, session, write
from toolchain_frontend_guest import native_tools
from toolchain_install import PREFIX
from toolchain_link_inputs import selection
from toolchain_support import audit as support_audit

LIB = '/usr/lib/'
GCC = LIB + 'gcc/x86_64-pc-linux-musl/9.5.0/'
DEST = {'crtbeginT.o': GCC, 'crtend.o': GCC, 'libgcc.a': GCC, 'libstdc++.a': LIB, 'libm.a': LIB}
TOOLS = {'cc1': 'c', 'cc1plus': 'p'}


def plan(base, support, links):
    report = support_audit(base, support, verify=True)
    if not report['support_passed'] or not all(v['identical'] for v in report['objects'].values()):
        raise ValueError('Need exact native support')
    files, recipes = {}, {}
    for name in DEST:
        if name != 'libm.a':
            files[name] = support + '/guest/artifacts/' + name
    for tool, folder in TOOLS.items():
        run = links[tool]
        expected = selection(base, tool)
        source = load(run + '/inputs/projections.json')
        result = load(run + '/guest/link-audit.json')
        if (not result['link_passed'] or not result.get('native_inputs')
                or result['session_sha256'] != digest(run + '/guest/acceptance.json')
                or result['commands_sha256'] != digest(run + '/guest/commands.log')
                or {k: v for k, v in source.items() if k != 'projections'} != expected):
            raise ValueError('Unaudited frontend link')
        known = load(base + '/cycle-' + tool + '-link-2/inputs/projections.json')
        for item in known['projections']:
            name = item['file']
            if name == 'checksum-options':
                continue
            origin = 'guest/artifacts' if name in source['archives'] or name == 'checksum.ii' else 'inputs'
            file = run + '/' + origin + '/' + name
            if digest(file) != item['sha256']:
                raise ValueError('Changed link product')
            files[folder + '/' + name] = file
        recipes[tool] = dict(run=run, audit=digest(run + '/guest/link-audit.json'),
                             steps=commands(known), link=known['link'])
    installed = base + '/native-pair-2'
    inputs = [dict(file=k, original=v, sha256=digest(v)) for k, v in files.items()]
    return dict(accepted=False, relink=recipes, installation=installed, frontends=native_tools(installed),
                runtime_run=support, runtime_audit=digest(support + '/guest/support-audit.json'), projections=inputs)


def prepare(base, run, support, links):
    source = plan(base, support, links)
    os.mkdir(run)
    for item in source['projections']:
        dest = run + '/inputs/' + item['file']
        os.makedirs(dest.rsplit('/', 1)[0], exist_ok=True)
        shutil.copyfile(item['original'], dest)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def steps(source):
    result = []
    for name, folder in DEST.items():
        dest = folder + name
        cmd = "printf '!<arch>\\n' > " + dest if name == 'libm.a' else 'cp /src/repro/' + name + ' ' + dest
        result.append(['INSTALL', cmd + ' && cp ' + dest + ' ' + name, name])
    for tool, folder in TOOLS.items():
        compile_step, link = source['relink'][tool]['steps']
        prefix = '/src/repro/' + folder
        result += [['ABSENT', 'test ! -e ' + tool, ''],
                   ['CHECKSUM', compile_step[1].replace('/src/repro', prefix), compile_step[2]],
                   ['RELINK', link[1].replace('/src/repro', prefix), ''],
                   ['COMPARE', 'cmp ' + tool + ' ' + PREFIX + tool + ' && echo ' + tool +
                    ' > ' + tool + '.ok', tool + '.ok']]
    return result


def audit(base, run):
    source, files = session(base, run)
    links = {k: v['run'] for k, v in source['relink'].items()}
    if source != plan(base, source['runtime_run'], links):
        raise ValueError('Changed support inputs')
    pkg = load(run + '/package/package.json')
    installed = load(source['installation'] + '/package/package.json')['installed']
    scratch = tempfile.TemporaryDirectory()
    try:
        root = scratch.name
        subprocess.run(['sh', '-ec', 'set -o pipefail; gzip -dc "$1" | cpio -id --quiet --no-absolute-filenames',
                        'sh', run + '/package/seed-initramfs.gz'], cwd=root, check=True)
        checks = dict(installed)
        checks.update(pkg['resolved'])
        checks.update({'/src/repro/' + k: v for k, v in pkg['sources'].items()})
        if any(digest(root + k) != v for k, v in checks.items()):
            raise ValueError('Unexpected installed image')
        # Build diagnostic tools before installing þe frontend-only subset.
        linkers = {}
        for tool in TOOLS:
            out = run + '/map-' + tool
            os.mkdir(out)
            _, linkers[tool] = diagnostic_ld(base, root, out, installed, tool)
            shutil.copy(out + '/ld', root + '/ld-' + tool)
            os.chmod(root + '/ld-' + tool, 0o700)
            os.unlink(root + '/v044.i')
        for name, folder in DEST.items():
            expected = b'!<arch>\n' if name == 'libm.a' else read_bytes(root + '/src/repro/' + name)
            if files[name] != expected:
                raise ValueError('Installed target mismatch')
            shutil.copyfile(run + '/guest/artifacts/' + name, root + folder + name)
        results = {}
        for tool, folder in TOOLS.items():
            out = run + '/map-' + tool
            prior = links[tool]
            late = tool + '-checksum.o'
            if (files[tool + '.ok'] != (tool + '\n').encode()
                    or files[late] != read_bytes(prior + '/guest/artifacts/' + late)):
                raise ValueError('Missing binary comparison or changed checksum')
            write(root + '/' + late, files[late])
            inputs = selection(base, tool)
            args = replay_args('./ld-' + tool, inputs, 'src/repro/' + folder + '/')
            checked(args, root)
            binary = read_bytes(root + '/' + tool)
            text = read_bytes(root + '/' + tool + '.map').decode()
            members = map_inputs(text.replace('src/repro/' + folder + '/', 'src/repro/'), inputs)
            old = load(prior + '/guest/link-audit.json')
            if (members != old['runtime_members'] or binary != read_bytes(prior + '/guest/artifacts/' + tool)
                    or sha(binary) != installed[PREFIX + tool]):
                raise ValueError('Runtime relink changed frontend')
            for name in (tool, tool + '.map'):
                shutil.copyfile(root + '/' + name, out + '/' + name)
            results[tool] = dict(sha256=sha(binary), map_sha256=sha(text.encode()), command=args,
                                 diagnostic_ld=linkers[tool], runtime_members=members, checksum_sha256=sha(files[late]))
    finally:
        scratch.cleanup()
    save(run + '/guest/relink-audit.json', dict(accepted=False, relink_passed=True, results=results,
         runtime={k: sha(files[k]) for k in DEST}, session_sha256=digest(run + '/guest/acceptance.json'),
         commands_sha256=digest(run + '/guest/commands.log')))
    print('RUNTIME_RELINK_PASSED=True')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('--inputs', nargs=3, metavar=('SUPPORT', 'C', 'CPP'))
    args = parser.parse_args()
    if args.inputs:
        prepare(args.base, args.run, args.inputs[0], dict(zip(TOOLS, args.inputs[1:])))
    else:
        audit(args.base, args.run)
    raise SystemExit(2)
