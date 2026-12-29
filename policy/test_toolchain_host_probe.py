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
