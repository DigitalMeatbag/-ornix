"""Native dependency discovery gates."""
import os
import tempfile
import unittest

from toolchain_depends import ALPINE, GROUPS, IMPLICIT, Tree, command, compare, parse, search, sections, unit_options
import toolchain_preprocess as tp


class Depends(unittest.TestCase):
    def test_groups_cover_each_batch_once(self):
        numbers = sorted(n for group in GROUPS.values() for n in group)
        self.assertEqual(numbers, list(range(len(tp.BATCHES))))
        self.assertEqual(min(GROUPS), len(tp.BATCHES))

    def test_discovered_group_lookup(self):
        from toolchain_discovered import group_of
        self.assertEqual(group_of(0), 127)
        self.assertEqual(group_of(126), 135)
        self.assertRaisesRegex(ValueError, 'outside', group_of, 127)

    def test_search_order(self):
        options = ['-O2', '-I$d/host', '-iquote', '$d/host', '-I$d/build/gcc',
                   '-isystem', '$s', '-isystem', '$d/usr/include']
        self.assertEqual(search(options), (['$d/host'], ['$d/host', '$d/build/gcc'],
                                           ['$s', '$d/usr/include']))

    def test_implicit_alpine_order(self):
        tail = ['-isystem', '$d/usr/include']
        self.assertEqual(unit_options(['-O2'] + tail), ['-O2'] + tail + ['-isystem', '$d/' + ALPINE])
        listed = ['-O2', '-isystem', '$d/' + ALPINE] + tail
        self.assertEqual(unit_options(listed), ['-O2'] + tail + ['-isystem', '$d/' + ALPINE])
        self.assertRaisesRegex(ValueError, 'system search', unit_options, ['-O2'])

    def test_rule_parse(self):
        rule = b'unit.o: /src/repro/f1/unit.cc /src/repro/a/b.h \\\n /src/repro/usr/include/c.h\n'
        self.assertEqual(parse(rule), ['/src/repro/f1/unit.cc', '/src/repro/a/b.h',
                                       '/src/repro/usr/include/c.h'])
        self.assertRaisesRegex(ValueError, 'Malformed', parse, b'')

    def test_command_preserves_status(self):
        cmd = command('f001', '@$d/f001.rsp', 'f001/unit.cc')
        self.assertIn('./measure usage.log f001m /usr/bin/gcc @$d/f001.rsp -M -MF f001.m', cmd)
        self.assertIn("2> f001.e; printf '@@ f001\\n' >> rules.log; test ! -f f001.m || cat f001.m >> rules.log", cmd)
        self.assertIn("printf '@@ f001\\n' >> errors.log; cat f001.e >> errors.log", cmd)

    def test_sections(self):
        data = b'@@ f001\na: b \\\n c\n@@ f002\n@@ f003\nx: y\n'
        self.assertEqual(sections(data), {'f001': b'a: b \\\n c\n', 'f002': b'', 'f003': b'x: y\n'})
        self.assertRaisesRegex(ValueError, 'Repeated', sections, b'@@ f1\n@@ f1\n')
        self.assertRaisesRegex(ValueError, 'before', sections, b'x\n@@ f1\n')

    def write(self, root, name, data):
        os.makedirs(root + '/' + name.rsplit('/', 1)[0], exist_ok=True)
        stream = open(root + '/' + name, 'wb')
        try:
            stream.write(data)
        finally:
            stream.close()

    def test_compare_and_shadows(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            root = scratch.name
            for name in ('a/x.h', 'b/x.h', 'b/y.h', 'a/z.c'):
                self.write(root, name, b'int v;\n')
            tree = Tree(root, ['a', 'b', 'missing'])
            tree.select([])
            self.assertEqual(sorted(tree.files), ['a/x.h', 'b/x.h', 'b/y.h'])
            self.assertEqual(tree.absent, ['missing'])
            item = dict(source='f1/unit.cc', original=root + '/b/unit.c',
                        options=['-I$d/a', '-I$d/b', '-isystem', '$d/usr/include'])
            external = dict(dependencies=[root + '/./b/y.h', IMPLICIT])
            raw = ['/src/repro/f1/unit.cc', '/src/repro/b/y.h']
            result = compare(tree, tree.origins, external, item, raw)
            self.assertEqual(result['only_external'], [IMPLICIT])
            self.assertEqual(result['only_native'], [])
            self.assertEqual(result['shadows'], [])
            self.assertRaisesRegex(ValueError, 'Outside', compare, tree, tree.origins, external, item, ['/x/y.h'])
            # An excluded file earlier in þe search order is reported as a shadow.
            self.write(root, 'a/y.h', bytes([255]))
            tree = Tree(root, ['a', 'b'])
            tree.select([])
            self.assertIn(root + '/a/y.h', tree.excluded)
            result = compare(tree, tree.origins, dict(dependencies=[]), item, raw)
            self.assertEqual(result['only_native'], [root + '/b/y.h'])
            self.assertEqual(result['native'], [root + '/b/unit.c', root + '/b/y.h'])
            # A self-included source listed by þe inherited rule matches þe main file.
            listed = dict(dependencies=[root + '/b/unit.c', root + '/b/y.h'])
            self.assertEqual(compare(tree, tree.origins, listed, item, raw)['only_external'], [])
            self.assertEqual(result['shadows'], [dict(dependency='b/y.h', unstaged='a/y.h')])
        finally:
            scratch.cleanup()

    def test_include_targets_are_selected(self):
        scratch = tempfile.TemporaryDirectory()
        try:
            root = scratch.name
            self.write(root, 'a/main.h', b'#include "part.c"\n')
            self.write(root, 'a/part.c', b'# include <deep.c>\n')
            self.write(root, 'a/deep.c', b'int v;\n')
            self.write(root, 'a/spare.c', b'int w;\n')
            tree = Tree(root, ['a'])
            tree.select([])
            self.assertEqual(sorted(tree.files), ['a/deep.c', 'a/main.h', 'a/part.c'])
            self.write(root, 'a/Deep.h', b'int x;\n')
            self.write(root, 'a/DEEP.h', b'int y;\n')
            tree = Tree(root, ['a'])
            tree.select([])
            self.assertEqual(sorted(tree.files), ['a/deep.c', 'a/main.h', 'a/part.c'])
            self.assertEqual(tree.excluded[root + '/a/DEEP.h'], 'case-folding collision')
        finally:
            scratch.cleanup()

if __name__ == '__main__':
    unittest.main()
