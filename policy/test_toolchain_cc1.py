"""V-B.5 link and input boundary checks."""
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
        from toolchain_compiler_probes import GATE
        link = os.environ['GLYPH_AS_FIXTURES'] + '/cc1-link-3'
        if not os.access(link + '/guest/link-audit.json', os.F_OK):
            self.skipTest('No audited native cc1')
        binary, _ = cc.audited_binary(link)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = scratch.name
        shutil.copyfile(binary, folder + '/cc1')
        os.chmod(folder + '/cc1', 0o755)
        name = bytes([116, 104]).decode() + '.c'
        for file in ['ok.c', name]:
            cc.write(folder + '/' + file, b'int x;\n')
        for args in [[name], ['-D' + bytes([84, 104]).decode() + '=1', 'ok.c']]:
            result = subprocess.run(['./cc1', '-quiet'] + args + ['-o', 'bad.s'],
                                    cwd=folder, capture_output=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b'', GATE))
            self.assertFalse(os.access(folder + '/bad.s', os.F_OK))

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_generator(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        run = base + '/cc1-link-3'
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
            self.assertEqual(result.stdout == cc.read_bytes(run + '/cc1-checksum.c'), names == args)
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
        folder = os.environ['GLYPH_AS_FIXTURES'] + '/cc1-link-3/map-2'
        if not os.access(folder + '/replay.json', os.F_OK):
            self.skipTest('No retained cc1 replay')
        report = cc.load(folder + '/replay.json')['diagnostic_linker']
        self.assertTrue(report['passed'])
        self.assertEqual(cc.digest(folder + '/ld'), report['sha256'])
        for name in ['else.map', 'cc1.mapX', bytes([116, 104]).decode(), 'cc1.map']:
            scratch = tempfile.TemporaryDirectory()
            self.addCleanup(scratch.cleanup)
            target = scratch.name + '/ld'
            shutil.copyfile(folder + '/ld', target)
            os.chmod(target, 0o755)
            result = subprocess.run([target, '-Map=' + name, '-r', folder + '/' + cc.LATE, '-o', 'test.o'],
                                    cwd=scratch.name, capture_output=True)
            ok = name == 'cc1.map'
            self.assertEqual(result.returncode, 0 if ok else 1)
            self.assertEqual(result.stdout, b'')
            self.assertEqual(result.stderr, b'' if ok else b'binutils: noncanonical text, malformed input, or unsupported scope\n')
            self.assertEqual(set(os.listdir(scratch.name)), {'ld', 'test.o', name} if ok else {'ld'})
