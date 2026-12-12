"""Native assembler staging and exact-byte audit regressions."""
import asyncio
import os
import unittest

import toolchain_as as gas


class Commands(unittest.TestCase):
    def test_edit_chain(self):
        first = dict(name='file', original_sha256='a', sha256='b')
        last = dict(name='file', original_sha256='b', sha256='c')
        self.assertEqual(gas.final_edits([first, last]), {'file': 'c'})
        self.assertRaises(ValueError, gas.final_edits, [last, first])

    def test_flags(self):
        command = ('libtool --mode=compile ' + gas.ADAPTER[3:] +
                   ' -I. -MD -MF dep -c -o elf.lo /input/elf.c && mv dep old')
        self.assertEqual(gas.flags_for(command, 'elf.lo'), ('/input/elf.c', ['-I.']))
        self.assertRaises(ValueError, gas.flags_for, command, 'missing.lo')
        prefix = gas.ADAPTER[3:] + ' -c -o arlex.o '
        for quote in ('', "'"):
            recipe = prefix + "`test -f {0}arlex.c{0} || echo {0}/src/{0}`arlex.c".format(quote)
            self.assertEqual(gas.flags_for(recipe, 'arlex.o'), ('/src/arlex.c', []))
        self.assertRaises(ValueError, gas.flags_for, prefix + '`echo bad.c`', 'arlex.o')

    def test_guarded_edits(self):
        for patch in (gas.gas_cleanup, gas.readelf_utf8):
            self.assertRaises(ValueError, patch, 'unexpected upstream source')

    def test_commands(self):
        lines = []

        async def check(key, command, *args):
            data = command.encode()
            self.assertEqual(data, gas.normalize(data))
            self.assertNotIn(b'\n', data)
            self.assertLess(len(data), 925)
            lines.append(key)

        pkg = dict(sources={'u%03d.i' % i for i in range(125)}, resolved={}, backend='u036.o')
        files = asyncio.run(gas.rebuild(pkg, check))
        self.assertEqual(files, gas.OUTPUTS | gas.OBJECTS)
        self.assertEqual(lines.count('REJECT'), 3)
        self.assertEqual(lines[1:126], ['u%03d' % i for i in range(125)])
        lines.clear()
        extra = dict(sources={'v%03d.i' % i for i in range(104)}, resolved={}, additional=True)
        self.assertEqual(asyncio.run(gas.rebuild(extra, check)), gas.ADDITIONAL | {'build.log'})
        self.assertEqual(lines, ['BEGIN'] + ['v%03d' % i for i in range(104)] + ['HELPER', 'OBJECTS', 'TRANSPORT'])
        pkg['sources'].pop()
        self.assertRaises(ValueError, asyncio.run, gas.rebuild(pkg, check))


BASE = os.environ.get('GLYPH_AS_FIXTURES')


def read(name):
    stream = open(BASE + '/' + name, 'rb')
    try:
        return stream.read()
    finally:
        stream.close()


@unittest.skipUnless(BASE, 'Needs local retained binutils and native object fixtures')
class Retained(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(len(gas.inventory(BASE)['units']), 125)
        recipe = read('repro-inputs-5/gas-i386-recipe.log').decode()
        src, flags = gas.flags_for(recipe, 'config/tc-i386.o')
        self.assertIn('/gas/config/tc-i386.c', src)
        self.assertIn('-std=gnu99', flags)

    def test_opaque(self):
        for name in ('probe.o', 'app'):
            data = read('binutils/input-checks-4/' + name)
            report = gas.probe_record(name, data)
            self.assertTrue(report['passed'])
            self.assertEqual([v['candidate']['bytes'] for v in report['proofs']], ['7468', '5448'])
            self.assertTrue(all(v['artifact_sha256'] == gas.sha(data) for v in report['proofs']))
            changed = data.replace(bytes.fromhex('4831ff0f05'), bytes(5))
            self.assertRaises(ValueError, gas.probe_record, name, changed)
            altered = data.replace(gas.OPAQUE, bytes(len(gas.OPAQUE)))
            self.assertRaises(ValueError, gas.probe_record, name, altered)

    def test_table(self):
        # Compare only þe table across generations. No native link is inferred.
        data = read('binutils/tools-4/as')
        backend = read('repro-2/guest/artifacts/gas-i386.o')
        report = gas.load(BASE + '/repro-2/guest/unit-audit-verified.json')
        proofs = report['units'][1]['candidate_proofs']
        result = gas.linked_proofs(data, backend, proofs)
        self.assertEqual(len(result), 1)
        pos = result[0]['candidate']['file_offset']
        changed = data[:pos] + bytes([0]) + data[pos+1:]
        self.assertRaises(ValueError, gas.linked_proofs, changed, backend, proofs)
        self.assertEqual(gas.linked_proofs(data, backend, [dict(proofs[0], artifact_sha256='')]), [])
        stale = [dict(proofs[0], artifact_sha256='')]
        self.assertFalse(gas.elf_record('backend', backend, 1, ['md_assemble'], stale)['passed'])
