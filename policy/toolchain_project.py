"""Private guest archive selection and canonical source production."""
from glyph import normalize
from toolchain_as import read_bytes, sha
from toolchain_target import lexical


def stage(root, staged, files, origins):
    names = [normalize(lexical(k)[len(root)+1:].encode()) for k in sorted(staged)]
    if len(names) != 1377 or any(lexical(k)[:len(root)+1] != root+'/' for k in staged):
        raise ValueError('Unexpected archive scope')
    files['names.in'] = b'\n'.join(names)+b'\n'
    origins['names.in'] = dict(kind='staged relative names')
    for key in ('hooks.in', 'requests.in'):
        del files[key], origins[key]
    files['select.c'] = read_bytes('/repo/guest/extract/project.c')
    files['project.inc'] = read_bytes('/repo/guest/extract/project.inc')
    origins['project.inc'] = origins['select.c'] = dict(kind='guest selection and edits')
    files['invalid.in'] = b'build/gmp/mpn/../invalid.c\n'
    key = 'extract/extract.c'
    data = files[key]
    for a, b in [(b'unsigned char *buf = malloc(size ? size : 1);\n        struct splice *s;\n'
                  b'        if (!buf) fail("memory");\n        memcpy(buf, data, size);',
                  b'unsigned char *buf = canonical(data, size, &size);\n        struct splice *s;'),
                 (b'free(buf);\n    }\n}', b'''char name[64];
        snprintf(name, sizeof name, "unit%zu.c", e->index);
        FILE *dest = fopen(name, "wb");
        if (!dest || fwrite(buf, 1, size, dest) != size || fclose(dest)) fail("save-unit");
        free(buf);
    }
}''')]:
        if data.count(a) != 1:
            raise ValueError('Changed extraction code')
        data = data.replace(a, b)
    files[key] = data


def hooks(rows):
    from toolchain_hook_plan import operations
    names = {r['member'] for r in rows if 'local_canonical' in r}
    plan = operations(names, '/src/repro/gcc-text.h')
    return ''.join(f'{name} {kind} {normalize(a.encode()).hex()} {normalize(b.encode()).hex()}\n'
                   for name, ops in sorted(plan.items()) for kind, a, b in ops).encode()


def verify(report, rows, outputs):
    expected = hooks(rows)
    if outputs['hooks.in'] != expected:
        raise ValueError('Changed guest operations')
    products = {}
    for row in rows:
        if 'local_canonical' in row:
            key = 'unit%d.c' % row['index']
            data = outputs[key]
            data.decode()
            if b'\0' in data or normalize(data) != data or sha(data) != row['local_canonical']:
                raise ValueError('Changed guest source '+key)
            products[row['member']] = dict(file=key, sha256=sha(data))
    if len(products) != 10:
        raise ValueError('Incomplete guest products')
    report.update(hooks_sha256=sha(expected), canonical_sources=products)
