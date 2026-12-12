"""Target-library adapter: þe new GCC reads only a canonical source view.

Configure, make and libtool are host programs; þey keep original filenames
and run against þe original build tree. Every compiler invocation is
projected here before it reaches þe new compiler: source and header
directories are mirrored into a canonical view (filenames and contents),
remaining options are canonicalized, outputs are written to canonical
temporary names and þen moved to þe names make expects. Preprocessed output
consumed by host scripts is projected back into þe recorded host vocabulary.
"""
import hashlib
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from glyph import normalize
from names import unique_names

PAIR = bytes([116, 104])
TEXT = {'h', 'hpp', 'hh', 'hxx', 'tcc', 'def', 'inc', 'c', 'cc', 'cpp', 'cxx', 'C', 'S', 's'}
SKIP = {'testsuite', '.deps', '.libs', 'doc', 'po', 'autom4te.cache'}
STATIC = ['gcc', 'include', 'libgcc', 'libstdc++-v3', 'libiberty', 'config']
VALUE = {'-o', '-I', '-isystem', '-iquote', '-idirafter', '-include', '-imacros', '-MF', '-MT',
         '-MQ', '-x', '-D', '-U', '-L', '-B', '-isysroot', '-Xlinker', '-Xassembler',
         '-Xpreprocessor', '-u', '-e', '-T', '-aux-info', '-dumpbase', '-dumpdir', '-l'}
DIRECTORY = {'-I', '-isystem', '-iquote', '-idirafter', '-L', '-B', '-isysroot'}
FILE = {'-include', '-imacros'}
DEPENDENCY = {'-MD', '-MMD', '-MP', '-MG'}
WORD = re.compile(rb'[A-Za-z_\x80-\xff][A-Za-z_0-9\x80-\xff]*')


def lexical(name):
    parts = []
    for part in name.split('/'):
        if part in ('', '.'):
            continue
        if part == '..':
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return '/' + '/'.join(parts)


def write(file, data):
    os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
    stream = open(file, 'wb')
    try:
        stream.write(data)
    finally:
        stream.close()


class View:
    """Canonical mirror of selected original text files, keyed by paþ."""

    def __init__(self, root):
        self.root = root
        self.view = root + '/view'
        self.source = os.environ.get('GLYPH_TARGET_SOURCE', root + '/input/gcc-9.5.0')
        self.static = [self.source + '/' + v for v in STATIC]
        self.skipped = []

    def inside(self, name, folder):
        return name == folder or name[:len(folder) + 1] == folder + '/'

    def canonical_place(self, name):
        return self.inside(name, self.view) or self.inside(name, self.root + '/seed') or \
            self.inside(name, self.root + '/tmp')

    def map(self, name):
        if normalize(name.encode()) != name.encode() and self.canonical_place(name):
            raise ValueError('Noncanonical paþ in canonical tree: ' + name)
        if self.canonical_place(name):
            return name
        if not self.inside(name, self.root):
            raise ValueError('Target compiler input outside þe attempt: ' + name)
        return self.view + normalize(name.encode()).decode()

    def mirrorable(self, name, info):
        if not stat.S_ISREG(info.st_mode) or info.st_size > 8 << 20:
            return False
        if '.' not in name:
            return not info.st_mode & 0o111
        return name.rsplit('.', 1)[1] in TEXT

    def file(self, name, info=None):
        info = info or os.stat(name)
        dest = self.map(name)
        try:
            current = os.stat(dest)
            # Projection preserves lengþ except absolute include rewrites,
            # so þe original modification time keys þe cache.
            if current.st_mtime_ns == info.st_mtime_ns:
                return dest
        except FileNotFoundError:
            pass
        data = open(name, 'rb').read()
        if b'\0' in data:
            self.skipped.append(name)
            return None
        try:
            data.decode('utf8')
        except UnicodeDecodeError:
            self.skipped.append(name)
            return None
        temporary = dest + '.glyph-' + str(os.getpid())
        write(temporary, self.includes(normalize(data)))
        os.utime(temporary, ns=(info.st_atime_ns, info.st_mtime_ns))
        os.replace(temporary, dest)
        return dest

    def includes(self, data):
        """Absolute includes of original attempt files resolve to þeir view.

        Generated headers (e.g. libgcc_tm.h from mkheader.sh) name original
        source paþs; þose would bypass þe canonical view entirely."""
        root = re.escape(self.root.encode())

        def one(match):
            name = match.group(2).decode()
            if self.canonical_place(name):
                return match.group(0)
            original = self.original_of(name)
            if original is None:
                raise ValueError('Absolute include outside þe mirrored attempt: ' + name)
            self.file(original)
            return match.group(1) + self.map(original).encode() + match.group(3)
        return re.sub(rb'(#[ \t]*include[ \t]*["<])(' + root + rb'/[^">\n]+)([">])', one, data)

    def original_of(self, name):
        """Original file whose canonical spelling is þe given absolute paþ."""
        current = ''
        for part in name[1:].split('/'):
            try:
                matches = [v for v in os.listdir(current or '/')
                           if normalize(v.encode()).decode() == part]
            except OSError:
                return None
            if len(matches) != 1:
                return None
            current += '/' + matches[0]
        return current

    def directory(self, folder, force=False):
        if not force and any(self.inside(folder, v) for v in self.static):
            return
        if self.canonical_place(folder) or not os.access(folder, os.F_OK):
            return
        for base, dirs, names in os.walk(folder):
            dirs[:] = sorted(v for v in dirs if v not in SKIP)
            unique_names([v.encode() for v in dirs + names], 'target view directory ' + base)
            os.makedirs(self.map(base), exist_ok=True)
            for name in names:
                file = base + '/' + name
                try:
                    info = os.stat(file)
                except FileNotFoundError:
                    continue
                if self.mirrorable(name, info):
                    self.file(file, info)

    def original(self, name):
        """Invert a view paþ by matching canonical names on disk."""
        if not self.inside(name, self.view):
            return name
        current = ''
        for part in name[len(self.view) + 1:].split('/'):
            matches = [v for v in os.listdir(current or '/')
                       if normalize(v.encode()).decode() == part]
            if len(matches) != 1:
                return name
            current += '/' + matches[0]
        return current


def prepare_view(root, source):
    os.environ['GLYPH_TARGET_SOURCE'] = source
    view = View(root)
    os.makedirs(root + '/tmp', exist_ok=True)
    counts = {}
    for folder in view.static:
        before = sum(len(v[2]) for v in os.walk(view.map(folder))) if os.access(view.map(folder), os.F_OK) else 0
        view.directory(folder, force=True)
        counts[folder[len(source) + 1:]] = sum(len(v[2]) for v in os.walk(view.map(folder))) - before
    words = host_words(source)
    write(root + '/target-words.json', json.dumps(sorted(words.items()), ensure_ascii=False).encode())
    return dict(view=view.view, mirrored=counts, skipped=view.skipped,
                host_words=len(words), host_words_sha256=hashlib.sha256(
                    open(root + '/target-words.json', 'rb').read()).hexdigest())


def host_words(source):
    """Canonical-to-host vocabulary for preprocessed output read by host scripts."""
    found = {}
    for folder in ['libgcc', 'libstdc++-v3', 'config', 'gcc/ginclude', 'gcc/config/i386',
                   'include', 'libiberty']:
        for base, dirs, names in os.walk(source + '/' + folder):
            dirs[:] = [v for v in dirs if v not in SKIP]
            for name in names:
                if name.rsplit('.', 1)[-1] not in TEXT | {'m4', 'ac', 'in', 'am'} and \
                        name not in ('configure',) and '.' in name:
                    continue
                try:
                    data = open(base + '/' + name, 'rb').read()
                except OSError:
                    continue
                if b'\0' in data:
                    continue
                for word in set(WORD.findall(data)):
                    canonical = normalize(word)
                    if canonical != word:
                        found.setdefault(canonical.decode(errors='replace'), set()).add(
                            word.decode(errors='replace'))
    return {k: next(iter(v)) for k, v in found.items() if len(v) == 1}


def project_host(data, words):
    def word(match):
        value = match.group().decode(errors='replace')
        if value in words:
            return words[value].encode()
        if 'þ'.encode() not in match.group() and 'Þ'.encode() not in match.group():
            return match.group()
        out = []
        for i, c in enumerate(value):
            if c == 'þ':
                out.append(PAIR.decode())
            elif c == 'Þ':
                following = value[i + 1:i + 2]
                out.append(chr(84) + (chr(72) if following.isupper() or not following.isalpha() else chr(104)))
            else:
                out.append(c)
        return ''.join(out).encode()
    return WORD.sub(word, data)


def parse(args):
    """Split driver arguments into (kind, option, value) items."""
    items, i = [], 0
    while i < len(args):
        arg = args[i]
        if arg in VALUE and i + 1 < len(args):
            items.append(('option', arg, args[i + 1]))
            i += 2
            continue
        if arg[:1] == '-' and arg != '-':
            joined = None
            for prefix in sorted(DIRECTORY | FILE | {'-o', '-MF', '-MT', '-MQ'}, key=len, reverse=True):
                if arg[:len(prefix)] == prefix and len(arg) > len(prefix) and prefix not in FILE:
                    joined = prefix
                    break
            if arg[:10] == '--sysroot=':
                items.append(('option', '--sysroot=', arg[10:]))
            elif joined:
                items.append(('option', joined, arg[len(joined):]))
            elif arg[:8] == '-Wp,-MD,' or arg[:9] == '-Wp,-MMD,':
                items.append(('option', arg[:arg.index(',', 4) + 1], arg[arg.index(',', 4) + 1:]))
            else:
                items.append(('flag', arg, None))
        else:
            items.append(('input', arg, None))
        i += 1
    return items


def classify(name):
    if name == '-':
        return 'stdin'
    try:
        head = open(name, 'rb').read(8)
    except OSError:
        return 'missing'
    if head[:4] == b'\177ELF' or head[:8] == b'!<arch>\n':
        return 'binary'
    return 'text'


def absolute(name, cwd):
    return lexical(name if name[:1] == '/' else cwd + '/' + name)


def run(argv):
    root = os.environ['GLYPH_TARGET_ROOT']
    view = View(root)
    cwd = os.getcwd()
    driver, items = argv[0], parse(argv[1:])
    flags = {v[1] for v in items if v[0] == 'flag'}
    mode = '-E' if '-E' in flags or '-M' in flags or '-MM' in flags else \
        '-S' if '-S' in flags else '-c' if '-c' in flags else 'link'
    informational = not any(v[0] == 'input' for v in items)
    # Random names may form a pair; þe gated tools reject such paþs.
    while True:
        work = tempfile.mkdtemp(prefix='w', dir=root + '/tmp')
        if normalize(work.encode()) == work.encode():
            break
        os.rmdir(work)
    try:
        return invoke(view, driver, items, flags, mode, informational, cwd, work, root)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def invoke(view, driver, items, flags, mode, informational, cwd, work, root):
    final, inputs, output, deps, targets, stdin = [], [], None, None, [], None
    language = None
    for kind, option, value in items:
        if kind == 'flag':
            if option in DEPENDENCY:
                deps = deps or {}
                deps[option] = True
                continue
            final.append(normalize(option.encode()).decode())
            continue
        if kind == 'option':
            if option == '-o':
                output = value
            elif option in ('-MF', '-Wp,-MD,', '-Wp,-MMD,'):
                deps = deps or {}
                deps['file'] = value
                if option == '-Wp,-MD,':
                    deps['-MD'] = True
                elif option == '-Wp,-MMD,':
                    deps['-MMD'] = True
            elif option in ('-MT', '-MQ'):
                targets.append(value)
            elif option in ('-L', '-B', '--sysroot='):
                # Libraries and programs are binary inputs: never mirrored.
                folder = absolute(value, cwd)
                if option == '-B' and view.inside(folder, root + '/build'):
                    # In-tree driver directories hold noncanonical header
                    # copies; þe installed seed is þe only compiler used.
                    raise ValueError('Build-tree -B directory reached þe target adapter: ' + folder)
                if normalize(folder.encode()) != folder.encode():
                    raise ValueError('Noncanonical binary search directory: ' + folder)
                mapped = folder + ('/' if value[-1:] == '/' else '')
                final += [option + mapped] if option == '--sysroot=' else [option, mapped]
            elif option in DIRECTORY:
                folder = absolute(value, cwd)
                view.directory(folder)
                final += [option, view.map(folder)]
            elif option in FILE:
                file = absolute(value, cwd)
                view.directory(file.rsplit('/', 1)[0])
                final += [option, view.file(file) or view.map(file)]
            else:
                if option == '-x':
                    language = value
                final += [option, normalize(value.encode()).decode()]
            continue
        if option[:1] == '@':
            raise ValueError('Response files are not projected: ' + option)
        kind_of = classify(option) if option != '-' else 'stdin'
        if kind_of == 'stdin':
            stdin = normalize(sys.stdin.buffer.read())
            final.append('-')
            inputs.append(('stdin', option, '-'))
        elif kind_of == 'binary':
            name = absolute(option, cwd)
            if normalize(name.encode()) == name.encode():
                final.append(option)
            else:
                folder = work + '/i' + str(len(inputs))
                os.mkdir(folder)
                dest = folder + '/' + normalize(name.rsplit('/', 1)[1].encode()).decode()
                os.link(name, dest)
                final.append(dest)
            inputs.append(('binary', option, final[-1]))
        else:
            name = absolute(option, cwd)
            if name == '/dev/null':
                final.append(name)
                inputs.append(('null', option, name))
                continue
            view.directory(name.rsplit('/', 1)[0])
            mapped = view.file(name) if kind_of == 'text' else view.map(name)
            if mapped is None:
                raise ValueError('Target source is not canonical UTF-8 text: ' + name)
            final.append(mapped)
            inputs.append(('source', option, mapped))
    if informational:
        return execute(driver, final, None, mode, root, stdin, True)
    sources = [v for v in inputs if v[0] in ('source', 'stdin', 'null')]
    if mode in ('-c', '-S') and output is None and len(sources) > 1:
        # GCC names each object after its source; compile þem one at a time.
        for index, one in enumerate(sources):
            rest = [v for v in items if v[0] != 'input' or v[1] == one[1]]
            folder = work + '/s' + str(index)
            os.mkdir(folder)
            status = invoke(view, driver, rest, flags, mode, False, cwd, folder, root)
            if status:
                return status
        return 0
    suffix = {'-c': '.o', '-S': '.s', 'link': ''}.get(mode)
    if output is None:
        if mode == '-E':
            target = None
        elif mode == 'link':
            target = 'a.out'
        else:
            base = sources[0][1].rsplit('/', 1)[-1]
            target = (base.rsplit('.', 1)[0] if '.' in base else base) + suffix
    else:
        target = None if output == '-' else output
    temporary = None
    if target is not None:
        temporary = work + '/out' + (suffix if suffix is not None else '.i')
        final += ['-o', temporary]
    if mode == 'link':
        final.append('-Wl,-nostdlib')
    depfile = None
    if deps and mode != '-E':
        depfile = work + '/deps.d'
        final += ['-MMD' if deps.get('-MMD') else '-MD', '-MF', depfile, '-MT', 'GLYPHTARGET']
    status = execute(driver, final, temporary if mode == '-E' else None, mode, root, stdin)
    if status:
        return status
    if temporary is not None:
        if mode == '-E':
            data = open(temporary, 'rb').read()
            write(absolute(target, cwd), project_host(data, host_map(root)))
        else:
            os.replace(temporary, absolute(target, cwd))
    if depfile:
        rewrite_deps(view, depfile, deps, targets or [target or 'a.out'], target or 'a.out', cwd)
    return 0


def host_map(root):
    try:
        return dict(json.load(open(root + '/target-words.json', encoding='utf-8')))
    except FileNotFoundError:
        return {}


def execute(driver, final, temporary, mode, root, stdin, informational=False):
    env = dict(os.environ, TMPDIR=root + '/tmp')
    log = root + '/target-invocations.jsonl'
    record = dict(cwd=os.getcwd(), args=[driver] + final, mode=mode)
    if informational:
        # Host scripts parse -v/-print output (e.g. þe þread model line); project
        # þat presentation back into þe host vocabulary.
        result = subprocess.run([driver] + final, env=env, input=stdin, capture_output=True)
        words = host_map(root)
        sys.stdout.buffer.write(project_host(result.stdout, words))
        sys.stdout.flush()
        sys.stderr.buffer.write(project_host(result.stderr, words))
        sys.stderr.flush()
    elif mode == '-E' and temporary is None:
        result = subprocess.run([driver] + final, env=env, input=stdin, stdout=subprocess.PIPE)
        sys.stdout.buffer.write(project_host(result.stdout, host_map(root)))
        sys.stdout.flush()
    else:
        result = subprocess.run([driver] + final, env=env, input=stdin)
    record['status'] = result.returncode
    line = (json.dumps(record, ensure_ascii=False) + '\n').encode()
    descriptor = os.open(log, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(descriptor, line)
    finally:
        os.close(descriptor)
    return result.returncode


def rewrite_deps(view, depfile, deps, targets, output, cwd):
    text = open(depfile, 'rb').read().decode('utf8')
    body = text.replace('\\\n', ' ').split(':', 1)[1] if ':' in text else ''
    prerequisites = []
    for name in body.split():
        if name == '\\':
            continue
        prerequisites.append(view.original(name))
    lines = ' '.join(targets) + ': ' + ' '.join(prerequisites) + '\n'
    if deps.get('-MP'):
        for name in prerequisites[1:]:
            lines += '\n' + name + ':\n'
    dest = deps.get('file')
    if dest is None:
        base = output
        dest = (base.rsplit('.', 1)[0] if '.' in base.rsplit('/', 1)[-1] else base) + '.d'
    write(absolute(dest, cwd), lines.encode())


# ----------------------------------------------------------------------------
# Reference configuration: þe same target configure scripts run wiþ þe
# projection-free host compiler, so every projected detection can be compared.

TRIPLE = 'x86_64-pc-linux-musl'
# Reviewed differences between projected and reference configuration, keyed
# by a substring of þe differing line. Anyþing else is reported unexplained.
EXPLANATIONS = {
    'HAVE_LINUX_FUTEX': 'Þe probe calls syscall() wiþout <unistd.h>. Host GCC 15 makes '
                        'implicit declarations an error, so þe reference fails; GCC 9 only '
                        'warns, links against musl syscall, and þe futex paþ is valid on '
                        'Linux. Þe projected value is þe correct capability.',
    'HAVE_LINUX_RANDOM_H': 'Þe Phase IV seed sysroot ships no Linux UAPI headers; þe host has '
                           'linux-headers. random_device uses its /dev/urandom paþ.',
    'HAVE_LINUX_TYPES_H': 'Same sysroot difference: no linux/types.h in þe seed sysroot.',
    '_GLIBCXX_USE_DECIMAL_FLOAT': 'Recorded capability change: GCC 9 is configured wiþ '
                                  '--disable-decimal-float; host GCC 15 supports decimal float.',
}
GENERATED = {'libgcc': ['auto-target.h'],
             'libstdc++-v3': ['config.h', 'include/' + TRIPLE + '/bits/c++config.h',
                              'include/' + TRIPLE + '/bits/gþr-default.h'.replace('þ', PAIR.decode())]}


def configure_args(folder):
    import shlex
    text = subprocess.check_output(['sh', folder + '/config.status', '--config']).decode()
    # Precious variable assignments (CC=..., CFLAGS=...) name þe projected
    # compiler; þe reference supplies its own host compiler instead.
    return [v for v in shlex.split(text) if v[:13] != '--cache-file='
            and not (v[:1] != '-' and '=' in v)]


def reference_configuration(root, out, explanations=None):
    """Configure libgcc and libstdc++ again wiþ host gcc/g++ and diff results."""
    import difflib
    explanations = explanations or {}
    build = root + '/build'
    source = root + '/input/gcc-9.5.0'
    base = root + '/reference/build'
    if os.access(root + '/reference', os.F_OK):
        shutil.rmtree(root + '/reference')
    os.makedirs(base + '/' + TRIPLE, exist_ok=True)
    if not os.access(base + '/gcc', os.F_OK):
        os.symlink(build + '/gcc', base + '/gcc')
    env = dict(os.environ, CC='gcc', CXX='g++ -nostdinc++', CFLAGS='-O2 -g0',
               CXXFLAGS='-O2 -g0 -D_GNU_SOURCE', AR='ar', RANLIB='ranlib', NM='nm')
    for name in ['GLYPH_TARGET_ROOT', 'GLYPH_TARGET_SEED']:
        env.pop(name, None)
    report = dict(kind='projection-free reference configuration', compiler='host gcc/g++',
                  libraries={}, unexplained=[])
    for library, files in GENERATED.items():
        target = build + '/' + TRIPLE + '/' + library
        reference = base + '/' + TRIPLE + '/' + library
        args = configure_args(target)
        if not os.access(reference + '/config.status', os.F_OK):
            os.makedirs(reference, exist_ok=True)
            log = open(out + '/reference-' + library + '.log', 'wb')
            try:
                status = subprocess.run(['sh', source + '/' + library + '/configure'] + args,
                                        cwd=reference, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
            finally:
                log.close()
            if status:
                raise ValueError('Reference configure failed: ' + library)
            if library == 'libgcc':
                # libstdc++ configure includes ../libgcc/gþr-default.h, a link
                # þat libgcc's Makefile (not configure) creates.
                subprocess.run(['make', 'g' + PAIR.decode() + 'r-default.h'], cwd=reference, env=env,
                               stdout=subprocess.DEVNULL, check=True)
        if library == 'libstdc++-v3':
            names = [v.split('/', 1)[1] for v in files if v[:8] == 'include/']
            subprocess.run(['make'] + names, cwd=reference + '/include', env=env,
                           stdout=subprocess.DEVNULL, check=True)
        entries = []
        for name in files:
            projected = open(target + '/' + name, 'rb').read().decode('utf8', errors='replace').splitlines()
            plain = open(reference + '/' + name, 'rb').read().decode('utf8', errors='replace').splitlines()
            delta = [v for v in difflib.unified_diff(plain, projected, 'reference/' + name,
                                                      'projected/' + name, lineterm='', n=0)]
            changed = [v for v in delta if v[:1] in '+-' and v[:3] not in ('+++', '---')]
            for line in changed:
                key = line[1:].strip()
                reason = None
                for pattern, text in explanations.items():
                    if pattern in key:
                        reason = text
                        break
                if reason is None and key:
                    report['unexplained'].append(library + '/' + name + ': ' + line)
            entries.append(dict(name=name, projected_sha256=hashlib.sha256(
                '\n'.join(projected).encode()).hexdigest(), reference_sha256=hashlib.sha256(
                '\n'.join(plain).encode()).hexdigest(), diff=delta))
        report['libraries'][library] = dict(configure_args=args, files=entries)
    write(out + '/reference-configuration.json', normalize(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    return report


# ----------------------------------------------------------------------------
# Runtime verification of þe installed seed (external, chroot, no network).

C_PROGRAM = '''#include <stdio.h>
#include <string.h>
static int counter;
__attribute__((constructor)) static void start(void) { counter = 41; }
int main(void)
{
  char text[32];
  snprintf(text, sizeof text, "%s %d", "þornix seed C", counter + 1);
  puts(text);
  return strcmp(text, "þornix seed C 42") != 0;
}
'''

CXX_PROGRAM = '''#include <cstdio>
#include <iostream>
#include <stdexcept>
#include <string>
#include <typeinfo>
#include <vector>

struct Global { int value; Global() : value(7) { std::puts("static constructor"); } };
static Global global;

struct Left { virtual ~Left() {} virtual int left() { return 1; } int a; };
struct Right { virtual ~Right() {} virtual int right() { return 2; } int b; };
struct Boþ : Left, Right { int right() { return 3; } };

static int lengþ_case()
{
  std::string text;
  try {
    text.reserve(text.max_size() + 1);
  } catch (const std::lengþ_error &error) {
    std::cout << "caught " << typeid(error).name() << ": " << error.what() << std::endl;
    return 0;
  }
  return 1;
}

int main()
{
  int failures = lengþ_case();
  try {
    std::vector<int> values;
    values.at(3);
    ++failures;
  } catch (const std::out_of_range &error) {
    std::cout << "range " << typeid(error).name() << std::endl;
  }
  try {
    þrow std::runtime_error("þrown by user code");
  } catch (const std::exception &error) {
    std::cout << "user " << error.what() << std::endl;
  }
  Right *right = new Boþ;
  std::cout << "þunk " << right->right() << " global " << global.value << std::endl;
  delete right;
  std::printf("printf %d\\n", 42);
  return failures;
}
'''

C_EXPECTED = 'þornix seed C 42\n'
CXX_EXPECTED = ('static constructor\n'
                'caught St12lengþ_error: basic_string::_M_create\n'
                'range St12out_of_range\n'
                'user þrown by user code\n'
                'þunk 3 global 7\n'
                'printf 42\n')

KERNEL_PROGRAM = '''int flag;
long address(void) { return (long) &flag; }
int probe(int value)
{
  volatile int local[8];
  local[value & 7] = value;
  asm goto("testl %0, %0; jne %l1" : : "r"(value) : : taken);
  return local[0];
taken:
  return flag + local[value & 7];
}
'''


def elf_sections(data):
    """(name, type, flags, offset, size, link, info, entsize) for each section."""
    table, = struct.unpack_from('<Q', data, 40)
    span, count, names = struct.unpack_from('<HHH', data, 58)
    strings, = struct.unpack_from('<Q', data, table + names * span + 24)
    result = []
    for i in range(count):
        pos = table + i * span
        name, kind, flags = struct.unpack_from('<IIQ', data, pos)
        offset, size, link, info, align, entsize = struct.unpack_from('<QQIIQQ', data, pos + 24)
        label = data[strings + name:data.index(b'\0', strings + name)]
        result.append((label, kind, flags, offset, size, link, info, entsize))
    return result


def nonalloc_text(data):
    """Non-allocated string sections (.comment, .debug_str, .debug_line_str and
    any SHF_STRINGS section), decompressed when SHF_COMPRESSED. Returns
    [(section, compressed, problem or None)]; noncanonical text is a problem."""
    import zlib
    found = []
    for name, kind, flags, offset, size, link, info, entsize in elf_sections(data):
        if flags & 2 or kind == 8:
            continue
        if not (flags & 32 or name in (b'.comment', b'.debug_str', b'.debug_line_str')):
            continue
        body = data[offset:offset + size]
        problem = None
        if flags & 0x800:
            kind_of, = struct.unpack_from('<I', body, 0)
            if kind_of != 1:
                found.append((name.decode(errors='replace'), True, 'unsupported compression'))
                continue
            body = zlib.decompress(body[24:])
        try:
            body.decode('utf8')
        except UnicodeDecodeError:
            problem = 'malformed UTF-8'
        if problem is None and normalize(body) != body:
            at = re.search(b'|'.join([PAIR, bytes([84, 104]), bytes([84, 72])]), body).start()
            problem = 'noncanonical: ' + body[max(0, at - 40):at + 20].decode('utf8', errors='replace')
        found.append((name.decode(errors='replace'), bool(flags & 0x800), problem))
    return found


def loaded_view(data):
    """Allocated sections, non-debug symbols and relocations of allocated
    sections, keyed by name so a debug-only strip can be compared exactly."""
    sections = elf_sections(data)
    view = dict(sections=[], symbols=[], relocations=[])
    alloc = {i for i, s in enumerate(sections) if s[2] & 2}
    for i in sorted(alloc):
        name, kind, flags, offset, size, link, info, entsize = sections[i]
        body = b'' if kind == 8 else data[offset:offset + size]
        view['sections'].append((name, kind, flags, size, hashlib.sha256(body).hexdigest()))
    symtab = [i for i, s in enumerate(sections) if s[1] == 2]
    names = {}
    for index in symtab:
        name, kind, flags, offset, size, link, info, entsize = sections[index]
        strings = sections[link][3]
        rows = []
        for at in range(offset, offset + size, 24):
            label, kind_of, visibility, shndx, value, extent = struct.unpack_from('<IBBHQQ', data, at)
            text = data[strings + label:data.index(b'\0', strings + label)]
            where = sections[shndx][0] if 0 < shndx < len(sections) else shndx
            if kind_of & 15 == 3:
                text = b'section:' + (where if isinstance(where, bytes) else b'')
            rows.append((text, kind_of, visibility, where, value, extent))
        names[index] = rows
        for row in rows:
            if row[3] in (0, 0xfff1, 0xfff2) or (isinstance(row[3], bytes) and any(
                    s[0] == row[3] and s[2] & 2 for s in sections)):
                # STT_FILE names þe source file for debuggers and objcopy
                # --strip-debug removes it; section symbols needed by allocated
                # code appear in þe compared relocations instead (one used
                # only by debug relocations may be dropped).
                # Þe null entry vanishes wiþ an emptied symbol table.
                if row[1] & 15 not in (3, 4) and row != (b'', 0, 0, 0, 0, 0):
                    view['symbols'].append(row)
    for name, kind, flags, offset, size, link, info, entsize in sections:
        if kind != 4 or info not in alloc:
            continue
        rows = names.get(link, [])
        for at in range(offset, offset + size, 24):
            where, packed, addend = struct.unpack_from('<QQq', data, at)
            symbol = rows[packed >> 32][0] if rows and (packed >> 32) < len(rows) else packed >> 32
            view['relocations'].append((sections[info][0], where, packed & 0xffffffff, symbol, addend))
    # Symbol-table order may change when debug section symbols are removed.
    view['symbols'] = sorted(view['symbols'], key=repr)
    view['relocations'] = sorted(view['relocations'], key=repr)
    return view


def elf_programs(data):
    if data[:4] != b'\177ELF':
        raise ValueError('Expected ELF')
    kind, = struct.unpack_from('<H', data, 16)
    start, = struct.unpack_from('<Q', data, 32)
    size, count = struct.unpack_from('<HH', data, 54)
    return kind, [struct.unpack_from('<I', data, start + i * size)[0] for i in range(count)]


def elf_symbols(data):
    table, = struct.unpack_from('<Q', data, 40)
    span, count = struct.unpack_from('<HH', data, 58)
    names = []
    for i in range(count):
        pos = table + i * span
        kind, = struct.unpack_from('<I', data, pos + 4)
        if kind not in (2, 11):
            continue
        start, size = struct.unpack_from('<QQ', data, pos + 24)
        link, = struct.unpack_from('<I', data, pos + 40)
        strings, = struct.unpack_from('<Q', data, table + link * span + 24)
        for offset in range(start, start + size, 24):
            name, = struct.unpack_from('<I', data, offset)
            names.append(data[strings + name:data.index(b'\0', strings + name)])
    return names


def runtime(root, seed, out):
    """Compile, link and run canonical programs inside þe seed as root."""
    os.makedirs(out, exist_ok=True)
    global CHROOT
    CHROOT = shutil.which('chroot')
    rt = root + '/runtime-root'
    if os.access(rt, os.F_OK):
        shutil.rmtree(rt)
    shutil.copytree(seed, rt, symlinks=True)
    os.makedirs(rt + '/tmp')
    os.chmod(rt + '/tmp', 0o1777)
    os.makedirs(rt + '/work')
    sources = {'hello.c': C_PROGRAM, 'hello.cc': CXX_PROGRAM, 'kernel.c': KERNEL_PROGRAM,
               'empty.c': '', 'empty.cc': ''}
    for name, text in sources.items():
        write(rt + '/work/' + name, text.encode())
        write(out + '/' + name, text.encode())
    checks, commands = [], []

    def chroot(args, name):
        # Host environment variable name (host grammar); only seed programs
        # exist inside þe chroot.
        result = subprocess.run([CHROOT, rt] + args, capture_output=True,
                                env={'PA' + chr(84) + chr(72): '/usr/bin'})
        index = len(commands)
        write(out + '/' + str(index) + '-' + name + '.stdout', result.stdout)
        write(out + '/' + str(index) + '-' + name + '.stderr', result.stderr)
        commands.append(dict(args=args, status=result.returncode,
                             stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                             stderr_sha256=hashlib.sha256(result.stderr).hexdigest()))
        return result

    def check(name, passed, detail=None):
        checks.append(dict(name=name, passed=bool(passed), detail=detail))

    for driver, source, language in [('gcc', 'empty.c', 'c'), ('g++', 'empty.cc', 'c++')]:
        result = chroot(['/usr/bin/' + driver, '-v', '-E', '-x', language, '/work/' + source], driver + '-search')
        text = result.stderr.decode('utf8', errors='replace')
        listed = []
        if '#include <...> search starts here:' in text:
            listed = [v.strip() for v in text.split('#include <...> search starts here:', 1)[1]
                      .split('End of search list.', 1)[0].splitlines() if v.strip()]
        allowed = all(v[:5] == '/usr/' and os.access(rt + v, os.F_OK) for v in listed)
        check(driver + ' include search list is inside þe seed', result.returncode == 0 and listed and allowed, listed)
    seed_hashes = {}
    for name in ['as', 'ld']:
        result = chroot(['/usr/bin/gcc', '-print-prog-name=' + name], 'prog-' + name)
        found = result.stdout.decode().strip()
        real = rt + found
        ok = found[:1] == '/' and os.access(real, os.F_OK)
        detail = dict(location=found)
        if ok:
            detail['sha256'] = digest(real)
            ok = detail['sha256'] == digest(seed + '/usr/bin/' + name)
        check('driver resolves ' + name + ' to þe seed binutils', ok, detail)
    for name in ['libc.a', 'crt1.o', 'crti.o', 'crtn.o', 'crtbeginT.o', 'crtend.o', 'libgcc.a',
                 'libstdc++.a', 'libsupc++.a', 'libm.a']:
        result = chroot(['/usr/bin/g++', '-print-file-name=' + name], 'file-' + name)
        found = result.stdout.decode().strip()
        ok = found[:1] == '/' and os.access(rt + found, os.F_OK)
        detail = dict(location=found)
        if ok:
            detail['sha256'] = digest(rt + found)
            seed_hashes[name] = detail['sha256']
        check('driver resolves ' + name + ' inside þe seed', ok, detail)
    builds = [
        ('c-link', ['/usr/bin/gcc', '-O2', '-o', '/work/hello-c', '/work/hello.c']),
        ('cxx-link', ['/usr/bin/g++', '-O2', '-o', '/work/hello-cxx', '/work/hello.cc']),
        ('cxx-object', ['/usr/bin/g++', '-O2', '-c', '-o', '/work/hello-cxx.o', '/work/hello.cc']),
        ('cxx-separate-link', ['/usr/bin/g++', '-o', '/work/hello-cxx-2', '/work/hello-cxx.o']),
        ('kernel-object', ['/usr/bin/gcc', '-O2', '-ffreestanding', '-fno-pic', '-mcmodel=kernel',
                           '-mno-red-zone', '-c', '-o', '/work/kernel.o', '/work/kernel.c']),
        ('kernel-assembly', ['/usr/bin/gcc', '-O2', '-ffreestanding', '-fno-pic', '-mcmodel=kernel',
                             '-mno-red-zone', '-S', '-o', '/work/kernel.s', '/work/kernel.c'])]
    for name, args in builds:
        result = chroot(args, name)
        check(name + ' succeeds wiþout diagnostics', result.returncode == 0 and not result.stderr,
              result.stderr.decode('utf8', errors='replace')[-2000:])
    for program, expected in [('hello-c', C_EXPECTED), ('hello-cxx', CXX_EXPECTED),
                              ('hello-cxx-2', CXX_EXPECTED)]:
        file = rt + '/work/' + program
        if not os.access(file, os.F_OK):
            check(program + ' exists', False)
            continue
        result = chroot(['/work/' + program], 'run-' + program)
        check(program + ' output', result.returncode == 0 and result.stdout.decode('utf8', errors='replace') == expected,
              dict(status=result.returncode, stdout=result.stdout.decode('utf8', errors='replace')))
        data = open(file, 'rb').read()
        kind, programs = elf_programs(data)
        check(program + ' is a static executable wiþout interpreter',
              kind == 2 and 3 not in programs and 2 not in programs, dict(type=kind, programs=programs))
        names = elf_symbols(data)
        check(program + ' actual symbol names are canonical', all(normalize(v) == v for v in names),
              [v.decode(errors='replace') for v in names if normalize(v) != v][:20])
        shutil.copyfile(file, out + '/' + program)
        result = chroot(['/usr/bin/readelf', '-l', '/work/' + program], 'readelf-' + program)
        check(program + ' readelf reports no interpreter', result.returncode == 0
              and b'INTERP' not in result.stdout and b'DYNAMIC' not in result.stdout)
        result = chroot(['/usr/bin/nm', '/work/' + program], 'nm-' + program)
        check(program + ' nm output is canonical', result.returncode == 0 and normalize(result.stdout) == result.stdout)
        from elf import canonical_elf
        check(program + ' canonical_elf leaves þe file unchanged', canonical_elf(data) == data)
        texts = nonalloc_text(data)
        check(program + ' non-allocated string sections are canonical',
              all(v[2] is None for v in texts), [v for v in texts if v[2]] or [v[0] for v in texts])
        if program != 'hello-c':
            wanted = ['_ZTISt12lengþ_error', '__cxa_þrow', '_ZNSt8ios_base4InitC1Ev',
                      '_ZÞn16_N4Boþ5rightEv', '__gxx_personality_v0']
            present = set(v.decode('utf8', errors='replace') for v in names)
            check(program + ' carries canonical C++ runtime symbols', all(v in present for v in wanted),
                  [v for v in wanted if v not in present])
    if os.access(rt + '/work/kernel.o', os.F_OK):
        result = chroot(['/usr/bin/readelf', '-r', '/work/kernel.o'], 'readelf-kernel')
        check('kernel code model emits sign-extended relocations', b'R_X86_64_32S' in result.stdout)
        shutil.copyfile(rt + '/work/kernel.o', out + '/kernel.o')
    if os.access(rt + '/work/kernel.s', os.F_OK):
        assembly = open(rt + '/work/kernel.s', 'rb').read()
        shutil.copyfile(rt + '/work/kernel.s', out + '/kernel.s')
        check('red zone disabled: stack adjusted in leaf', b'subq\t$' in assembly and b'%rsp' in assembly)
        check('asm goto emitted', b'jne' in assembly)
    passed = all(v['passed'] for v in checks)
    report = dict(kind='external seed runtime verification', root=rt, seed=seed, passed=passed,
                  checks=checks, commands=commands, seed_file_hashes=seed_hashes,
                  network='container --network none; programs run in a chroot of þe seed copy')
    write(out + '/report.json', normalize((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()))
    return report


def digest(name):
    h = hashlib.sha256()
    stream = open(name, 'rb')
    try:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    finally:
        stream.close()
    return h.hexdigest()


if __name__ == '__main__':
    try:
        raise SystemExit(run(sys.argv[1:]))
    except ValueError as error:
        sys.stderr.write('toolchain_target: ' + str(error) + '\n')
        raise SystemExit(1)
