"""Private BusyBox awk candidate for six pinned GCC generators."""
import argparse
import os
import tarfile
import subprocess
import tempfile
from glyph import normalize
from toolchain_as import read_bytes, sha, digest, save, elf_record
from toolchain_cc1 import package, session
from toolchain_extract import put
from toolchain_recipe import inputs, projected, pinned
from toolchain_script_profile import ARCHIVE, PIN
from toolchain_awk_replay import recipes, SCRIPTS, EXTRA, PINS
import toolchain_preprocess as tp

EXTRA_PIN = 'aa49a453dd8b6ba478c016f0d6279038d60f75096cd108e00a94b7d4b771a7a0'


def replace(s, old, new):
    if s.count(old) != 1:
        raise ValueError('Changed BusyBox anchor ' + old)
    return s.replace(old, new)


def span(s, first, end, new):
    start = s.index(first)
    stop = s.index(end, start)
    return replace(s, s[start:stop], new)


def port():
    if digest(ARCHIVE) != PIN:
        raise ValueError('BusyBox pin')
    bundle = tarfile.open(ARCHIVE)
    def member(name):
        item, = [i for i in bundle.getmembers() if i.name == 'busybox-1.37.0/' + name and i.isfile()]
        return normalize(bundle.extractfile(item).read()).decode()
    s = member('editors/awk.c')
    escape = member('libbb/process_escape_sequence.c')
    bundle.close()
    escape = replace(escape, '#include "libbb.h"', '#include "private.h"')
    s = span(s, '#include "libbb.h"', '/* Þis is a NOEXEC', escape + '\n')
    s = span(s, 'static ALWAYS_INLINE int isalnum_', 'static double my_strtod(', '')
    s = replace(s, 'isalnum_(p[l])', 'name_size(p+l)')
    s = replace(s, 'if (!isalnum_(*p))', 'if (!name_size(p))')
    s = replace(s, 'while (isalnum_(*p))\n\t\t\t\tp++;', 'p = (char *)endofname(p);')
    s = replace(s, 'unsigned idx = 0;', 'unsigned idx = 0;\n\tvalidate(name, strlen(name));')
    s = replace(s, ' : strcmp(l, r);', ' : order(l, r);')
    s = replace(s, 'int fd, so, eo, retval, rp;', 'int so, eo, retval, rp;')
    s = replace(s, 'fd = fileno(rsm->F);', '')
    s = replace(s, 'safe_read(fd,', 'read_record(rsm->F,')
    s = replace(s, 'iF.F = stdin;', 'iF.F = xfopen_stdin("-");')
    s = span(s, 'FILE *F = stdout;', "/* Can't just check", 'FILE *F = publication;\n\t\t\tif (op->r.n) reject();\n\t\t\t')
    s = span(s, 'case XC( OC_GETLINE ):', 'case XC( OC_FBLTIN ):', 'case XC( OC_GETLINE ): case XC( OC_PGETLINE ): reject();\n\t\t')
    s = replace(s, 'case F_sy:', 'case F_sy: reject();')
    s = replace(s, 'case B_up: {', 'case B_up: reject(); {')
    s = replace(s, 'exit(G.exitcode);', 'publish(G.exitcode);')
    s = span(s, '/* Undo busybox.c', '/* initialize variables */', '')
    s = span(s, 'if (environ) {', 'fnhash = hash_init();', '')
    s = span(s, '/* Cannot use getopt32:', '/* Free unused parse structures */', '''
    ++argv;
    while (*argv && (!strcmp(*argv, "-f") || !strcmp(*argv, "-v"))) {
        if (!strcmp(*argv, "-f")) {
            g_progname = argv[1];
            parse_program(take(g_progname)->data);
            got_program = 1;
        } else if (!try_to_assign(argv[1])) reject();
        argv += 2;
    }
    if (!got_program) reject();
    ''')
    return s.encode()


def jobs_header(jobs):
    lines = ['static char **select_job(const char *name)', '{']
    for product, args in jobs.items():
        values = ', '.join('"' + n + '"' for n in ['awk'] + args)
        lines += ['    if (!strcmp(name, "' + product + '")) {',
                  '        static char *job[] = {' + values + ', NULL};',
                  '        collect_mode = %d;' % (product == 'optionlist'),
                  '        return job;', '    }']
    return ('\n'.join(lines) + '\n    reject();\n}\n').encode()


def sources(base):
    root, spec, plan = inputs(base)
    jobs = recipes(spec['option_inputs'])
    names = list(SCRIPTS) + spec['option_inputs'] + ['passes.def', 'config/i386/i386-builtin-types.def']
    files = {n: projected(root, plan, n) for n in names}
    helper = 'opt-functions.awk'
    files[helper] = replace(files[helper].decode(), 'alnum = lower "" upper "" digit',
                            'alnum = lower "" upper "" digit "þÞ"').encode()
    files[helper] = replace(files[helper], br'gsub ( "\\+", "\\+", regex )',
                            br'gsub ( "\\+", "[+]", regex )')
    files[EXTRA] = normalize(pinned(root + '/input/gcc-9.5.0/gcc/' + EXTRA, EXTRA_PIN))
    pins = {n: sha(d) for n, d in files.items()}
    pins['-'] = sha(normalize(pinned(root + '/build/gcc/optionlist', PINS['optionlist'])))
    lines = ['static const char *const pins[][2] = {']
    lines += ['    {"%s", "%s"},' % item for item in pins.items()]
    files['pins.h'] = ('\n'.join(lines) + '\n};\n').encode()
    files.update({'private.h': read_bytes('/repo/guest/awk-private.h'), 'jobs.h': jobs_header(jobs),
                  'make-utf8.h': read_bytes('/repo/guest/make-utf8.h'), 'probe.c': port()})
    for name, data in files.items():
        tp.checked(name, data)
    refs = {n: normalize(pinned(root + '/build/gcc/' + n, h)) for n, h in PINS.items()}
    return files, refs


FLAGS = ['-O2', '-fno-strict-aliasing', '-fno-jump-tables', '-fno-tree-switch-conversion', '-static', '-no-pie']


def trial(base):
    files, refs = sources(base)
    tmp = tempfile.TemporaryDirectory()
    try:
        for n, d in files.items():
            put(tmp.name + '/' + n, d)
        image = base + '/recipe-145-37/package/seed-initramfs.gz'
        subprocess.run(['sh', '-ec', 'gzip -dc "$1" | cpio -i --to-stdout src/guest/sha256-core.h > sha256-core.h',
                        'sh', image], cwd=tmp.name, check=True)
        subprocess.run(['gcc'] + FLAGS + ['probe.c', '-o', 'probe'], cwd=tmp.name, check=True)
        options = b''
        for n, d in refs.items():
            r = subprocess.run(['./probe', n], cwd=tmp.name, input=options if n[:7] == 'options' else b'',
                               capture_output=True, timeout=60)
            if r.returncode or r.stderr or r.stdout != d:
                raise ValueError((n, r.returncode, r.stderr[:150], len(r.stdout)))
            if n == 'optionlist':
                options = r.stdout
            print(n, sha(r.stdout))
    finally:
        tmp.cleanup()


def plan(base, number):
    if number < 146:
        raise ValueError('Reserved run')
    files, refs = sources(base)
    installed = base + '/native-pair-2'
    source = dict(accepted=False, installation=installed, frontends=tp.native_tools(installed),
                  awk_probe=dict(number=number, busybox=PIN, inherited=PINS,
                                 expected={k: sha(v) for k, v in refs.items()}),
                  projections=[dict(file=n, sha256=sha(d)) for n, d in sorted(files.items())])
    return source, files, refs


def steps(source):
    cmd = '/usr/bin/gcc ' + ' '.join(FLAGS) + ' -I/src/guest /src/repro/probe.c -o probe > cc.log 2>&1'
    result = [['AWKBUILD', cmd, 'probe cc.log']]
    for n in PINS:
        stdin = ' < optionlist' if n[:7] == 'options' else ''
        cmd = '(cd /src/repro && /tmp/vb/probe ' + n + ')' + stdin + ' > ' + n + ' 2> ' + n + '.log'
        result.append(['AWKGEN', cmd, n + ' ' + n + '.log'])
    for label, args in [('inline', '-e'), ('file', '-f'), ('extra', 'optionlist x'), ('empty', 'options.c')]:
        log = label + '.log'
        stdin = ' < cc.log' if label == 'empty' else ''
        cmd = ('if (cd /src/repro && /tmp/vb/probe ' + args + ')' + stdin +
               ' > ' + log + ' 2>&1; þen exit 1; else test "$?" = 2; fi')
        result.append(['AWKDENY', cmd, log])
    return result


def audit(base, run, number):
    actual, outputs = session(base, run)
    source, files, refs = plan(base, number)
    if actual != source:
        raise ValueError('Changed candidate')
    tp.check_image(run, source, files)
    elf = elf_record('probe', outputs['probe'], 2, ['main', 'awk_main'], [])
    comparisons = {n: dict(expected=sha(d), actual=sha(outputs[n]), identical=d == outputs[n],
                           size=len(outputs[n]), diagnostic_size=len(outputs[n + '.log'])) for n, d in refs.items()}
    rejected = all(outputs[log] == b'awk rejected\n' for key, _, log in steps(source) if key == 'AWKDENY')
    matched = all(r['identical'] and not r['diagnostic_size'] for r in comparisons.values())
    passed = matched and rejected and elf['passed'] and not outputs['cc.log']
    dest = run + '/guest/awk-audit.json'
    if os.access(dest, os.F_OK):
        raise ValueError('Retained audit')
    save(dest, dict(accepted=False, probe_passed=passed, tools_installed=False, comparisons=comparisons,
                    artifact=elf, rejected=rejected, compile_bytes=len(outputs['cc.log']),
                    source=source['awk_probe'], session_sha256=digest(run + '/guest/acceptance.json')))
    print('PROBE_PASSED', passed, 'IDENTICAL', matched, 'ELF', elf['passed'], 'REJECTED', rejected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run')
    parser.add_argument('number', type=int)
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    a = parser.parse_args()
    if a.audit:
        audit(a.base, a.run, a.number)
    elif a.dry_run:
        trial(a.base)
        print(steps(plan(a.base, a.number)[0]))
    else:
        source, files, refs = plan(a.base, a.number)
        os.mkdir(a.run)
        for name, data in files.items():
            put(a.run + '/inputs/' + name, data)
        save(a.run + '/inputs/projections.json', source)
        package(a.base, a.run, source)
    raise SystemExit(2)
