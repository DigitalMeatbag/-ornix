"""Check xgcc recipe extraction and exact retained map bindings."""
import asyncio
import os
import unittest
from unittest.mock import patch

import toolchain_driver as driver
import toolchain_driver_guest as guest
import toolchain_companions as companions


class DriverCommands(unittest.TestCase):
    def test_transport(self):
        commands = []
        runtime = {'/usr/lib/gcc/x86_64-pc-linux-musl/9.5.0/../../../' + file: ''
                   for file in ('libc.a', 'crt1.o', 'crti.o', 'crtn.o')}
        pkg = dict(sources=guest.SOURCES, resolved=runtime)

        async def check(label, cmd, *args):
            self.assertLess(len(cmd.encode()), 925)
            self.assertEqual(guest.normalize(cmd.encode()), cmd.encode())
            self.assertNotIn('\n', cmd)
            commands.append((label, cmd))
            return ('\n'.join(runtime) + '\nUNIT_OK\nSTEP_OK\n').encode()

        files = asyncio.run(guest.rebuild(pkg, check))
        objects = {k + '.o' for k in guest.UNITS}
        self.assertEqual(files, objects | guest.LOGS | guest.PRODUCTS | set(runtime))
        self.assertEqual(sum('g++ -std=gnu++98' in cmd for _, cmd in commands), 42)
        self.assertEqual(sum('gcc -std=gnu99' in cmd for _, cmd in commands), 36)
        self.assertEqual(commands[-1][0], 'TRANSPORT')
        self.assertRaises(ValueError, asyncio.run, guest.rebuild(dict(sources=[]), check))
        commands.clear()
        self.assertEqual(asyncio.run(guest.rebuild(dict(pkg, repeat=True), check)), files)
        self.assertEqual(sum('/usr/bin/gcc -std=' in cmd for _, cmd in commands), 78)
        self.assertFalse(any('/usr/bin/g++' in cmd for _, cmd in commands))
        self.assertIn('cmp xgcc /usr/bin/gcc', dict(commands)['VERSION'])

    def test_companion_transport(self):
        links = {k: ['d%03d.o' % i for i in range(78)] for k in companions.TOOLS}
        pkg = dict(companions=links, resolved={})
        commands = []

        async def check(label, cmd, *args):
            self.assertLess(len(cmd.encode()), 925)
            self.assertEqual(guest.normalize(cmd.encode()), cmd.encode())
            self.assertNotIn('\n', cmd)
            commands.append(label)
            return b'prompt# FOUND g++\nFOUND cpp\nFOUND collect2\nFOUND e000.o\n'

        files = asyncio.run(companions.rebuild(pkg, check))
        self.assertEqual(files, companions.LOGS | set(companions.TOOLS) | {'e000.o'})
        self.assertEqual(commands[1:19], companions.EXTRA)
        links['cpp'].append('unknown.o')
        self.assertRaises(ValueError, list, companions.commands(links))


class Recipes(unittest.TestCase):
    def test_libiberty(self):
        line = 'pyþon3 /r/recipe/policy/cc.py -c -I. /r/input/gcc-9.5.0/libiberty/foo.c -o foo.o'
        lines = [line, 'checking ... ' + line, line.replace('foo.o', 'pic/foo.o')]
        indexed = driver.recipes('\n'.join(lines), '/r')
        self.assertEqual(list(indexed), [('libiberty', 'foo.o')])
        (src, command), = indexed['libiberty', 'foo.o'].values()
        self.assertEqual(driver.source_command(command, src, 'foo.o', 'cc.py'), ['-I.'])
        indexed = driver.recipes(line + '\n' + line.replace('-I.', '-DALT'), '/r')
        self.assertEqual(len(indexed['libiberty', 'foo.o']), 2)
        self.assertRaises(ValueError, driver.recipe, '/r', indexed, 'libiberty', 'foo.o')
        self.assertRaises(ValueError, driver.recipe, '/r', indexed, 'libiberty', 'missing.o')

    def test_generated_and_library(self):
        prefix = 'pyþon3 /r/recipe/policy/toolchain_view_cxx.py -c -o options.o '
        indexed = driver.recipes(prefix + 'options.c\n' + prefix + '/r/input/gcc-9.5.0/libcpp/options.c', '/r')
        self.assertEqual(set(indexed), {('gcc', 'options.o'), ('libcpp', 'options.o')})
        self.assertEqual(driver.recipe('/r', indexed, 'gcc', 'options.o')[4], '/r/build/gcc/options.c')


BASE = os.environ.get('GLYPH_AS_FIXTURES')


@unittest.skipUnless(BASE, 'Needs retained driver evidence')
class Retained(unittest.TestCase):
    def test_companions(self):
        seed = BASE + '/seed-23'
        driver_plan = driver.inventory(seed)
        plan = driver.companion_plan(seed, driver_plan)
        self.assertFalse(plan['accepted'])
        self.assertEqual([obj for _, obj in plan['units'][:2]], ['cp/g++spec.o', 'c-family/cppspec.o'])
        self.assertEqual(len(plan['units']), 18)
        self.assertEqual(plan['links']['g++'][3], 'e000.o')
        self.assertEqual(plan['links']['cpp'][3], 'e001.o')
        self.assertEqual(len(plan['links']['collect2']), 75)
        lookup = {'d%03d.o' % i: unit for i, unit in enumerate(driver_plan['units'])}
        lookup.update({'e%03d.o' % i: unit for i, unit in enumerate(plan['units'])})
        for name, files in plan['links'].items():
            self.assertEqual([lookup[file] for file in files], plan['maps'][name]['units'])
        self.assertRaises(ValueError, driver.companion_plan, seed, dict(driver_plan, relink_sha256=''))
        self.assertRaises(ValueError, driver.inventory, seed, 'cc1')

    def test_seed(self):
        seed = BASE + '/seed-23'
        plan = driver.inventory(seed)
        self.assertFalse(plan['accepted'])
        self.assertEqual(len(plan['units']), 78)
        self.assertEqual(len(plan['external_members']), 248)
        original = driver.read
        for suffix in ('.map', '.trace'):
            def altered(file):
                return original(file) + (b' ' if file[-len(suffix):] == suffix else b'')

            mock = patch.object(driver, 'read', altered)
            mock.start()
            try:
                self.assertRaises(ValueError, driver.inventory, seed)
            finally:
                mock.stop()
