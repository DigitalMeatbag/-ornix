"""Native reference partitions and private configuration controls."""
import os
import tempfile
import unittest

from toolchain_autohost import steps
from toolchain_config_consumers import combined
from toolchain_cxxconfig import steps as sdk_steps
from toolchain_depends import GROUPS, REPEAT_GROUP
from toolchain_discovered import group_of
from toolchain_extract import link_requests
from toolchain_host_finish import DECL
from toolchain_link_inputs import reference, selection
from toolchain_preprocess import REPEATS
from toolchain_reference import read

BASE = os.environ.get('GLYPH_AS_FIXTURES')


class NativeReference(unittest.TestCase):
    def test_partition(self):
        self.assertNotIn(REPEAT_GROUP, GROUPS)
        self.assertEqual({group_of(n) for n in REPEATS}, {REPEAT_GROUP})
        self.assertEqual(len(set().union(*REPEATS.values())), 23)

    def test_bad_selection(self):
        self.assertRaisesRegex(ValueError, 'Unknown native', reference, '', {}, 'mixed')
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        file = folder.name+'/index'
        stream = open(file, 'wb')
        stream.write(b'{}')
        stream.close()
        self.assertRaisesRegex(ValueError, 'index', read, file, '0'*64)

    def test_ordered(self):
        rows = steps(285)
        commands = [cmd for _, cmd, _ in rows]
        self.assertEqual(len(rows), len(steps(268))+7)
        pos, = [i for i, row in enumerate(rows) if row[0] == 'DRAFT']
        for n in DECL:
            build, = [i for i, cmd in enumerate(commands) if f'./ordered {n} ' in cmd]
            reject, = [i for i, cmd in enumerate(commands) if f'test ! -e e{n}.o;' in cmd]
            self.assertTrue(pos < build < reject)
            pos = reject
        self.assertEqual(rows[pos+1][0], 'DECIDE')
        self.assertEqual([k for k, _, _ in sdk_steps(284)][:3], ['FEATURES', 'FLINK', 'FRUN'])

    def test_hooks(self):
        from toolchain_hook_plan import operations
        names = ['gcc/c-family/c-opts.c', 'gcc/c-family/c-pch.c', 'gcc/cp/mangle.c',
                 'gcc/final.c', 'gcc/pretty-print.c', 'gcc/varasm.c', 'libcpp/files.c',
                 'libcpp/lex.c', 'libcpp/symtab.c', 'libiberty/argv.c']
        names = ['gcc-9.5.0/'+name for name in names]
        hooks = operations(names, '/recipe/guest/gcc-text.h')
        self.assertEqual(hooks, operations(reversed(names), '/recipe/guest/gcc-text.h'))
        self.assertEqual(sum(map(len, hooks.values())), 29)
        self.assertEqual(sum(k == 'F' for rows in hooks.values() for k, _, _ in rows), 6)
        self.assertRaises(ValueError, operations, names[:-1], 'unused')

    def test_enum_controls(self):
        from toolchain_enum_proof import names, verify
        self.assertRaises(ValueError, names, b'const char *const unspec_strings[] = {\n  "a"\n};')
        self.assertRaises(ValueError, verify, b'changed', b'unknown', [], [])

    @unittest.skipUnless(BASE and os.access(BASE+'/native-cc1-link-137/map/cc1.map', os.F_OK),
                         'native C reference')
    def test_enum_placement(self):
        from toolchain_as import read_bytes
        from toolchain_enum_proof import names, verify
        from toolchain_proof import archive_member, parse_map
        folder = BASE+'/native-cc1-link-137/'
        data = read_bytes(folder+'guest/artifacts/cc1')
        obj = archive_member(read_bytes(folder+'guest/artifacts/libbackend.a'), 'f211.o')
        rows = parse_map(read_bytes(folder+'map/cc1.map').decode())
        values = names(read_bytes(BASE+'/machine-214-76/guest/artifacts/insn-enums.c'))
        self.assertRaises(ValueError, verify, data, obj, rows, values[::-1])
        result = verify(data, obj, rows, values)
        self.assertEqual(result['target'], 'UNSPEC_EXP2')
        self.assertEqual(result['slots'], 217)

    def test_static_controls(self):
        from toolchain_link_controls import steps as controls, LINKS, REJECT
        rows = controls()
        self.assertEqual(len([k for k, _, _ in rows if k == 'EXECUTE']), len(LINKS))
        self.assertEqual(len([k for k, _, _ in rows if k == 'DENY']), len(REJECT)+1)
        for k, cmd, _ in rows:
            if k == 'DENY':
                self.assertIn('test ! -e denied', cmd)
            self.assertLess(len(cmd), 840)

    def test_mpn(self):
        files = {f'/build/gmp/mpn/a{i}.c': {'configure_link': 'unused'} for i in range(101)}
        rows = [dict(staged=[k], tag='gmp') for k in files]
        self.assertEqual(link_requests('', files, rows).splitlines()[-1], b'@a100.c')
        self.assertRaises(ValueError, link_requests, '', files, rows[:-1])
        self.assertRaises(ValueError, link_requests, '/wrong', files, rows)

    @unittest.skipUnless(BASE and os.access(BASE+'/reference-78.json', os.F_OK), 'retained reference')
    def test_reference(self):
        union = set()
        for tool in ('cc1', 'cc1plus'):
            a, b = selection(BASE, tool), selection(BASE, tool)
            reference(BASE, a, 'first')
            reference(BASE, b, 'last')
            for k, row in a['members'].items():
                union.add(row['projection'])
                self.assertEqual(row['sha256'], b['members'][k]['sha256'])
            self.assertNotEqual(a, b)
        self.assertEqual(len(union), 904)
        self.assertFalse({'f043.ii', 'f044.ii'} & union)

    @unittest.skipUnless(BASE and os.access(BASE+'/continuation-77.json', os.F_OK), 'retained headers')
    def test_consumers(self):
        units = set()
        for n, batch in enumerate([120, 124, 31, 56], 279):
            source, _ = combined(BASE, n, batch)
            for key, used in source['consumption']['used'].items():
                self.assertTrue({'gmp.h', 'auto-host.h', 'c++config.h'} <= set(used))
                units.add(key)
        self.assertEqual(len(units), 13)

    @unittest.skipUnless(BASE and os.access(BASE+'/autohost-285-144/guest/autohost-audit.json', os.F_OK),
                         'ordered configuration')
    def test_generation(self):
        from toolchain_config_consumers import measured, LIMB
        source, files = measured(BASE)
        prior, old = combined(BASE, 281, 31)
        self.assertEqual([k for k in files if files[k] != old[k]], [LIMB])
        self.assertEqual(source['preprocess'], prior['preprocess'])
        self.assertIn(b'#define __GMP_CC "/usr/bin/gcc"', files[LIMB])
