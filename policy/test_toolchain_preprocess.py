"""Bounded native preprocessing input and evidence gates."""
import os
import shlex
import unittest

from toolchain_preprocess import (BATCHES, bases_proof, checked, dependencies, gcdext_comments,
                                  include_name, macro_option, plan, response_bytes, sha, steps)
from toolchain_preprocess_differences import differences


class Preprocessing(unittest.TestCase):
    def test_include_name(self):
        recipe = dict(cwd='/b/gcc', source='/s/gcc/passes.c',
                      flags=['-O2', '-I.', '-I', '../libdecnumber', '-I/s/gcc', '-I../zlib'])
        self.assertEqual(include_name(recipe, '/b/gcc/pass-instances.def'), './pass-instances.def')
        self.assertEqual(include_name(recipe, '/b/gcc/c-family/hooks.h'), './c-family/hooks.h')
        self.assertEqual(include_name(recipe, '/b/gcc/../libdecnumber/gstdint.h'),
                         '../libdecnumber/gstdint.h')
        self.assertEqual(include_name(recipe, '/b/gcc/../zlib/zlib.h'), '../zlib/zlib.h')
        for file in ('/s/gcc/tree.h', '/b/libcpp/config.h'):
            self.assertEqual(include_name(recipe, file), file)
        generated = dict(recipe, source='/b/gcc/insn-emit.c')
        self.assertEqual(include_name(generated, '/b/gcc/all-tree.def'), '/b/gcc/all-tree.def')
        self.assertEqual(include_name(dict(recipe, flags=['-I/b/gcc']), '/b/gcc/x.def'), '/b/gcc/x.def')

    def test_intermediate_diagnostic(self):
        native = b'# 1 "/src/repro/unit.cc"\nconst char *v = "9.5.0" "";\n'
        external = b'# 1 "unit.cc"\nconst char *v = "9.5.0";\n'
        self.assertEqual(differences(native, external, True),
                         dict(raw=False, trimmed=False, adapted=True))
        dead = b'if (0) log("unit.cc");\n'
        result = differences(native + dead.replace(b'unit', b'/src/repro/unit'), external + dead, True)
        self.assertFalse(result['adapted'])
        self.assertEqual(result['first_difference'], 2)
        self.assertEqual(differences(native, external + dead, True)['first_difference'], 2)

    def test_sdk_response(self):
        sdk = '/src/repro/stage/usr/include/c++/9.5.0'
        version = ['-DBASEVER="9.5.0"', '-DDATESTAMP=""', '-DREVISION=""',
                   '-DDEVPHASE=""', '-DPKGVERSION="(GCC) "', '-DBUGURL="<https://gcc.gnu.org/bugs/>"']
        options = ['$s', '$s/x86_64-pc-linux-musl', '$s/backward'] + version
        self.assertEqual(shlex.split(response_bytes(options).decode()),
                         [sdk, sdk + '/x86_64-pc-linux-musl', sdk + '/backward'] + version)
        for bad in ('$s/unknown', '$sdk', '$s/../x', '$d/../x', '-I$d/a/$s', '$x',
                    '-DX="$s"', '-DX="(GCC) "', '-DPKGVERSION="(GCC)"',
                    '-DBUGURL="<https://example.org/>"', '-DX="a" -Uy', '-DX="a;z"',
                    '-fplugin=/tmp/a', '-I/host', '-include', '@nested',
                    '-DBASEVER="9.5.1"', '-DPKGVERSION="GCC"', '-DREVISION=0', '-DDEVPHASE'):
            self.assertRaises(ValueError, response_bytes, [bad])

    def test_changed_bases(self):
        self.assertRaises(ValueError, bases_proof, '', b'changed')

    def test_response(self):
        arg = '-DPACKAGE_STRING="zlib 1.1.4"'
        args = [macro_option(arg, True), '-I$d/build/zlib']
        self.assertEqual(shlex.split(response_bytes(args).decode()), [arg, '-I/src/repro/build/zlib'])
        for bad in ("-Dx='a'", '-Dx=@a', '-Dx=1\n-Uy', '-Dx=\\'):
            self.assertRaises(ValueError, response_bytes, [bad])
        self.assertRaises(ValueError, macro_option, arg)
        self.assertRaises(ValueError, gcdext_comments, bytes([177]) * 2)

    def test_macro_projection(self):
        raw = '-D__GMP_WI' + bytes([84, 72]).decode() + 'IN_GMP'
        self.assertEqual(macro_option(raw), '-D__GMP_WIÞIN_GMP')
        self.assertEqual(macro_option('-Ufoo'), '-Ufoo')
        for bad in ('-Ifoo', '-D', '-D1', '-Dx=1 -Uy', '-Dx=$d', '-Dx="a"', '-Dx\n'):
            self.assertRaises(ValueError, macro_option, bad)

    def test_command_limits(self):
        item = dict(options=[], source='f199/unit.cc', flags=[])
        source = dict(preprocess={'f199.ii': item})
        for option in ('-I' + 'þ' * 400, '-D' + bytes([116, 104]).decode()):
            item['options'] = [option]
            self.assertRaises(ValueError, steps, source)

    def test_input(self):
        data = 'int paþ;\n'.encode()
        self.assertEqual(checked('src/a.c', data, sha(data)), data)
        self.assertRaises(ValueError, checked, 'src/a.c', data + b' ', sha(data))
        for bad in (bytes([116, 104]), bytes([84, 72]), bytes([84, 104]), b'\xff', b'\0'):
            self.assertRaises(ValueError, checked, 'a.c', bad, sha(bad))
        for name in ('../x', 'x/./y', '/x', 'x//y', 'a b', bytes([84, 72]).decode()):
            self.assertRaises(ValueError, checked, name, data, sha(data))

    def test_headers(self):
        item = dict(source='unit.cc', dependencies=['foo.h', 'usr/include/stdc-predef.h'])
        data = b'unit.o: /src/repro/unit.cc \\\n /src/repro/foo.h\n'
        self.assertEqual(len(dependencies(data, item)), 2)
        for altered in (data.replace(b'foo', b'bar'), data + b' /usr/include/foo.h',
                        data.replace(b'/src/repro/unit.cc', b'')):
            self.assertRaises(ValueError, dependencies, altered, item)

    @unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'), 'retained evidence')
    def test_selection(self):
        base = os.environ['GLYPH_AS_FIXTURES']
        if not os.access(base + '/external-inputs-1.json', os.F_OK):
            self.skipTest('Missing inventory')
        names = set()
        for number in range(len(BATCHES)):
            source, files = plan(base, number)
            selected = source['preprocess']
            self.assertFalse(names.intersection(selected))
            names.update(selected)
            self.assertFalse(set(files).intersection(selected))
            self.assertFalse({'f043.ii', 'f044.ii'}.intersection(selected))
            self.assertEqual(len(steps(source)), 1 + 2 * len(selected))
            for key, unit in selected.items():
                if number >= 27:
                    self.assertEqual(unit['language'], 'c++')
                    self.assertEqual(files[unit['source']][:9], b'#line 1 "')
                    for dep in unit['dependencies']:
                        if dep.split('/')[0] in ('host', 'input', 'build'):
                            self.assertEqual(files[dep][:9], b'#line 1 "')
                if number >= 29:
                    rsp = files[key.split('.')[0] + '.rsp']
                    self.assertEqual(shlex.split(rsp.decode()),
                                     [v.replace('$s', '/src/repro/stage/usr/include/c++/9.5.0')
                                      .replace('$d/', '/src/repro/') for v in unit['options']])
                if key == 'f649.i':
                    folder = next(d.rsplit('/', 1)[0] for d in unit['dependencies']
                                  if d[-9:] == '/unwind.h')
                    opts = unit['options']
                    self.assertLess(opts.index('$d/' + folder), opts.index('$d/usr/include'))
                if key in ('f799.i', 'f815.i', 'f893.i'):
                    included, = [d for d in unit['dependencies'] if d[-2:] == '.c']
                    self.assertEqual(files[included][:9], b'#line 1 "')
                if number in (8, 9, 10) or 12 <= number <= 25:
                    raw = files[unit['source']]
                    self.assertEqual(raw[:9], b'#line 1 "')
                    if key == 'f510.i':
                        self.assertEqual(raw.count('±'.encode()), 2)
                if 19 <= number <= 25:
                    rsp = files[key.split('.')[0] + '.rsp']
                    self.assertEqual(shlex.split(rsp.decode()),
                                     [v.replace('$d/', '/src/repro/') for v in unit['options']])
            if number == 6:
                self.assertEqual(set(selected), {'f%d.i' % i for i in range(673, 678)})
                for unit in selected.values():
                    self.assertEqual(unit['language'], 'c')
                    self.assertIn('build/libdecnumber/config.h', unit['dependencies'])
            if number == 7:
                for key in ('f199.ii', 'f357.ii'):
                    unit = selected[key]
                    self.assertEqual(unit['language'], 'c++')
                    self.assertEqual(files[unit['source']][:9], b'#line 1 "')
                    for dep in ('input/gcc-9.5.0/gcc/poly-int.h', 'host/insn-modes-inline.h'):
                        self.assertIn(dep, unit['dependencies'])
                        self.assertEqual(files[dep][:9], b'#line 1 "')
                    opts = unit['options']
                    self.assertLess(opts.index('-I$d/host'), opts.index('-I$d/build/gcc'))
                    self.assertLess(opts.index('$s'), opts.index('$d/usr/include'))
            if number == 126:
                passes = files['build/gcc/pass-instances.def']
                self.assertEqual(passes.split(b'\n', 1)[0], b'#line 1 "./pass-instances.def"')
            if not number:
                self.assertEqual(selected['f704.i']['language'], 'c')
                for key in ('f348.ii', 'f666.ii'):
                    self.assertEqual(selected[key]['language'], 'c++')
                    self.assertEqual(selected[key]['source'][-8:], '/unit.cc')
                lexer, = [v for v in source['projections'] if v['file'] == 'f666/unit.cc']
                self.assertEqual(lexer['origins'][0]['edit']['sha256'],
                                 '068f04c825105046c7b30d131a3158f0a5d27be8347a4939c6dad114ef07fdca')
                self.assertEqual(sha(files['f666/unit.cc'].split(b'\n', 1)[1]),
                                 '4e47297670106063b6e3990d0154b682a1e03178ef5bc269bc43477459aa079b')
