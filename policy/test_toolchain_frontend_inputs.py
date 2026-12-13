"""Frontend input resolution, projection and representative probe regressions."""
import asyncio
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest

import toolchain_frontend_batches as batches
import toolchain_frontend_guest as guest
import toolchain_frontend_inputs as inputs
import toolchain_frontend_projections as projections
from toolchain_repro import project


ROOT = '/w'
BASE = '/out/toolchain/vb2'


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Transcript(unittest.TestCase):
    def test_crlf_continuation(self):
        log = 'ar rc ./libiberty.a \\\r\n  ./regex.o ./argv.o\r\nranlib ./libiberty.a\n'
        lines = inputs.joined(log)
        commands, _ = inputs.archive_commands(lines)
        self.assertEqual(commands, [dict(flags='rc', archive='./libiberty.a', members=['./regex.o', './argv.o'])])

    def test_prefixed_archive_and_renames(self):
        lines = ['checking for sigsetmask... libtool: link: ar cru .libs/libbacktrace.a  atomic.o dwarf.o',
                 'libtool: link: ln mpn/mul.o .libs/libgmp.lax/lt82-mul.o || cp mpn/mul.o .libs/libgmp.lax/lt82-mul.o',
                 'libtool: link: ar cq .libs/libgmp.a mpz/add.o .libs/libgmp.lax/lt82-mul.o']
        commands, renames = inputs.archive_commands(lines)
        self.assertEqual([v['archive'] for v in commands], ['.libs/libbacktrace.a', '.libs/libgmp.a'])
        self.assertEqual(renames, {'.libs/libgmp.lax/lt82-mul.o': 'mpn/mul.o'})
        unit = dict(archive='/w/build/gmp/.libs/libgmp.a', name='lt82-mul.o')
        self.assertEqual(inputs.member_paþs(unit, commands, renames), {'/w/build/gmp/mpn/mul.o'})

    def test_commands(self):
        prefix = 'pyþon3 ' + ROOT + '/recipe/policy/'
        lines = [
            '/bin/sh ../libtool --tag=CC --mode=compile ' + prefix + 'cc.py -c -o add.lo add.c',
            'libtool: compile:  ' + prefix + 'cc.py -DOPERATION_mul -O2 -c mul.c -o mul.o',
            "source='/w/input/gcc-9.5.0/libdecnumber/decNumber.c' object='decNumber.o' libtool=no " + prefix +
            'cc.py -I. -O2 -c /w/input/gcc-9.5.0/libdecnumber/decNumber.c',
            prefix + "cc.py -O2 -MT libz_a-zutil.o -c -o libz_a-zutil.o `test -f 'zutil.c' || "
            "echo '/w/input/gcc-9.5.0/zlib/'`zutil.c",
        ]
        result = inputs.compile_commands(lines, ROOT)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[1]['args'][-2:], ['-o', 'decNumber.o'])
        self.assertTrue(result[1]['implicit_output'])
        self.assertEqual(result[2]['fallback'], ('zutil.c', '/w/input/gcc-9.5.0/zlib/'))
        self.assertRaises(ValueError, inputs.compile_commands,
                          [prefix + "cc.py -c -o a.o `test -f 'a.c' || echo '/s/'`b.c"], ROOT)


class Recipes(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        for name in ('build/gmp/mpn', 'build/gmp/mpz', 'input/gcc-9.5.0/gmp/mpz', 'input/gcc-9.5.0/gmp/mpq',
                     'input/gcc-9.5.0/gmp/mpn/generic'):
            os.makedirs(self.root + '/' + name)
        for name in ('input/gcc-9.5.0/gmp/mpz/mul.c', 'input/gcc-9.5.0/gmp/mpq/mul.c',
                     'input/gcc-9.5.0/gmp/mpn/generic/mul.c'):
            open(self.root + '/' + name, 'w').close()
        os.symlink(self.root + '/input/gcc-9.5.0/gmp/mpn/generic/mul.c', self.root + '/build/gmp/mpn/mul.c')

    def tearDown(self):
        shutil.rmtree(self.root)

    def command(self, *args):
        return dict(adapter='cc.py', args=list(args), fallback=None, line=' '.join(args))

    def test_same_basename(self):
        src = self.root + '/input/gcc-9.5.0/gmp/'
        commands = [self.command('-DOPERATION_mul', '-c', 'mul.c', '-o', 'mul.o'),
                    self.command('-I' + src + 'mpz', '-c', src + 'mpz/mul.c', '-o', 'mul.o'),
                    self.command('-I' + src + 'mpq', '-c', src + 'mpq/mul.c', '-o', 'mul.o')]
        mpz, count = inputs.recipe_for(self.root + '/build/gmp/mpz/mul.o', 'gmp', self.root, commands)
        self.assertEqual((mpz['source'], count), (src + 'mpz/mul.c', 1))
        mpn, _ = inputs.recipe_for(self.root + '/build/gmp/mpn/mul.o', 'gmp', self.root, commands)
        self.assertEqual(mpn['flags'], ['-DOPERATION_mul'])
        self.assertEqual(inputs.final_file(mpn['source']), src + 'mpn/generic/mul.c')
        # Two distinct recipes for one object are ambiguous, not resolved.
        commands.append(self.command('-O3', '-c', src + 'mpz/mul.c', '-o', 'mul.o'))
        self.assertEqual(inputs.recipe_for(self.root + '/build/gmp/mpz/mul.o', 'gmp', self.root, commands), (None, 2))


class Archives(unittest.TestCase):
    def test_þin_members(self):
        names = b'insn-modes.o/\nconfig/i386/i386.o/\n'
        head = bytes([33, 60, 116, 104, 105, 110, 62, 10])

        def header(name, size):
            return name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6) + b'644'.ljust(8) + \
                str(size).encode().ljust(10) + b'`\n'
        data = head + header(b'//', len(names)) + names + header(b'/0', 100) + header(b'/14', 200)
        self.assertEqual(inputs.þin_members(data), ['insn-modes.o', 'config/i386/i386.o'])
        self.assertRaises(ValueError, inputs.þin_members, b'!<arch>\n')

    def test_edit_chain(self):
        edits = [dict(name='gcc/gcc.c', original_sha256='a', sha256='b', purpose='one'),
                 dict(name='gcc/gcc.c', original_sha256='b', sha256='c', purpose='two')]
        self.assertEqual([v['purpose'] for v in inputs.edit_chain('gcc/gcc.c', 'a', 'c', edits)], ['one', 'two'])
        self.assertEqual(inputs.edit_chain('gcc/gcc.c', 'a', 'a', edits), [])
        self.assertIsNone(inputs.edit_chain('gcc/gcc.c', 'a', 'd', edits))


class Projection(unittest.TestCase):
    @unittest.skipUnless(shutil.which('gcc'), 'host gcc unavailable')
    def test_fixed_scratch_reproduces(self):
        work = tempfile.mkdtemp()
        try:
            src = work + '/unit.c'
            stream = open(src, 'w')
            stream.write('#include "local.h"\nint value = VALUE;\n')
            stream.close()
            stream = open(work + '/local.h', 'w')
            stream.write('#define VALUE 42\n')
            stream.close()
            results = []
            for i in range(2):
                out = work + '/out%d' % i
                os.mkdir(out)
                entry = project(out, 'f000', work, src, ['-O2'], 'gcc', scratch_name=work + '/scratch', deps=True)
                results.append((entry, open(out + '/f000.i', 'rb').read()))
                self.assertFalse(os.access(work + '/scratch', os.F_OK))
            self.assertEqual(results[0], results[1])
            self.assertIn(work + '/local.h', results[0][0]['dependencies'])
            self.assertRaises(ValueError, project, work + '/out0', 'f001', work, src, [], 'gcc', data=b'int x;\n')
        finally:
            shutil.rmtree(work)

    def test_classes(self):
        scope = {'/w/build/libcpp': dict(scope='/tmp/frontend-scope/libcpp', overlay='/w/host-abc')}
        self.assertEqual(projections.classify('/tmp/frontend-scope/libcpp/host/config.h', '/w', scope),
                         ('generated-view', '/w/host-abc/config.h', '/w/build/libcpp'))
        self.assertEqual(projections.classify('/w/host/tm.h', '/w', scope)[0], 'generated-view')
        self.assertEqual(projections.classify('/w/recipe/guest/gcc-text.h', '/w', scope)[0], 'seed-recipe')
        self.assertEqual(projections.classify('/usr/include/stdio.h', '/w', scope)[0], 'host-system')
        self.assertRaises(ValueError, projections.classify, '/opt/alien.h', '/w', scope)

    def test_lexer_edit_binding(self):
        work = tempfile.mkdtemp()
        try:
            os.makedirs(work + '/display/maps')
            anchor = b'cpp_output_token (const x)\n\t  if (name[i] & ~0x7F)\n\t    {\n\t      unsigned char buffer[10];'
            src = work + '/lex.c'
            open(src, 'wb').write(anchor)
            obj = b'object'
            open(work + '/display/lex.o', 'wb').write(obj)
            edited = projections.cpp_display(anchor)
            variant = dict(original_sha256=sha(anchor), source_sha256=sha(edited), object_sha256=sha(obj))
            json.dump(dict(variants=dict(frontend=variant)), open(work + '/display/maps/relink.json', 'w'))
            unit = dict(recipe=dict(source=src, source_sha256=sha(anchor)), display_variant=dict(object_sha256=sha(obj)))
            data, record = projections.lexer_edit(work + '/display', unit)
            self.assertEqual((data, record['sha256']), (edited, sha(edited)))
            # A driver-era lexer (or any oþer source generation) is rejected.
            unit['recipe']['source_sha256'] = sha(b'driver projection')
            self.assertRaises(ValueError, projections.lexer_edit, work + '/display', unit)
        finally:
            shutil.rmtree(work)


class RetainedEvidence(unittest.TestCase):
    @unittest.skipUnless(os.access(BASE + '/frontend-batch-11-1/objects.json', os.F_OK), 'no completed C batches')
    def test_isolated_batches(self):
        runs = [BASE + '/frontend-batch-%02d-1' % n for n in (9, 10, 11)]
        sources = BASE + '/frontend-sources-2'
        probes = [BASE + '/frontend-probe-%d' % i for i in (2, 3)]
        work = tempfile.mkdtemp()
        try:
            result = batches.consolidate(sources, runs, work + '/objects.json')
            self.assertEqual(result['object_count'], 3)
            self.assertEqual(len(result['missing']), 901)
            self.assertFalse(result['accepted'])
            self.assertRaises(ValueError, batches.consolidate, sources, runs * 2, work + '/duplicate.json')
            m = batches.model(sources, probes + runs)
            self.assertEqual(m['completed'], set(result['objects']))
            self.assertEqual(sum(len(b['units']) for b in batches.plan_batches(m)), 901)
        finally:
            shutil.rmtree(work)

    @unittest.skipUnless(os.access(BASE + '/frontend-sources-2/projections.json', os.F_OK), 'no retained projections')
    def test_frontend_lexer_differs_from_driver(self):
        manifest = json.load(open(BASE + '/frontend-sources-2/projections.json', encoding='utf8'))
        lex, = [v for v in manifest['projections'] if (v['group'], v['obj']) == ('libcpp', 'lex.o')]
        driver = json.load(open(BASE + '/driver-inputs-1/projections.json', encoding='utf8'))
        old, = [v for v in driver['projections'] if (v['group'], v['obj']) == ('libcpp', 'lex.o')]
        self.assertEqual(lex['source_edit']['edit'], 'cpp_display')
        self.assertNotEqual(lex['sha256'], old['sha256'])
        marker = b'name[i + 1] == 158'
        self.assertIn(marker, open(BASE + '/frontend-sources-2/' + lex['file'], 'rb').read())
        self.assertNotIn(marker, open(BASE + '/driver-inputs-1/' + old['file'], 'rb').read())


class Probe(unittest.TestCase):
    def test_flags(self):
        kept, dropped = guest.flags_for(dict(flags=['-I.', '-DX', '-O2', '-g0', '-std=gnu++98', '-W', '-Wall',
                                                    '-fno-PIE', '-fno-rtti', '-pedantic']))
        self.assertEqual(kept, ['-O2', '-g0', '-std=gnu++98', '-fno-PIE', '-fno-rtti'])
        self.assertEqual(dropped, ['-I.', '-DX', '-W', '-Wall', '-pedantic'])

    def test_logs(self):
        self.assertEqual(guest.usage_records(b'r00 120000 12.500 0\n'),
                         {'r00': dict(max_rss_kib=120000, seconds=12.5, wait_status=0)})
        memory = guest.memory_records(b'BASELINE\nMemTotal: 1000 kB\nMemFree: 800 kB\nMemAvailable: 700 kB\n'
                                      b'Shmem: 100 kB\n30000\t/src/repro\nsh: df: not found\n'
                                      b'AFTER r00\nMemTotal: 1000 kB\nMemFree: 500 kB\nMemAvailable: 400 kB\n'
                                      b'Shmem: 120 kB\n')
        self.assertEqual(memory['baseline_available_kib'], 700)
        self.assertEqual(memory['after']['r00'], dict(MemTotal=1000, MemFree=500, MemAvailable=400, Shmem=120))
        self.assertEqual((memory['disk_usage_kib'], memory['minimum_available_kib']), ({'/src/repro': 30000}, 400))
        self.assertEqual(guest.oom_kills(b'pgfault 12\noom_kill 0\n'), 0)
        self.assertIsNone(guest.oom_kills(b'pgfault 12\n'))

    def test_commands_are_canonical_and_short(self):
        units = [['r%02d' % i, 'f%03d.ii' % i, ['-O2', '-g0', '-fno-exceptions']] for i in range(3)]
        labels = [k for k, _ in guest.commands(units)]
        self.assertEqual(labels, ['MEASURE', 'BASELINE', 'r00', 'r01', 'r02', 'KERNEL'])
        for _, cmd in guest.commands(units):
            self.assertLess(len(cmd.encode()), 900)
            # Guest shell keywords are canonical; þe native spelling must not appear.
            self.assertNotIn(bytes([116, 104, 101, 110]).decode(), cmd)

    def test_all_classes_have_representatives(self):
        self.assertEqual(len(set(guest.REPRESENTATIVES)), len(guest.REPRESENTATIVES))
        self.assertIn(('libcpp', 'lex.o'), guest.REPRESENTATIVES)


class Batches(unittest.TestCase):
    def test_large_batch_transport(self):
        units = [['r%02d' % i, 'f%03d.i' % i, ['-O2']] for i in range(430)]
        products = {v[0] + '.o' for v in units}

        async def check(key, command, seconds=180):
            self.assertLess(len(command.encode()), 900)
            if key == 'LIST':
                return ''.join('FOUND ' + f + '\n' for f in products).encode()
            if key == 'TRANSPORT':
                self.assertIn('r*.o', command)
            if key == 'r429':
                self.assertEqual(seconds, 800)

        pkg = dict(units=units, resolved=[], compile_seconds=800)
        self.assertEqual(asyncio.run(guest.rebuild(pkg, check)), products | guest.LOGS)

    def test_batch_membership(self):
        m = self.model()
        m['completed'] = {'b.ii'}
        rows = [dict(b, count=len(b['units'])) for b in batches.plan_batches(m)]
        report = dict(batches=rows, batch_count=len(rows), margin_bytes=batches.MARGIN,
                      object_ratio=0.5, completed=['b.ii'])
        files = [v['file'] for i in range(len(rows)) for v in guest.batch_items(m, report, i)]
        self.assertCountEqual(files, ['a.ii', 'd.ii', 'e.ii', 'f.i'])
        for index in (-1, len(rows)):
            self.assertRaises(ValueError, guest.batch_items, m, report, index)
        rows[0]['units'][0] = 'g.ii'
        self.assertRaises(ValueError, guest.batch_items, m, report, 0)

    def model(self):
        def unit(file, size, kib):
            return dict(projection=file, projection_bytes=size, usage=dict(max_rss_kib=kib))
        measured = {'a.ii': unit('a.ii', 5000, 600000), 'b.ii': unit('b.ii', 9000, 400000),
                    'c.i': unit('c.i', 100, 40000)}
        items = [dict(file='a.ii', size=5000, late_binding=None), dict(file='b.ii', size=9000, late_binding=None),
                 dict(file='d.ii', size=7000, late_binding=None), dict(file='e.ii', size=1000, late_binding=None),
                 dict(file='f.i', size=200, late_binding=None), dict(file='g.ii', size=10, late_binding='genchecksum')]
        return dict(manifest=dict(projections=items), measured=measured, total=1000 * batches.MIB,
                    base_shmem=100 * batches.MIB, base_rootfs=130 * batches.MIB)

    def test_envelope_and_unbounded(self):
        m = self.model()
        # A smaller unit can need more memory þan a larger one; þe envelope keeps þe larger peak.
        self.assertEqual(batches.peak(dict(file='e.ii', size=1000), m), (600000 * 1024, 'envelope'))
        self.assertEqual(batches.peak(dict(file='d.ii', size=7000), m), (400000 * 1024, 'envelope'))
        self.assertEqual(batches.peak(dict(file='f.i', size=200), m), (None, 'unbounded'))
        plan = batches.plan_batches(m)
        self.assertNotIn('g.ii', [u for b in plan for u in b['units']])
        self.assertIn(dict(units=['f.i'], bytes=200, peak=None, basis=['unbounded']), plan)


if __name__ == '__main__':
    unittest.main()
