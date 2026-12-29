"""Require direct, ordered C++ probe evidence."""
import unittest
from toolchain_autohost import steps
import toolchain_host_maps as maps


class Maps(unittest.TestCase):
    def test_trace(self):
        lines = ['  ac_fn_cxx_check_header_preproc "$LINENO" "x" "ac_cv_header_x"',
                 '', '', '#define HAVE_X 1']
        log = ['configure:1: checking for x',
               'configure:1: pyþon3 /root/recipe/policy/toolchain_view_cxx.py -E  conftest.cpp',
               'configure:1: $? = 0', 'configure:1: result: yes', "ac_cv_header_x='yes'"]
        self.assertEqual(maps.trace('/root', lines, log, 1, 'x'), 'HAVE_X')
        for bad in (log[:-1], log * 2, log[:2] + ['error'] + log[2:], log[:1] + log[2:]):
            self.assertRaises(ValueError, maps.trace, '/root', lines, bad, 1, 'x')

    def test_order(self):
        data = b'A 9\nB 7\n?C\n\n#undef A\n'
        self.assertEqual(maps.omit(data, ['A', 'B']), b'?A\n?B\n?C\n\n#undef A\n')
        self.assertRaises(ValueError, maps.omit, data, ['B', 'A'])
        self.assertRaises(ValueError, maps.omit, data, ['A', 'D'])
        rows = steps(260)
        self.assertEqual([v[0] for v in rows if v[0][:3] == 'MAP'], ['MAPCPP', 'MAPOBJ'] * 3)
        self.assertEqual([v[2].split()[0] for v in rows if v[0] in ('MAPOBJ', 'ASUNIT')],
                         ['test%d.o' % i for i in range(14)])
        self.assertFalse(any(v[0][:3] == 'MAP' for v in steps(256)))

    def test_origin(self):
        direct = '/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/../../../../include/c++/9.5.0/unordered_map'
        source = '/src/repro/map0.cpp'
        predef = '/usr/include/stdc-predef.h'
        deps = ('test0.o: %s %s %s\n' % (source, predef, direct)).encode()
        unit = ('# 1 "%s"\n# 1 "%s"\n\n\n\n\n# 1 "%s" 1 3\nint map0;\n' % (source, predef, direct)).encode()
        self.assertEqual(maps.origins(0, 'unordered_map', deps, unit), [predef, direct])
        for bad in (deps + b' /tmp/x', deps.replace(b'9.5.0', b'9.4.0'), deps.replace(b'test0', b'test1')):
            self.assertRaises(ValueError, maps.origins, 0, 'unordered_map', bad, unit)
        self.assertRaises(ValueError, maps.origins, 0, 'unordered_map', deps, unit.replace(b'1 3', b'2 3'))

    def test_retained(self):
        import os
        from toolchain_as import read_bytes, load
        base = os.environ.get('GLYPH_AS_FIXTURES')
        if not base:
            self.skipTest('Needs retained C++ outputs')
        run = base + '/autohost-260-117'
        info = load(run + '/inputs/projections.json')['autohost']['probe']
        files = {n: read_bytes(run + '/guest/artifacts/' + n)
                 for _, _, products in maps.steps() for n in products.split()}
        self.assertEqual(list(maps.audit(info, files)), info['maps'])
        for key, bad in [('map2.log', b''), ('map0.log', b'error'), ('test0.o', files['test1.o'])]:
            self.assertRaises(ValueError, maps.audit, info, dict(files, **{key: bad}))
