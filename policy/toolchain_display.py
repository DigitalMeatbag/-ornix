"""External frontend variant for canonical preprocessor output."""
import argparse
import os
import re
import shlex
import subprocess

from toolchain_as import digest, load, read_bytes, save, sha, write
from toolchain_compiler_audit import audit, relink
from toolchain_driver import verify
from toolchain_generator import cpp_display
from toolchain_seed_scan import inspect


def build(base, inputs, out):
    os.mkdir(out)
    seed = base + '/seed-23'
    lex, = [v for v in verify(seed, inputs) if v['group'] == 'libcpp' and v['obj'] == 'lex.o']

    def prepare(root, record):
        src = root + '/input/gcc-9.5.0/libcpp/lex.c'
        edit, = [v for v in record['source_edits'] if v['name'] == 'libcpp/lex.c']
        if digest(src) != edit['sha256'] or digest(src) != lex['source_sha256']:
            raise ValueError('Changed lexer input')
        updated = cpp_display(read_bytes(src))
        recipe = read_bytes(inputs + '/' + lex['file'].split('.')[0] + '.log')
        args = shlex.split(recipe.decode().replace(record['attempt_directory'], root))
        if args[-1] != src or args[0] != 'pyþon3' or args[args.index('-o') + 1] != 'lex.o':
            raise ValueError('Unexpected external lexer command')
        work = root + '/build/libcpp'
        env = dict(os.environ, GLYPH_GCC_PROJECTION=root)
        # Compare to a fresh unedited control compile. Host projection
        # canonicalizes upstream comments recognized by GCC as annotations.
        def diagnostic(data):
            data = re.sub(rb'/tmp/[^: ]+\.cc(?=:)', b'unit.cc', data)
            data = re.sub(rb'unit\.cc:\d+:', b'unit.cc:', data)
            return re.sub(rb'^ *[0-9]+ \|', b' |', data, flags=re.M)

        baseline = subprocess.run(args, cwd=work, env=env, capture_output=True)
        write(out + '/baseline.log', baseline.stdout + baseline.stderr)
        if (baseline.returncode or baseline.stdout or baseline.stderr.count(b'warning:') != 3
                or baseline.stderr.count(b'[-Wimplicit-fall') != 3):
            raise ValueError('Unexpected baseline diagnostics')
        write(src, updated)
        for cmd in (args, ['ar', 'rcs', 'libcpp.a', 'lex.o']):
            result = subprocess.run(cmd, cwd=work, env=env, capture_output=True)
            write(out + '/' + cmd[0] + '.log', result.stdout + result.stderr)
            expected = baseline.stderr if cmd == args else b''
            if result.returncode or result.stdout or diagnostic(result.stderr) != diagnostic(expected):
                raise ValueError('Unexpected external lexer diagnostics')
        obj = read_bytes(work + '/lex.o')
        if subprocess.check_output(['ar', 'p', 'libcpp.a', 'lex.o'], cwd=work) != obj:
            raise ValueError('Lexer archive mismatch')
        write(out + '/lex.o', obj)
        return dict(command=args, original_sha256=edit['sha256'], source_sha256=digest(src),
                    object_sha256=sha(obj), archive_sha256=digest(work + '/libcpp.a'))

    maps = out + '/maps'
    record = relink(seed + '/attempt.json', maps, scratch_root='/tmp', prepare=prepare)
    outputs = {}
    for item in record['results']:
        name = item['tool']
        data = read_bytes(item['relinked'])
        if item['status'] or sha(data) != item['relinked_sha256']:
            raise ValueError('Bad external link ' + name)
        outputs[name] = data
        write(out + '/tools/' + name, data)
    musl = load(base + '/native-musl-r24-1/source.json')['pinned_source']['file']
    status = audit(outputs, maps, musl, out + '/audit')
    reports = load(out + '/audit/audit.json')['outputs']
    checks = []
    for v in reports:
        file = v['name']
        if file not in ('cc1', 'cc1plus'):
            continue
        covered = {p['candidate']['file_offset'] for p in v['candidates']
                   if p['status'] == 'proven' and p['artifact_sha256'] == sha(outputs[file])}
        checks.append(inspect(file, outputs[file], {sha(outputs[file]): covered}))
    test = 'int paþ = 42; int Þing;\n'.encode()
    run = subprocess.run([record['clone'] + '/cc1', '-quiet', '-E', '-P', '-'], input=test, capture_output=True)
    write(out + '/output.log', run.stdout)
    write(out + '/error.log', run.stderr)
    passed = (not status and len(checks) == 2 and all(v['passed'] for v in checks)
              and not run.returncode and not run.stderr and run.stdout == test)
    save(out + '/display.json', dict(accepted=False, display_passed=passed, checks=checks,
         audit_sha256=digest(out + '/audit/audit.json'), recipe_sha256=digest(__file__),
         input_sha256=sha(test), output_sha256=sha(run.stdout), status=run.returncode))
    print('EXTERNAL_DISPLAY_PASSED=' + str(passed))
    return 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'inputs', 'out'):
        parser.add_argument(key)
    args = parser.parse_args()
    raise SystemExit(build(args.base, args.inputs, args.out))
