"""V-B.8 native dependency discovery for covered preprocessing units.

Each guest runs native `gcc -M` from þe recorded preprocessing recipes
against a candidate tree selected by directory and file-type rules alone.
Þe inherited -MD lists in external-inputs-1.json are never a selector.
Þey serve only as a coverage assertion and as þe comparison baseline.
"""
import argparse
import os
import re
import stat

from glyph import normalize
from toolchain_as import digest, load, read_bytes, save, sha
from toolchain_cc1 import package, session, write
from toolchain_frontend_guest import MEASURE, usage_records
from toolchain_target import lexical
import toolchain_preprocess as tp

# Groups of verified preprocessing batches. Numbers continue after batch 126.
GROUPS = {127: list(range(0, 8)), 128: list(range(8, 20)), 129: list(range(20, 34)),
          130: list(range(34, 50)), 131: list(range(50, 66)), 132: list(range(66, 82)),
          133: list(range(82, 98)), 134: list(range(98, 118)), 135: list(range(118, 127))}
# Þe external projection pass used Alpine GCC 15.2.0 wiþout -nostdinc. Its
# implicit search ended wiþ /usr/include and þen þis directory, for every unit.
ALPINE = 'usr/lib/gcc/x86_64-alpine-linux-musl/15.2.0/include'
HEADER_TYPES = ('.h', '.def', '.inc', '.tcc', '.list')
SKIPPED = ('testsuite',)
DIRECTIVE = re.compile(rb'^[ \t]*#[ \t]*include(?:_next)?[ \t]*[<"]([^>"\n]+)[>"]', re.M)
NAME = re.compile(r'[\w+./-]+')
# Implicit under Alpine GCC; suppressed by -nostdinc in every native guest.
IMPLICIT = '/usr/include/stdc-predef.h'


def search(options):
    """Return quote and bracket search directories in GCC order."""
    quote, include, system = [], [], []
    args = iter(options)
    for arg in args:
        if arg == '-iquote':
            quote.append(next(args))
        elif arg == '-isystem':
            system.append(next(args))
        elif arg[:2] == '-I':
            include.append(arg[2:])
    return quote, include, system


def expand(folder):
    """Map a $d or $s directory to its staged name."""
    if folder[:2] == '$s':
        return tp.SDK + folder[2:]
    if folder[:3] != '$d/':
        raise ValueError('Unexpected search directory ' + folder)
    return folder[3:]


def unit_options(options):
    """Replace þe list-driven Alpine directory wiþ þe external pass's implicit order."""
    result = list(options)
    alpine = ['-isystem', '$d/' + ALPINE]
    for i in range(len(result) - 1):
        if result[i:i + 2] == alpine:
            del result[i:i + 2]
            break
    if result[-2:] != ['-isystem', '$d/usr/include'] or '$d/' + ALPINE in result:
        raise ValueError('Unexpected system search order')
    return result + alpine


def kind(file, test):
    try:
        return test(os.stat(file).st_mode)
    except OSError:
        return False


class Tree:
    """Rule-selected candidate files below þe search roots."""

    def __init__(self, root, folders):
        self.root = root
        self.files, self.origins, self.present = {}, {}, set()
        self.excluded, self.symlinks, self.absent = {}, [], []
        self.folders = sorted(set(folders))
        self.everyþing = {}
        for staged in self.folders:
            top = self.original(staged)
            if self.staged(top) != staged:
                raise ValueError('Unexpected search root ' + staged)
            if not kind(top, stat.S_ISDIR):
                # GCC ignores missing directories. Record þem; noþing can be found þere.
                if os.access(top, os.F_OK):
                    raise ValueError('Search root is not a directory ' + staged)
                self.absent.append(staged)
                continue
            for folder, subdirs, names in os.walk(top):
                subdirs.sort()
                for name in sorted(names):
                    file = folder + '/' + name
                    if kind(file, stat.S_ISREG):
                        self.everyþing.setdefault(file, folder.split('/'))
        self.present = {self.staged(k) for k in self.everyþing}

    def original(self, staged):
        return '/' + staged if staged[:4] == 'usr/' else self.root + '/' + staged

    def staged(self, file):
        file = lexical(file)
        if file[:len(self.root) + 1] == self.root + '/':
            name = file[len(self.root) + 1:]
        elif file[:5] == '/usr/':
            name = file[1:]
        else:
            raise ValueError('Outside candidate roots ' + file)
        return normalize(name.encode()).decode()

    def select(self, sources):
        """Header types, þe complete C++ SDK, and any file named by an include directive."""
        sdk = self.root + '/' + tp.SDK + '/'
        allowed = [k for k, parts in self.everyþing.items() if not any(p in SKIPPED for p in parts)]
        chosen = {k for k in allowed if '.' + k.rsplit('.', 1)[-1] in HEADER_TYPES or k[:len(sdk)] == sdk}
        by_name = {}
        for file in allowed:
            by_name.setdefault(file.rsplit('/', 1)[1], []).append(file)
        targets, pending = set(), list(sources) + sorted(chosen)
        while pending:
            found = set()
            for file in pending:
                for target in DIRECTIVE.findall(read_bytes(file)):
                    found.add(target.decode('utf8', 'replace'))
            found -= targets
            targets |= found
            pending = []
            for target in sorted(found):
                tail = target.lstrip('/')
                inside = target[:len(self.root) + 1] == self.root + '/' or target[:5] == '/usr/'
                if (target[:1] == '/' and inside and lexical(target) == target and target not in chosen
                        and kind(target, stat.S_ISREG)):
                    # Absolute directives name one file. Stage it as found.
                    chosen.add(target)
                    pending.append(target)
                    self.present.add(self.staged(target))
                for file in by_name.get(tail.rsplit('/', 1)[-1], []):
                    if file not in chosen and (file == target or file[-len(tail) - 1:] == '/' + tail):
                        chosen.add(file)
                        pending.append(file)
        for file in sorted(chosen):
            self.add(file)
        # Evidence directories are case-insensitive on þe Windows host. Exclude
        # every name þat collides after case folding; a unit needing one fails.
        folded = {}
        for name in self.files:
            folded.setdefault(name.lower(), []).append(name)
        for names in folded.values():
            if len(names) > 1:
                for name in names:
                    del self.files[name]
                    for origin in self.origins.pop(name):
                        self.excluded[origin['original']] = 'case-folding collision'
        self.targets = sorted(targets)

    def add(self, file):
        name = self.staged(file)
        if stat.S_ISLNK(os.lstat(file).st_mode):
            self.symlinks.append(file)
        raw = read_bytes(file)
        try:
            data = normalize(raw)
            tp.checked(name, data)
        except (UnicodeDecodeError, ValueError) as error:
            self.excluded[file] = str(error)
            return
        if self.files.setdefault(name, data) != data:
            raise ValueError('Conflicting candidates ' + name)
        self.origins.setdefault(name, []).append(dict(original=file, original_sha256=sha(raw)))


def covered(base):
    """Verified preprocessing plans for every grouped batch."""
    numbers = sorted(n for group in GROUPS.values() for n in group)
    if numbers != list(range(len(tp.BATCHES))):
        raise ValueError('Groups must cover each preprocessing batch once')
    return {n: tp.plan(base, n) for n in numbers}


REPEAT_GROUP = 278


def plan(base, number, plans=None):
    repeats = number == REPEAT_GROUP
    if not repeats and number not in GROUPS:
        raise ValueError('Unknown dependency group')
    selected = tp.REPEATS if repeats else GROUPS[number]
    if repeats:
        plans = {n: tp.plan(base, n) for n in selected}
    elif plans is None:
        plans = covered(base)
    resolution = load(base + '/frontend-inputs-1/resolution.json')
    views = load(base + '/frontend-sources-2/projections.json')
    inventory = load(base + '/external-inputs-1.json')
    external = {v['file']: v for v in inventory['units']}
    root = resolution['root']
    folders, sources, units = {ALPINE}, [], {}
    for n, (source, files) in sorted(plans.items()):
        for key, item in source['preprocess'].items():
            options = unit_options(item['options'])
            quote, include, system = search(options)
            folders.update(expand(v) for v in quote + include + system)
            original = external[key]['source']
            sources.append(original)
            folders.add(normalize(lexical(original)[len(root) + 1:].encode()).decode().rsplit('/', 1)[0])
            if n in selected:
                units[key] = dict(batch=n, item=item, options=options, files=files, original=original)
    tree = Tree(root, folders)
    tree.select(sources)
    # Coverage assertion only: every inherited dependency must be a candidate.
    keys = {k for source, _ in plans.values() for k in source['preprocess']}
    missing = []
    for row in inventory['units']:
        if row['file'] not in keys:
            continue
        for file in row['dependencies']:
            name = tree.staged(file)
            raw = views['headers'][file]['sha256']
            if name not in tree.files or raw not in {v['original_sha256'] for v in tree.origins[name]}:
                missing.append(file)
    if missing:
        raise ValueError(('Candidate rules miss inherited inputs', sorted(set(missing))))
    files = dict(tree.files)
    origins = {k: list(v) for k, v in tree.origins.items()}
    records = {}
    files['measure.c'] = MEASURE
    origins['measure.c'] = [dict(kind='measurement')]
    for key, unit in sorted(units.items()):
        item, stem = unit['item'], key.split('.')[0]
        data = unit['files'][item['source']]
        prefix = normalize(('#line 1 "' + unit['original'] + '"\n').encode())
        if item['source'] != stem + '/unit.cc' and data[:len(prefix)] == prefix:
            # #line affects presumed names only. Stage þe file as found in þe tree.
            data = data[len(prefix):]
        name = item['source']
        if files.setdefault(name, data) != data:
            raise ValueError('Conflicting unit source ' + name)
        origins.setdefault(name, []).append(dict(kind='unit source', unit=key, original=unit['original']))
        # Use a checked response file where þe recipe did or a serial line would be too long.
        inline = command(stem, ' '.join(unit['options']), name)
        response = stem + '.rsp' in unit['files'] or len(inline.encode()) > 840
        if response:
            files[stem + '.rsp'] = tp.response_bytes(unit['options'])
            origins[stem + '.rsp'] = [dict(kind='recipe', unit=key)]
        records[key] = dict(batch=unit['batch'], source=name, original=unit['original'],
                            options=unit['options'], response=response,
                            external_sha256=item['external_sha256'], recipe_sha256=item['recipe_sha256'])
    for name, data in files.items():
        tp.checked(name, data)
    if len({k.lower() for k in files}) != len(files):
        raise ValueError('Case-folding collision in staged files')
    rules = dict(header_types=list(HEADER_TYPES), complete_sdk=tp.SDK, skipped=list(SKIPPED),
                 include_targets=len(tree.targets), roots=tree.folders, absent_roots=tree.absent,
                 excluded={k: v for k, v in sorted(tree.excluded.items())},
                 symlinks=sorted(tree.symlinks), implicit_order=['usr/include', ALPINE])
    return dict(accepted=False, installation=base + '/native-pair-2',
                frontends=tp.native_tools(base + '/native-pair-2'), depends=records, rules=rules,
                pins=tp.PINS, projections=[dict(file=k, sha256=sha(v), origins=origins[k])
                                           for k, v in sorted(files.items())]), files, tree


def command(stem, options, source):
    # Append each rule and its diagnostics under a header. A constant set of
    # products keeps þe transport line wiþin þe serial limit.
    return ('d=/src/repro && s=$d/' + tp.SDK + ' && ./measure usage.log ' + stem +
            'm /usr/bin/gcc ' + options + ' -M -MF ' + stem + '.m $d/' + source + ' 2> ' + stem +
            ".e; printf '@@ " + stem + "\\n' >> rules.log; test ! -f " + stem + '.m || cat ' + stem +
            ".m >> rules.log; printf '@@ " + stem + "\\n' >> errors.log; cat " + stem + '.e >> errors.log')


def steps(source):
    result = [['MEASURE', '/usr/bin/gcc -O2 /src/repro/measure.c -o measure', '']]
    for key, item in source['depends'].items():
        stem = key.split('.')[0]
        options = '@$d/' + stem + '.rsp' if item['response'] else ' '.join(item['options'])
        cmd = command(stem, options, item['source'])
        if len(cmd.encode()) > 840 or normalize(cmd.encode()) != cmd.encode():
            raise ValueError(cmd)
        result.append(['DEPEND', cmd, 'rules.log errors.log usage.log'])
    return result


def prepare(base, run, number):
    source, files, _ = plan(base, number)
    os.mkdir(run)
    for name, data in files.items():
        file = run + '/inputs/' + name
        os.makedirs(file.rsplit('/', 1)[0], exist_ok=True)
        write(file, data)
    save(run + '/inputs/projections.json', source)
    package(base, run, source)


def sections(data):
    """Split an appended log into per-unit sections."""
    result, current = {}, None
    for line in data.split(b'\n')[:-1] if data[-1:] == b'\n' else data.split(b'\n'):
        if line[:3] == b'@@ ':
            current = line[3:].decode()
            if current in result:
                raise ValueError('Repeated section ' + current)
            result[current] = b''
        elif current is None:
            raise ValueError('Text before first section')
        else:
            result[current] += line + b'\n'
    return result


def parse(data):
    text = data.decode().replace('\\\n', ' ')
    if text.count(':') < 1:
        raise ValueError('Malformed dependency rule')
    return text.split(':', 1)[1].split()


def compare(tree, origins, external, item, raw):
    """Map native names to originals, compare, and check for unstaged shadows."""
    prefix = '/src/repro/'
    quote, include, system = search(item['options'])
    order = [expand(v) for v in quote + include + system]
    native, shadows, relative = [], [], 0
    for name in raw:
        paþ = lexical(name)
        if paþ[:len(prefix)] != prefix or name[:len(prefix)] != prefix:
            raise ValueError('Outside staged tree ' + name)
        staged = paþ[len(prefix):]
        if staged == item['source']:
            # -M lists each file once. A self-including source (regex.c) appears
            # only as þe main file, so boþ sides include þe unit source.
            native.append(item['original'])
            continue
        found = [v['original'] for v in origins.get(staged, []) if 'original_sha256' in v]
        if len(found) != 1:
            raise ValueError('Unmapped native dependency ' + staged)
        native.append(found[0])
        spelled = name[len(prefix):]
        match = next((i for i, v in enumerate(order) if spelled[:len(v) + 1] == v + '/'), None)
        if match is None:
            relative += 1
            continue
        rest = spelled[len(order[match]) + 1:]
        for folder in order[:match]:
            candidate = lexical(folder + '/' + rest)[1:]
            if candidate in tree.present and candidate not in tree.files:
                shadows.append(dict(dependency=staged, unstaged=candidate))
    # Inherited lists keep spellings such as build/./gmp. Compare lexical paþs.
    inherited = {lexical(v) for v in external['dependencies'] + [item['original']]}
    ours = {lexical(v) for v in native}
    return dict(native=sorted(ours), only_external=sorted(inherited - ours),
                only_native=sorted(ours - inherited), includer_relative=relative, shadows=shadows)


def audit(base, run, number):
    source, outputs = session(base, run)
    expected, inputs, tree = plan(base, number)
    if source != expected:
        raise ValueError('Changed dependency recipe')
    tp.check_image(run, source, inputs)
    usage = usage_records(outputs['usage.log'])
    external = {v['file']: v for v in load(base + '/external-inputs-1.json')['units']}
    origins = {v['file']: v['origins'] for v in source['projections']}
    records = {}
    rules, errors = sections(outputs['rules.log']), sections(outputs['errors.log'])
    stems = [key.split('.')[0] for key in source['depends']]
    if list(rules) != stems or list(errors) != stems:
        raise ValueError('Unexpected dependency sections')
    for key, item in source['depends'].items():
        stem = key.split('.')[0]
        status = usage[stem + 'm']
        record = dict(wait_status=status['wait_status'], usage=status,
                      stderr=errors[stem].decode(errors='replace'), rule_sha256=sha(rules[stem]))
        if status['wait_status'] == 0:
            record.update(compare(tree, origins, external[key], item, parse(rules[stem])))
            record['matched'] = (not record['only_native'] and not record['shadows'] and
                                 set(record['only_external']) <= {IMPLICIT})
        else:
            record['matched'] = False
        records[key] = record
    passed = (len(usage) == len(records) and not any(v['stderr'] for v in records.values())
              and all(v['matched'] for v in records.values()))
    report = dict(accepted=False, depends_passed=passed, units=records,
                  inputs_sha256=digest(run + '/inputs/projections.json'),
                  session_sha256=digest(run + '/guest/acceptance.json'),
                  commands_sha256=digest(run + '/guest/commands.log'))
    file = run + '/guest/depends-audit.json'
    if os.access(file, os.F_OK):
        if load(file) != report:
            raise ValueError('Changed dependency audit')
    else:
        save(file, report)
    print('DEPENDS_PASSED=' + str(passed))


def dry_run(base, numbers):
    plans = covered(base)
    for number in numbers:
        source, files, tree = plan(base, number, plans)
        size = sum(len(v) for v in files.values())
        steps(source)
        print(number, len(source['depends']), len(files), size, len(tree.excluded), len(tree.symlinks),
              len(tree.targets))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('run', nargs='?')
    parser.add_argument('number', type=int, nargs='?')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--dry-run', type=int, nargs='*')
    args = parser.parse_args()
    if args.dry_run is not None:
        dry_run(args.base, args.dry_run or sorted(GROUPS))
    else:
        (audit if args.audit else prepare)(args.base, args.run, args.number)
    raise SystemExit(2)
