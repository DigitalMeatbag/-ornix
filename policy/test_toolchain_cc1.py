"""V-B.5 and V-B.6 link and input boundary checks."""
import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest

import toolchain_cc1 as cc
from glyph import normalize


class FrontendLink(unittest.TestCase):
    def test_filename_and_symbol(self):
        asm = ('\t.file\t"\\303\\276.c"\n\t.globl\tÞing\nÞing:\n\tmovl\t$1, %eax\n').encode()
        self.assertTrue(cc.names_assembly(asm))
        for bad in [asm.replace(b'276', b'277'), asm.replace(b'$1', b'$0'), asm.replace(b'ing:', b'e:')]:
            self.assertFalse(cc.names_assembly(bad))

    def test_block_order(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        for name, data in [('a', b'a' * 64), ('b', b'b' * 4096 + b'c' * 128), ('d', b'd' * 4096)]:
            cc.write(scratch.name + '/' + name, bytes(16) + data)
        expected = hashlib.md5(b'b' * 4096 + b'a' * 64 + b'c' * 64 + b'd' * 4096 + b'c' * 64)
        result = cc.checksum(scratch.name, ['a', 'b', 'd'])
        self.assertIn(', '.join('0x%02x' % v for v in expected.digest()), result)
        self.assertNotEqual(result, cc.checksum(scratch.name, ['b', 'a', 'd']))
        self.assertRaises(ValueError, cc.checksum, scratch.name, [bytes([84, 72]).decode()])

    def test_order_and_members(self):
        source = dict(link=['f.o', 'a.a', 'a.a'], members={'f.o': {}, 'a.a(g.o)': {}})
        text = ('Archive\n\nsrc/repro/a.a(g.o) ref\nusr/lib/libc.a(x.o) ref\n\n'
                'LOAD src/repro/f.o\nLOAD src/repro/a.a\nLOAD src/repro/a.a\n')
        self.assertEqual(cc.map_inputs(text, source), ['usr/lib/libc.a(x.o)'])
        for invalid in [text.replace('g.o', 'x.o'), text[:-20], text.replace('f.o', 'a.a'),
                        text.replace(' ref', ' ' + bytes([116, 104]).decode())]:
            self.assertRaises(ValueError, cc.map_inputs, invalid, source)

    def test_probe_commands(self):
        for label, command, products in cc.probes():
            self.assertEqual(normalize(command.encode()), command.encode())
            self.assertLess(len(command.encode()), 900)
            if label in ('PASTE', 'SOURCE', 'HEADER', 'RESPONSE', 'UTF8'):
                self.assertIn('test $? -eq 1 && test ! -e rejected.s', command)
                self.assertEqual(products, label.lower() + '.log')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_raw_arguments_offline(self):
        link = os.environ['GLYPH_AS_FIXTURES'] + '/cc1-link-3'
        self.raw_arguments(link, 'cc1', '.c')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_cpp_raw_arguments_offline(self):
        link = os.environ['GLYPH_AS_FIXTURES'] + '/cc1plus-link-1'
        self.raw_arguments(link, 'cc1plus', '.cc')

    def raw_arguments(self, link, tool, ext):
        from toolchain_compiler_probes import GATE
        if not os.access(link + '/guest/link-audit.json', os.F_OK):
            self.skipTest('No audited native ' + tool)
        binary, _ = cc.audited_binary(link)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = scratch.name
        shutil.copyfile(binary, folder + '/' + tool)
        os.chmod(folder + '/' + tool, 0o755)
        name = bytes([116, 104]).decode() + ext
        for file in ['ok' + ext, name]:
            cc.write(folder + '/' + file, b'int x;\n')
        for args in [[name], ['-D' + bytes([84, 104]).decode() + '=1', 'ok' + ext]]:
            result = subprocess.run(['./' + tool, '-quiet'] + args + ['-o', 'bad.s'],
                                    cwd=folder, capture_output=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b'', GATE))
            self.assertFalse(os.access(folder + '/bad.s', os.F_OK))

    def test_cpp_commands(self):
        self.assertRaises(ValueError, cc.frontend, dict(frontend='../cc1'))
        steps = {label: cmd for label, cmd, _ in cc.probes('cc1plus')}
        self.assertIn('./cc1plus -quiet -O2 ok.cc', steps['CXX'])
        for key in ['TEMPLATE', 'HEADER', 'SOURCE', 'UTF8', 'PASTE', 'RESPONSE']:
            self.assertIn('./cc1plus -quiet', steps[key])
            self.assertIn('test $? -eq 1 && test ! -e rejected.s', steps[key])
        for cmd in steps.values():
            self.assertEqual(normalize(cmd.encode()), cmd.encode())
            self.assertLess(len(cmd.encode()), 800)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_assertion_diagnostics(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        for tool, run in [('cc1', 'cc1-probe-2'), ('cc1plus', 'cc1plus-probe-1')]:
            file = base + '/' + run + '/guest/artifacts/message.log'
            if not os.access(file, os.F_OK):
                self.skipTest('No retained diagnostic for ' + tool)
            data = cc.read_bytes(file)
            self.assertEqual(normalize(data), data)
            self.assertEqual(cc.assertion_diagnostic(tool), data)
            self.assertIn('þ'.encode(), data.splitlines()[0])

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_cpp_link(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base + '/cc1plus-link-1'
        folder = run + '/map-1'
        if not os.access(run + '/guest/link-audit.json', os.F_OK):
            self.skipTest('No audited native cc1plus')
        source = cc.load(run + '/inputs/projections.json')
        self.assertEqual(len(source['members']), 890)
        self.assertNotEqual(source['checksum_args'][:-1],
                            [v for v in source['link'] if v in source['checksum_args']])
        self.assertNotIn('cc1plus-checksum.o', source['checksum_args'])
        self.assertEqual(source['link'].count('cc1plus-checksum.o'), 1)
        lines = cc.read_bytes(run + '/guest/commands.log').splitlines()
        self.assertLessEqual(max(map(len, lines)), 1024)
        files = {name: cc.read_bytes(run + '/guest/artifacts/' + name)
                 for name in ['cc1plus', 'cc1plus-checksum.o']}
        report = cc.linked(base, run, folder, files, source)
        self.assertTrue(report['link_passed'])
        self.assertEqual(len(report['runtime_members']), 258)
        proofs = report['artifacts'][1]['proofs']
        self.assertEqual(len(proofs), 25)
        pointers = [v for v in proofs if v['classification'] == 'relocated pointer']
        self.assertEqual(len(pointers), 8)
        for v in pointers:
            self.assertEqual(v['fields'][0]['field'], 'name')
            self.assertEqual(v['relocations'][0]['type'], 'R_X86_64_64')
            self.assertTrue(v['relocations'][0]['target']['payload'])
        files['cc1plus'] += bytes(1)
        self.assertRaises(ValueError, cc.linked, base, run, folder, files, source)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_generator(self):
        self.generator('cc1', '/cc1-link-3')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_cpp_generator(self):
        self.generator('cc1plus', '/cc1plus-link-1')

    def generator(self, tool, suffix):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base + suffix
        if not os.access(run + '/inputs/projections.json', os.F_OK):
            self.skipTest('No retained generator inputs')
        source = cc.load(run + '/inputs/projections.json')
        root = cc.load(base + '/frontend-inputs-1/resolution.json')['root']
        gen = root + '/build/gcc/build/genchecksum'
        self.assertEqual(cc.digest(gen), cc.GEN)
        self.assertEqual(cc.elf_record('genchecksum', cc.read_bytes(gen), 2, ['main', 'md5_init_ctx'], []),
                         source['generator'])
        args = source['checksum_args']
        folder = run + '/inputs'
        for names in (args, list(reversed(args))):
            expected = cc.checksum(folder, names)
            result = subprocess.run([gen] + names, cwd=folder, capture_output=True, check=True)
            self.assertEqual(result.stderr, b'')
            self.assertEqual(result.stdout, ('#include "config.h"\n#include "system.h"\nEXPORTED_CONST '
                                             + expected).encode())
            self.assertEqual(result.stdout == cc.read_bytes(run + '/' + tool + '-checksum.c'), names == args)
        missing = subprocess.run([gen, 'absent.o'], cwd=folder, capture_output=True)
        self.assertEqual(missing.returncode, 1)
        self.assertFalse(missing.stdout)
        self.assertIn(b'opening absent.o:', missing.stderr)
        self.assertEqual(normalize(missing.stderr), missing.stderr)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_native_map(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base + '/cc1-link-3'
        folder = run + '/map-2'
        if not os.access(folder + '/replay.json', os.F_OK):
            self.skipTest('No retained cc1 replay')
        source = cc.load(run + '/inputs/projections.json')
        files = {name: cc.read_bytes(folder + '/' + name) for name in ['cc1', cc.LATE]}
        report = cc.linked(base, run, folder, files, source)
        self.assertTrue(report['link_passed'])
        self.assertEqual(len(report['runtime_members']), 259)
        self.assertEqual(report['artifacts'][1]['candidates'], 17)
        files[cc.LATE] += bytes(1)
        self.assertRaises(ValueError, cc.linked, base, run, folder, files, source)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_fixed_map_only(self):
        self.fixed_map('/cc1-link-3/map-2', 'cc1')

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_cpp_fixed_map_only(self):
        self.fixed_map('/cc1plus-link-1/map-1', 'cc1plus')

    def fixed_map(self, suffix, tool):
        folder = os.environ['GLYPH_AS_FIXTURES'] + suffix
        if not os.access(folder + '/replay.json', os.F_OK):
            self.skipTest('No retained cc1 replay')
        report = cc.load(folder + '/replay.json')['diagnostic_linker']
        self.assertTrue(report['passed'])
        self.assertEqual(cc.digest(folder + '/ld'), report['sha256'])
        for name in ['else.map', tool + '.mapX', bytes([116, 104]).decode(), 'cc1.map', 'cc1plus.map']:
            scratch = tempfile.TemporaryDirectory()
            self.addCleanup(scratch.cleanup)
            target = scratch.name + '/ld'
            shutil.copyfile(folder + '/ld', target)
            os.chmod(target, 0o755)
            result = subprocess.run([target, '-Map=' + name, '-r', folder + '/' + tool + '-checksum.o',
                                     '-o', 'test.o'],
                                    cwd=scratch.name, capture_output=True)
            ok = name == tool + '.map'
            self.assertEqual(result.returncode, 0 if ok else 1)
            self.assertEqual(result.stdout, b'')
            self.assertEqual(result.stderr, b'' if ok else b'binutils: noncanonical text, malformed input, or unsupported scope\n')
            self.assertEqual(set(os.listdir(scratch.name)), {'ld', 'test.o', name} if ok else {'ld'})
