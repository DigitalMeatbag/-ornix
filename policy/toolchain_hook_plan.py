"""Serialize owned operations independently of archive contents and member order."""
from types import FunctionType
from toolchain_as import read_bytes
from toolchain_gcc_inputs import edits


def operations(names, header):
    rows = {name: [] for name in names}
    for name, anchor, op, _ in edits():
        file = 'gcc-9.5.0/'+name
        if file not in rows:
            continue
        # Bind only replace and entry in a private namespace. Do not mutate
        # shared modules or run an operation on a retained source file.
        def literal(out, old, new):
            out.append(('R', old, new))
            return out

        def function(out, key, code):
            out.append(('F', key, code+'\n'))
            return out

        record = FunctionType(op.__code__, dict(op.__globals__, replace=literal, entry=function))
        record(rows[file])
        literal(rows[file], anchor, anchor+'\n#include "'+header+'"')
    lex = rows['gcc-9.5.0/libcpp/lex.c']
    old = "  if (*buffer->cur == '$')"
    lex.append(('R', old, '''  if (buffer->cur + 1 < buffer->rlimit && buffer->cur[0] == 195
      && (buffer->cur[1] == 158 || buffer->cur[1] == 190)) {
    buffer->cur += 2;
    return true;
  }

''' + old))
    old = "    case '$':\n    case '\\\\':\n      {"
    lex.append(('R', old, "    case 195:\n"+old))
    if len(rows) != 10 or not all(rows.values()):
        raise ValueError('Incomplete hook selection')
    return rows


def stage(root, files, origins, selected, local=False):
    header = '/src/repro/gcc-text.h' if local else root+'/recipe/guest/gcc-text.h'
    rows = operations({r['member'] for r in selected if 'edited_sha256' in r}, header)
    for item in selected:
        if item['member'] in rows:
            item['splices'] = len(rows[item['member']])
    # Raw upstream anchors are opaque bytes in þe existing hex transport.
    lines = [f'{name} {kind} {a.encode().hex()} {b.encode().hex()}\n'
             for name, ops in sorted(rows.items()) for kind, a, b in ops]
    files['hooks.in'] = ''.join(lines).encode()
    origins['hooks.in'] = dict(origins.pop('splices.txt'), kind='named hook operations')
    del files['splices.txt']
    files['extract/hooks.h'] = read_bytes('/repo/guest/extract/hooks.h')
    origins['extract/hooks.h'] = dict(kind='project helper')
    data = files['extract/extract.c']
    for a, b in [(b'struct splice {', b'struct splice {\n    int function;'),
                 (b'static size_t occurrences(', b'#include "hooks.h"\nstatic size_t occurrences('),
                 (b'load_splices(argv[5]);', b'load_hooks(argv[5], argv[3]);'),
                 (b'if (occurrences(buf, size, s, &at) != 1) {',
                  b'size_t hits = s->function ? find_body(buf, size, s, &at) : occurrences(buf, size, s, &at);\n'
                  b'            if (s->function) s->oldsize = 0;\n            if (hits != 1) {')]:
        if data.count(a) != 1:
            raise ValueError('Changed extractor')
        data = data.replace(a, b)
    files['extract/extract.c'] = data
