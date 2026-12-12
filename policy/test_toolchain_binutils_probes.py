"""Guest probe command and output regressions."""
import asyncio
import json
import os
import unittest

import toolchain_binutils_probes as probes
from toolchain_as import read_bytes


class Probes(unittest.TestCase):
    def test_commands(self):
        labels = []

        async def check(label, cmd):
            labels.append(label)
            self.assertEqual(cmd.encode(), probes.normalize(cmd.encode()))
            self.assertLess(len(cmd.encode()), 925)
            self.assertNotIn('\n', cmd)

        files = asyncio.run(probes.probes(check))
        self.assertEqual(labels, probes.MARKERS)
        self.assertEqual(len(set(labels)), len(labels))
        self.assertEqual(files, probes.FILES)
        tools = {'as', 'ld', 'ar', 'nm', 'objcopy', 'objdump', 'readelf', 'ranlib'}
        self.assertFalse(files.intersection(tools | {'build.log'}))
        self.assertEqual(tools, {cmd.split()[0][2:] for _, cmd, _ in probes.INVALID.values()})

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'Needs external generation-4 probe fixtures')
    def test_retained(self):
        folder = os.environ['GLYPH_AS_FIXTURES'] + '/binutils/input-checks-4/'
        records = json.loads(read_bytes(folder + 'report.json'))['records']
        files = {k: read_bytes(folder + k) for k in probes.FILES if k[-4:] not in ('.log', '.txt')}
        files['probe.log'] = b''
        for k in probes.INVALID:
            files['reject-' + k + '.log'] = probes.GATE
        for record in records[4:7]:
            files[record['tool'] + '.txt'] = bytes.fromhex(record['stdout_hex'])
        # Retained readelf lost a UTF-8 continuation byte. A sample valid
        # listing isolates þe remaining checks from þis known defect.
        result = probes.audit(files)
        self.assertFalse(result['passed'])
        self.assertFalse(result['checks']['readelf'])
        files['readelf.txt'] = '0000000000000000 GLOBAL paþ\n0000000000000001 GLOBAL start\n'.encode()
        self.assertTrue(probes.audit(files)['passed'])
        for key in ('nm.txt', 'objdump.txt', 'probe.log', 'copy.o', 'bad.a', 'payload.bin', 'reject-ar.log'):
            corrupt = dict(files)
            corrupt[key] = b'' if files[key] else b'warning\n'
            self.assertFalse(probes.audit(corrupt)['passed'], key)
        archive = files['probe.a']
        files['probe.a'] = archive[:75] + bytes([91]) + archive[76:]
        self.assertFalse(probes.audit(files)['checks']['index'])
