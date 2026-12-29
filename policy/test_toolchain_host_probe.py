"""Positive native include and ABI evidence must be complete."""
import unittest
from unittest.mock import patch
import toolchain_host_probe as probe
from toolchain_autohost import steps


class HostProbe(unittest.TestCase):
    def test_partial(self):
        keys = list(probe.INCLUDES) + list(probe.SIZES)
        rows = [(name + ' 999').encode() for name in keys + keys[:6]]
        rows += [b'KEEP 1'] * 212
        data = b'\n'.join(rows) + b'\n\n#undef TEST\n'
        partial, measured = probe.omit(data)
        self.assertEqual(measured, keys + keys[:6])
        self.assertNotIn(b'999', partial)
        self.assertEqual(partial.count(b'KEEP 1'), 212)
        self.assertRaises(ValueError, probe.omit, data.replace(rows[7], b'KEEP 1'))
        self.assertEqual(steps(251)[-1][1], './autohost < answers.in > auto-host.h 2> generate.log')
        self.assertIn('/src/repro/answers.in', steps(164)[-1][1])

    def test_dependencies(self):
        files = ['/src/repro/probe.c', '/src/repro/probes.h'] + [
            '/usr/include/' + name for name in probe.INCLUDES.values()]
        data = ('probe: ' + ' \\\n '.join(files)).encode()
        self.assertEqual(probe.dependencies(data), sorted(files))
        for bad in (data.replace(b'probe:', b'wrong:'), data.replace(b'/limits.h', b'/unknown.h'),
                    data + b' /usr/include/../shadow.h', data + b' /tmp/limits.h', data + b' /src/repro/probe.c'):
            self.assertRaises(ValueError, probe.dependencies, bad)

    @patch.object(probe, 'elf_record', return_value=dict(passed=True))
    @patch.object(probe, 'dependencies', return_value=[])
    def test_diagnostics(self, deps, elf):
        info = dict(answers=probe.sha(b'answers'))
        files = {'probe': b'', 'answers.in': b'answers', 'probe.d': b'', 'probe.log': b'', 'invalid.log': b''}
        self.assertEqual(probe.audit(info, files)['answers'], info['answers'])
        for key in ('probe.log', 'invalid.log', 'answers.in'):
            self.assertRaises(ValueError, probe.audit, info, {**files, key: b'changed'})
        elf.return_value = dict(passed=False)
        self.assertRaises(ValueError, probe.audit, info, files)

    def test_extended(self):
        import toolchain_host_declarations as decl
        self.assertEqual(len(decl.DECLARED), 52)
        self.assertEqual(len(decl.CHECKS), 66)
        data = probe.declarations(True)
        for name in decl.DECLARED:
            self.assertIn(('sizeof(&' + name + ')').encode(), data)
        self.assertIn(b'__builtin_types_compatible_p(int64_t, long)', data)
        self.assertIn('-D_GNU_SOURCE -fno-builtin ', steps(252)[0][1])
        self.assertNotIn('-D_GNU_SOURCE', steps(251)[0][1])
        self.assertEqual(decl.program(b'count != 38', 104), b'count != 104')
        self.assertRaises(ValueError, decl.program, b'count != 38', 103)
        self.assertRaises(ValueError, decl.program, b'wrong', 104)

    def test_extended_inputs(self):
        import toolchain_host_declarations as decl
        keys = list(probe.INCLUDES) + list(probe.SIZES) + list(decl.CHECKS)
        rows = [(name + ' 999').encode() for name in keys + keys[:6]]
        data = b'\n'.join(rows + [b'KEEP 1'] * 146) + b'\n\n#undef TEST\n'
        partial, measured = probe.omit(data, True)
        self.assertEqual(len(measured), 104)
        self.assertNotIn(b'999', partial)
        self.assertRaises(ValueError, probe.prepare, {'answers.in': data}, True)
        self.assertRaises(ValueError, probe.omit, data.replace(b'HAVE_DECL_ERRNO', b'UNKNOWN'), True)

    def test_link_plan(self):
        links = probe.links
        self.assertEqual(len(set(links.KEYS)), 32)
        commands = steps(253)
        self.assertEqual(commands[:2], links.steps())
        self.assertTrue(all('./bindings' not in row[1] for row in commands))
        self.assertEqual(commands[2:], steps(252))
        for name in links.FUNCTIONS:
            self.assertIn(('(fn)&' + name + ',').encode(), links.source())
        self.assertNotIn('HAVE_WORKING_FORK', links.KEYS)
        self.assertNotIn('HAVE_ICONV', links.KEYS)

    @patch.object(probe.links, 'relocations')
    def test_slots(self, reloc):
        links = probe.links
        size = 8 * len(links.FUNCTIONS)
        obj = unittest.mock.Mock()
        obj.payload.return_value = bytes(size)
        table = dict(size=size, section=2, value=16)
        rows = [dict(offset=16 + i*8, type=1, addend=0, symbol=dict(name=name, section=0))
                for i, name in enumerate(links.FUNCTIONS)]
        reloc.return_value = rows
        self.assertEqual(links.slots(obj, table)[0], 'times')
        for bad in (rows[:-1], rows + rows[:1], [dict(rows[0], type=2)] + rows[1:],
                    [dict(rows[0], addend=1)] + rows[1:], [dict(rows[1], offset=16)] + rows[1:]):
            reloc.return_value = bad
            self.assertRaises(ValueError, links.slots, obj, table)

    def test_retained_probe(self):
        self.assertEqual(steps(254)[2:4], probe.links.retain_object())
        self.assertEqual(steps(254)[4:], steps(253)[3:])
        self.assertIn('-c /src/repro/probe.c -o probe.o', steps(254)[2][1])
        self.assertIn('probe.o -o probe', steps(254)[3][1])

    def test_runtime(self):
        import toolchain_host_runtime as runtime
        answers = [name.encode() + b' 999' for name in runtime.NAMES]
        template = b'\n\n#define KEEP 1\n'
        original = b'\n'.join(answers) + template
        data = runtime.omit(original)
        self.assertEqual(data, b'\n'.join(b'!' + k.encode() for k in runtime.NAMES) + template)
        for bad in (answers[:-1], answers[::-1], answers + answers[:1]):
            self.assertRaises(ValueError, runtime.omit, b'\n'.join(bad) + template)
        self.assertEqual(steps(255)[2:5], runtime.steps())
        self.assertIn('< partial.in', steps(255)[-4][1])
        self.assertIn('< /src/repro/partial.in', steps(254)[-4][1])

    def test_runtime_evidence(self):
        import toolchain_host_runtime as runtime
        elf = patch.object(runtime, 'elf_record', return_value=dict(passed=True))
        mock = elf.start()
        self.addCleanup(elf.stop)
        info = dict(partial=probe.sha(b'partial'), runtime=runtime.NAMES)
        files = {'runtime': b'', 'partial.in': b'partial', 'runtime.log': b'', 'rejected.log': b''}
        self.assertEqual(runtime.audit(info, files)['answers'], runtime.NAMES)
        for key in ('runtime.log', 'rejected.log', 'partial.in'):
            self.assertRaises(ValueError, runtime.audit, info, {**files, key: b'changed'})
        mock.return_value = dict(passed=False)
        self.assertRaises(ValueError, runtime.audit, info, files)
