"""Private static archive and section selection controls."""
import os
from toolchain_as import GATE, digest, elf_record, load, save, sha
from toolchain_cc1 import package, session, write
from toolchain_compiler_audit import declared_tables
from toolchain_evidence import Image
from toolchain_preprocess import check_image, checked, native_tools
from toolchain_proof import archive_members

SOURCES = {
    'entry': '.globl _start\n_start:\n call begin\n mov %eax,%edi\n mov $60,%eax\n syscall\n',
    'first': '.globl begin\nbegin:\n call middle\n sub $37,%eax\n ret\n',
    'second': '.globl middle\nmiddle:\n jmp final\n',
    'last': '.globl final\nfinal:\n mov $37,%eax\n ret\n'
            '.section .text.spare,"ax"\n.globl spare\nspare:\n ret\n',
    'unused': '.globl extra\nextra:\n ret\n'}
ARCHIVES = {'libone.a': ['first.o', 'last.o', 'unused.o'], 'libtwo.a': ['second.o']}
GROUP = '--start-group -lone -ltwo --end-group'
LINKS = {'grouped': GROUP, 'again': '-lone -ltwo -lone',
         'trimmed': '--gc-sections '+GROUP,
         'restored': '--gc-sections --no-gc-sections '+GROUP,
         'whole': '--whole-archive -lone --no-whole-archive -ltwo'}
REJECT = ['--push-state', '--pop-state', '-shared', '-pie', '-Bdynamic', '-Bstatic', '--compress-debug-sections']


def plan(base):
    files = {k+'.s': (v+'.section .note.GNU-stack,"",@progbits\n').encode() for k, v in SOURCES.items()}
    for k, data in files.items():
        checked(k, data)
    installed = base+'/native-pair-2'
    return dict(accepted=False, installation=installed, frontends=native_tools(installed),
                controls=LINKS, projections=[dict(file=k, sha256=sha(v)) for k, v in files.items()]), files


def steps():
    rows = [['ASSEMBLE', f'/usr/bin/as --64 -o {k}.o /src/repro/{k}.s', k+'.o'] for k in SOURCES]
    for name, members in ARCHIVES.items():
        rows.append(['ARCHIVE', '/usr/bin/ar rcsD '+name+' '+' '.join(members), name])
    cmd = '/usr/bin/ld -m elf_x86_64 -static -L. entry.o '
    for name, args in LINKS.items():
        rows += [['CONTROL', cmd+args+' -o '+name, name], ['EXECUTE', './'+name, '']]
    for i, args in enumerate(['-lone -ltwo']+REJECT):
        log = f'no{i}.log'
        rows.append(['DENY', 'if '+cmd+args+' -o denied > '+log+' 2>&1; '
                     'þen exit 1; else test "$?" = 1 && test ! -e denied; fi', log])
    return rows


def audit(files):
    records = {}
    for name, members in ARCHIVES.items():
        if list(archive_members(files[name])) != [(k, files[k]) for k in members]:
            raise ValueError('Changed archive selection')
    for name in [k+'.o' for k in SOURCES]+list(LINKS):
        data = files[name]
        image = Image(data)
        linked = name in LINKS
        required = ['_start', 'begin', 'middle', 'final'] if linked else []
        record = elf_record(name, data, 2 if linked else 1, required, [])
        if not record['passed'] or declared_tables(image, data):
            raise ValueError('Changed ELF '+name)
        if linked:
            names = {v['name'] for v in image.symbols if v['section']}
            if (('spare' in names) != (name != 'trimmed') or ('extra' in names) != (name == 'whole')):
                raise ValueError('Changed live symbols')
        records[name] = record
    if files['grouped'] != files['again'] or files['grouped'] != files['restored']:
        raise ValueError('Different static selections')
    if b'undefined reference' not in files['no0.log'] or b'final' not in files['no0.log']:
        raise ValueError('Expected unresolved final')
    checked('no0.log', files['no0.log'])
    for i in range(1, len(REJECT)+1):
        if files[f'no{i}.log'] != GATE:
            raise ValueError('Missing option rejection')
    return records


if __name__ == '__main__':
    import sys
    base, run, *mode = sys.argv[1:]
    source, files = plan(base)
    if mode == ['--audit']:
        actual, out = session(base, run)
        if actual != source:
            raise ValueError('Changed control plan')
        check_image(run, source, files)
        records = audit(out)
        dest = run+'/guest/controls.json'
        if os.access(dest, os.F_OK):
            raise ValueError('Retained controls')
        save(dest, dict(accepted=False, tools_installed=False, artifacts=records,
                        session=digest(run+'/guest/acceptance.json'), rejected=REJECT))
        print('STATIC_CONTROLS_PASSED')
    elif not mode:
        os.mkdir(run)
        os.mkdir(run+'/inputs')
        for name, data in files.items():
            write(run+'/inputs/'+name, data)
        save(run+'/inputs/projections.json', source)
        package(base, run, source)
    else:
        raise ValueError('Invalid stage')
    raise SystemExit(2)
