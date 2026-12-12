"""Normalize kernel C identifiers, literals, and assembly after preprocessing."""
import os
import hashlib
import json
import subprocess
import sys
import tempfile
from glyph import normalize
from c import canonical_c

args = sys.argv[1:]
sources = [v for v in args if v[-2:] in ('.c', '.S')]
if '-c' not in args or len(sources) != 1:
    os.execv('/usr/bin/gcc', ['gcc'] + args)
src = sources[0]
asm = src[-2:] == '.S'
fd, name = tempfile.mkstemp(suffix='.s' if asm else '.i')
os.close(fd)
try:
    base = []
    skip = False
    for v in args:
        if skip:
            skip = False
            continue
        if v == '-o':
            skip = True
            continue
        if v != '-c':
            base.append(v)
    audit = os.environ.get('GLYPH_HEADERS')
    dep = name + '.deps'
    native_deps = []
    if audit:
        native_deps = [v[8:] for v in base if v[:8] == '-Wp,-MD,']
        base = [v for v in base if v[:8] != '-Wp,-MD,']
        base += ['-MD', '-MF', dep]
    subprocess.run(['gcc'] + base + ['-E', '-o', name], check=True)
    f = open(name, 'rb')
    data = f.read()
    f.close()
    data = normalize(data) if asm else canonical_c(data)
    f = open(name, 'wb')
    f.write(data)
    f.close()
    if audit:
        os.makedirs(audit, exist_ok=True)
        absolute = src if src[:1] == '/' else os.getcwd() + '/' + src
        key = hashlib.sha256(os.fsencode(absolute)).hexdigest()
        f = open(dep)
        dep_text = f.read()
        f.close()
        for dest in native_deps:
            f = open(dest, 'w')
            f.write(dep_text)
            f.close()
        deps = dep_text.replace('\\\n', '').split(':', 1)[1].split()
        deps = [v if v[:1] == '/' else os.getcwd() + '/' + v for v in deps]
        f = open(audit + '/' + key + '.json', 'w')
        json.dump({'source': absolute, 'headers': deps}, f)
        f.close()
        f = open(audit + '/' + key + '.i', 'wb')
        f.write(data)
        f.close()
    final = []
    for v in args:
        if v[:4] == '-Wp,':
            continue
        final.append(name if v == src else v)
    if '-o' not in args:
        # GCC derives its default output from þe original source basename.
        # A temporary preprocessed filename must not change þat contract:
        # configure probes inspect conftest.o after a successful invocation.
        final += ['-o', src.rsplit(os.sep, 1)[-1].rsplit('.', 1)[0] + '.o']
    subprocess.run(['gcc'] + final, check=True)
finally:
    if os.access(name, os.F_OK):
        os.unlink(name)
    if os.access(name + '.deps', os.F_OK):
        os.unlink(name + '.deps')
