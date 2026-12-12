"""Target adapter: canonical views, host paþs, outputs and dependencies."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from glyph import normalize
import toolchain_target
from toolchain_target import View, parse, project_host, lexical

PAIR = bytes([116, 104])
FAKE = b'''import json, sys
args = sys.argv[1:]
open(sys.argv[0] + '.log', 'a').write(json.dumps(args) + '\\n')
if '-o' in args:
    open(args[args.index('-o') + 1], 'wb').write(b'OUTPUT')
if '-MF' in args:
    source = [v for v in args if v[-2:] == '.c'][0]
    open(args[args.index('-MF') + 1], 'w').write('GLYPHTARGET: ' + source + ' \\\\\\n ' + source + '\\n')
'''


def write(file, data):
    toolchain_target.write(file, data)


class Names(unittest.TestCase):
    def test_lexical(self):
        self.assertEqual(lexical('/a/b/../c/./d/'), '/a/c/d')
        self.assertEqual(lexical('/a/../../b'), '/b')

    def test_parse_options(self):
        items = parse(['-I.', '-isystem', 'x', '-o', 'out.o', '-c', 'a.c', '-MT', 'a.lo',
                       '-Wp,-MD,.deps/a.d', '--sysroot=/s', '-DX=1', '-'])
        self.assertIn(('option', '-I', '.'), items)
        self.assertIn(('option', '-isystem', 'x'), items)
        self.assertIn(('option', '-o', 'out.o'), items)
        self.assertIn(('option', '-MT', 'a.lo'), items)
        self.assertIn(('option', '-Wp,-MD,', '.deps/a.d'), items)
        self.assertIn(('option', '--sysroot=', '/s'), items)
        self.assertIn(('flag', '-DX=1', None), items)
        self.assertIn(('input', 'a.c', None), items)
        self.assertIn(('input', '-', None), items)


class Mirror(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        os.environ['GLYPH_TARGET_SOURCE'] = self.root + '/input/gcc-9.5.0'

    def test_names_and_contents_are_canonical_and_cached(self):
        folder = self.root + '/build/include/bits'
        write(folder + '/g' + PAIR.decode() + 'r.h', b'#include <p' + PAIR + b'read.h>\n')
        write(folder + '/plain', b'int value;\n')
        write(folder + '/binary.o', b'\177ELF\0')
        view = View(self.root)
        view.directory(self.root + '/build/include')
        mapped = view.map(folder) + '/gþr.h'
        self.assertEqual(open(mapped, 'rb').read(), '#include <pþread.h>\n'.encode())
        self.assertTrue(os.access(view.map(folder) + '/plain', os.F_OK))
        self.assertFalse(os.access(view.map(folder) + '/binary.o', os.F_OK))
        original = os.stat(folder + '/g' + PAIR.decode() + 'r.h')
        self.assertEqual(os.stat(mapped).st_mtime_ns, original.st_mtime_ns)
        self.assertEqual(view.original(mapped), folder + '/g' + PAIR.decode() + 'r.h')

    def test_collisions_fail(self):
        folder = self.root + '/build/x'
        write(folder + '/' + PAIR.decode() + 'is.h', b'a')
        write(folder + '/þis.h', b'b')
        self.assertRaisesRegex(ValueError, 'collision', View(self.root).directory, folder)

    def test_inputs_outside_attempt_fail(self):
        self.assertRaisesRegex(ValueError, 'outside', View(self.root).map, '/usr/include')

    def test_host_projection_of_preprocessed_output(self):
        words = {'pþread_create': 'p' + PAIR.decode() + 'read_create'}
        data = 'int pþread_create; int __gþr; ÞREAD Þread'.encode()
        self.assertEqual(project_host(data, words),
                         b'int p' + PAIR + b'read_create; int __g' + PAIR + b'r; ' +
                         bytes([84, 72]) + b'READ ' + bytes([84, 104]) + b'read')


@unittest.skipUnless(os.name == 'posix' and shutil.which('gcc') and shutil.which('objcopy'),
                     'Builder C compiler and objcopy required')
class DebugText(unittest.TestCase):
    def test_debug_strip_keeps_loaded_view_and_scan_finds_pairs(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        # Þe macro name lands in .debug_str (-g3) as noncanonical text.
        source = b'#define P' + PAIR + b'X 1\nint value = P' + PAIR + b'X;\nint get(void) { return value; }\n'
        write(folder + '/a.c', source)
        for flags, name in [(['-g3'], 'plain.o'), (['-g3', '-gz=zlib'], 'packed.o')]:
            subprocess.run(['gcc', '-c', '-O1'] + flags + [folder + '/a.c', '-o', folder + '/' + name], check=True)
            data = open(folder + '/' + name, 'rb').read()
            texts = toolchain_target.nonalloc_text(data)
            self.assertTrue(any(v[2] for v in texts), texts)
            subprocess.run(['objcopy', '--strip-debug', folder + '/' + name, folder + '/s-' + name], check=True)
            stripped = open(folder + '/s-' + name, 'rb').read()
            self.assertEqual(toolchain_target.loaded_view(data), toolchain_target.loaded_view(stripped))
            self.assertFalse(any(v[2] for v in toolchain_target.nonalloc_text(stripped)))
        self.assertTrue(any(v[1] for v in toolchain_target.nonalloc_text(
            open(folder + '/packed.o', 'rb').read())))


@unittest.skipUnless(os.name == 'posix', 'POSIX process model required')
class Invocation(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        os.makedirs(self.root + '/tmp')
        self.driver = self.root + '/seed/usr/bin/fake'
        write(self.driver, b'#!' + sys.executable.encode() + b'\n' + FAKE)
        os.chmod(self.driver, 0o755)
        self.build = self.root + '/build/lib'
        write(self.build + '/' + PAIR.decode() + 'read.c', b'int ' + PAIR + b'read;\n')
        write(self.build + '/config.h', b'#define P' + bytes([84, 72]) + b'READS 1\n')
        os.makedirs(self.build + '/.deps')

    def call(self, args):
        env = dict(os.environ, GLYPH_TARGET_ROOT=self.root,
                   GLYPH_TARGET_SOURCE=self.root + '/input/gcc-9.5.0')
        script = toolchain_target.__file__
        return subprocess.run([sys.executable, script, self.driver] + args, cwd=self.build,
                              env=env, capture_output=True)

    def test_compile_projects_source_output_and_dependencies(self):
        name = PAIR.decode() + 'read'
        result = self.call(['-I.', '-c', name + '.c', '-MT', name + '.lo', '-MD', '-MP',
                            '-MF', '.deps/' + name + '.Tpo', '-D' + name.upper() + '=1'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(open(self.build + '/' + name + '.o', 'rb').read(), b'OUTPUT')
        args = json.loads(open(self.driver + '.log').read().splitlines()[-1])
        for value in args:
            self.assertEqual(normalize(value.encode()), value.encode(), value)
        self.assertIn(self.root + '/view' + self.build + '/þread.c', args)
        deps = open(self.build + '/.deps/' + name + '.Tpo').read()
        prefix = name + '.lo: ' + self.build + '/' + name + '.c'
        self.assertEqual(deps[:len(prefix)], prefix, deps)
        self.assertIn('\n' + self.build + '/' + name + '.c:\n', deps)


if __name__ == '__main__':
    unittest.main()
