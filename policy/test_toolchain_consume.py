"""Fail-closed selection of native products and recorded projection prefixes."""
import unittest
from toolchain_as import sha
from toolchain_consume import bind, project


class Consumers(unittest.TestCase):
    def setUp(self):
        self.body = 'enum wiþ_name {};\n'.encode()
        self.prefix = b'#line 1 "/build/options.h"\n'
        self.target = 'host/options.h'
        self.files = {self.target: self.prefix + self.body, 'unused.h': b'unrelated'}
        self.row = dict(file=self.target, sha256=sha(self.files[self.target]),
                        origins=[dict(original='/seed/' + self.target, original_sha256='original')])
        self.source = dict(projections=[self.row], preprocess={
            'f000.ii': dict(source='f000/unit.cc', dependencies=[self.target])})
        self.native = {self.target: dict(name='options.h', artifact='run/options.h', data=self.body,
                                         original='original')}
        self.required = {'f000.ii': ['options.h']}

    def stage(self):
        return bind(self.source, self.files, '/seed', self.native, self.required)

    def test_verified_prefix_only(self):
        self.assertEqual(project(self.body, self.body), self.body)
        report = self.stage()
        self.assertEqual(report['used'], self.required)
        entry = report['targets'][self.target]
        self.assertEqual(entry['prefix_bytes'], len(self.prefix))
        self.assertEqual(entry['native_sha256'], sha(self.body))
        self.assertEqual(entry['artifact'], 'run/options.h')
        self.assertEqual(self.files['unused.h'], b'unrelated')

    def test_prefix_and_native_mutations(self):
        for prefix in (b' ', self.prefix * 2, b'#line 2 "x"\n', b'#line 1 "x"\nextra\n'):
            self.assertRaises(ValueError, project, prefix + self.body, self.body)
        for data in (b'', self.body[:-1], self.body + b' ', b'X' + self.body[1:]):
            self.native[self.target]['data'] = data
            self.assertRaises(ValueError, self.stage)

    def test_missing_native_never_falls_back(self):
        self.native.clear()
        self.assertRaises(ValueError, self.stage)

    def test_wrong_view(self):
        self.row['origins'][0]['original'] = '/seed/build/gcc/options.h'
        self.assertRaises(ValueError, self.stage)

    def test_mixed_origins(self):
        self.row['origins'].append(dict(original='/seed/elsewhere.h', original_sha256='original'))
        self.assertRaises(ValueError, self.stage)

    def test_different_pin(self):
        self.row['origins'][0]['original_sha256'] = 'changed'
        self.assertRaises(ValueError, self.stage)

    def test_unlisted_consumer(self):
        self.required['f000.ii'] = []
        self.assertRaises(ValueError, self.stage)

    def test_unused_target(self):
        self.required['f000.ii'] = []
        self.source['preprocess']['f000.ii']['dependencies'] = []
        self.assertRaises(ValueError, self.stage)

    def test_projected_digest(self):
        self.files[self.target] = b'#line 1 "alias"\n' + self.body
        self.assertRaises(ValueError, self.stage)
