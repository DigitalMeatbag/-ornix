"""Fail-closed selection of native products and recorded projection prefixes."""
import unittest
from toolchain_as import sha
from toolchain_consume import BATCH, bind, check_mapped_batch, check_sdk_batch, check_varasm, project
from toolchain_md_inputs import check_machine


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


class SdkConsumers(unittest.TestCase):
    def test_machine_pair(self):
        common = ['config.h', 'auto-host.h', 'gmp.h', 'c++config.h']
        used = {k: common for k in ('f121.ii', 'f347.ii', 'f191.ii', 'f467.ii', 'f280.ii')}
        used['f211.ii'] = common + ['insn-constants.h', 'insn-enums.c']
        row = dict(batch=BATCH[215], used=used)
        check_machine(row)
        self.assertRaises(ValueError, check_machine, dict(row, batch=25))
        for key, names in used.items():
            missing = {k: v for k, v in used.items() if k != key}
            self.assertRaises(ValueError, check_machine, dict(row, used=missing))
            for name in names:
                changed = {**used, key: [v for v in names if v != name]}
                self.assertRaises(ValueError, check_machine, dict(row, used=changed))
            if key != 'f211.ii':
                for product in ('insn-constants.h', 'insn-enums.c'):
                    changed = {**used, key: names + [product]}
                    self.assertRaises(ValueError, check_machine, dict(row, used=changed))

    def test_batch_and_required_inputs(self):
        common = ['auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h']
        used = {'f040.ii': common, 'f143.ii': common, 'f459.ii': common + ['gt-varasm.h']}
        row = dict(batch=BATCH[175], used=used)
        check_varasm(row)
        self.assertRaises(ValueError, check_varasm, dict(row, batch=49))
        self.assertRaises(ValueError, check_varasm, dict(row, used={'f459.ii': used['f459.ii']}))
        for key, names in used.items():
            for name in names:
                changed = {**used, key: [n for n in names if n != name]}
                self.assertRaises(ValueError, check_varasm, dict(row, used=changed))
        self.assertRaises(ValueError, check_varasm, dict(row, used={**used, 'f040.ii': used['f459.ii']}))

    def test_caller_save_batch(self):
        self.check_batch(176, 68, 'gt-caller-save.h', 'f041.ii', 'f246.ii', 'f266.ii')

    def test_cp_class_batch(self):
        self.check_batch(177, 79, 'gt-cp-class.h', 'f069.ii', 'f379.ii', 'f458.ii')

    def test_cp_decl2_batch(self):
        self.check_batch(178, 86, 'gt-cp-decl2.h', 'f079.ii', 'f175.ii', 'f397.ii')

    def test_dwarf2out_batch(self):
        self.check_batch(179, 101, 'gt-dwarf2out.h', 'f133.ii', 'f209.ii', 'f213.ii')

    def test_trans_mem_batch(self):
        self.check_batch(180, 113, 'gt-trans-mem.h', 'f366.ii', 'f426.ii', 'f441.ii')

    def check_mapped_runs(self, runs):
        for number, batch, units, owners in runs:
            self.assertEqual(BATCH[number], batch)
            pending = {str(batch): dict(staged=units, unique=sorted(owners))}
            staged = {k: dict(batch=batch, products=['options.h']) for k in units}
            for product, key in owners.items():
                staged[key]['products'].append(product)
            common = ['auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h']
            used = {k: common + staged[k]['products'] for k in units}
            row = dict(batch=batch, used=used)
            check_mapped_batch(number, row, pending, staged)
            for product, key in owners.items():
                peer = next(k for k in units if k != key)
                moved = {**used, key: common + ['options.h'], peer: used[peer] + [product]}
                self.assertRaises(ValueError, check_mapped_batch, number, dict(row, used=moved), pending, staged)
                staged[peer]['products'].append(product)
                extra = {**used, peer: used[peer] + [product]}
                self.assertRaises(ValueError, check_mapped_batch, number, dict(row, used=extra), pending, staged)
                staged[peer]['products'].pop()

    def test_mapped_runs_186_to_191(self):
        self.check_mapped_runs([
            (186, 75, ['f059.ii', 'f140.ii', 'f161.ii', 'f248.ii'],
             {'gt-cgraphclones.h': 'f059.ii'}),
            (187, 89, ['f089.ii', 'f249.ii', 'f396.ii', 'f451.ii'],
             {'gt-cp-mangle.h': 'f089.ii'}),
            (188, 92, ['f094.ii', 'f141.ii', 'f146.ii', 'f276.ii'],
             {'gt-cp-pt.h': 'f094.ii'}),
            (189, 93, ['f097.ii', 'f134.ii', 'f139.ii', 'f315.ii'],
             {'gt-cp-rtti.h': 'f097.ii', 'gt-explow.h': 'f139.ii'}),
            (190, 95, ['f100.ii', 'f136.ii', 'f343.ii', 'f454.ii'],
             {'gt-cp-tree.h': 'f100.ii', 'gt-emit-rtl.h': 'f136.ii'}),
            (191, 107, ['f173.ii', 'f384.ii', 'f418.ii', 'f444.ii'],
             {'gt-tree-nested.h': 'f384.ii', 'gt-tree-vect-generic.h': 'f444.ii'}),
        ])

    def test_mapped_runs_192_to_198(self):
        self.check_mapped_runs([
            (192, 53, ['f006.ii', 'f113.ii', 'f151.ii', 'f232.ii', 'f438.ii'],
             {'gt-dbxout.h': 'f113.ii', 'gt-gcse.h': 'f151.ii'}),
            (193, 57, ['f013.ii', 'f131.ii', 'f231.ii', 'f234.ii', 'f381.ii'],
             {'gt-c-family-c-cppbuiltin.h': 'f013.ii', 'gt-dwarf2asm.h': 'f131.ii'}),
            (194, 59, ['f016.ii', 'f102.ii', 'f106.ii', 'f111.ii', 'f268.ii'],
             {'gt-cp-typeck2.h': 'f102.ii'}),
            (195, 61, ['f023.ii', 'f125.ii', 'f257.ii', 'f285.ii', 'f390.ii'],
             {'gt-c-family-c-pragma.h': 'f023.ii', 'gt-dojump.h': 'f125.ii'}),
            (196, 70, ['f045.ii', 'f056.ii', 'f130.ii', 'f395.ii', 'f427.ii'],
             {'gt-cfgrtl.h': 'f056.ii', 'gt-tree-ssa-address.h': 'f395.ii'}),
            (197, 71, ['f053.ii', 'f086.ii', 'f176.ii', 'f237.ii', 'f336.ii'],
             {'gt-cp-lambda.h': 'f086.ii'}),
            (198, 80, ['f070.ii', 'f091.ii', 'f270.ii', 'f442.ii', 'f471.ii'],
             {'gt-cp-constexpr.h': 'f070.ii', 'gt-cp-name-lookup.h': 'f091.ii'}),
        ])

    def test_mapped_runs_199_to_205(self):
        self.check_mapped_runs([
            (199, 82, ['f072.ii', 'f244.ii', 'f288.ii', 'f354.ii', 'f389.ii'],
             {'gt-cp-cp-gimplify.h': 'f072.ii', 'gt-tree-phinodes.h': 'f389.ii'}),
            (200, 90, ['f092.ii', 'f108.ii', 'f272.ii', 'f305.ii', 'f437.ii'],
             {'gt-cselib.h': 'f108.ii'}),
            (201, 96, ['f103.ii', 'f157.ii', 'f322.ii', 'f367.ii', 'f368.ii'],
             {'gt-cp-vtable-class-hierarchy.h': 'f103.ii', 'gt-gimple-expr.h': 'f157.ii'}),
            (202, 100, ['f132.ii', 'f269.ii', 'f306.ii', 'f319.ii', 'f378.ii'],
             {'gt-dwarf2cfi.h': 'f132.ii'}),
            (203, 110, ['f190.ii', 'f261.ii', 'f320.ii', 'f345.ii', 'f362.ii'],
             {'gt-targhooks.h': 'f362.ii'}),
            (204, 115, ['f258.ii', 'f265.ii', 'f328.ii', 'f355.ii', 'f439.ii'],
             {'gt-stor-layout.h': 'f355.ii'}),
            (205, 116, ['f294.ii', 'f339.ii', 'f392.ii', 'f419.ii', 'f455.ii'],
             {'gt-tree-profile.h': 'f392.ii', 'gt-ubsan.h': 'f455.ii'}),
        ])

    def test_mapped_runs_206_to_212(self):
        self.check_mapped_runs([
            (206, 84, ['f074.ii', 'f164.ii', 'f171.ii', 'f300.ii', 'f356.ii', 'f429.ii'],
             {'gt-cp-cp-objcp-common.h': 'f074.ii'}),
            (207, 85, ['f077.ii', 'f082.ii', 'f310.ii', 'f335.ii', 'f433.ii', 'f465.ii'],
             {'gt-cp-except.h': 'f082.ii', 'gt-vtable-verify.h': 'f465.ii'}),
            (208, 88, ['f087.ii', 'f088.ii', 'f296.ii', 'f317.ii', 'f385.ii', 'f417.ii'],
             {'gt-cp-lex.h': 'f087.ii'}),
            (209, 94, ['f098.ii', 'f114.ii', 'f172.ii', 'f195.ii', 'f198.ii', 'f340.ii'],
             {'gt-hsa-common.h': 'f195.ii'}),
            (210, 36, ['f019.ii', 'f046.ii', 'f063.ii', 'f127.ii', 'f185.ii', 'f192.ii', 'f278.ii'],
             {'gt-godump.h': 'f185.ii'}),
            (211, 37, ['f201.ii', 'f253.ii', 'f255.ii', 'f279.ii', 'f332.ii', 'f334.ii', 'f424.ii'],
             {'gt-lists.h': 'f255.ii'}),
            (212, 32, ['f116.ii', 'f155.ii', 'f318.ii', 'f358.ii', 'f359.ii', 'f375.ii', 'f376.ii', 'f382.ii', 'f450.ii', 'f468.ii'],
             {'gt-stringpool.h': 'f358.ii', 'gt-tree-iterator.h': 'f382.ii'}),
        ])

    def test_two_mapped_products(self):
        units = ['f012.ii', 'f183.ii', 'f323.ii', 'f453.ii']
        products = ['gt-c-family-c-common.h', 'gt-tree.h']
        pending = {'56': dict(staged=units, unique=products)}
        common = ['auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h']
        staged = {k: dict(batch=56, products=['options.h']) for k in units}
        for key, product in zip(units[::3], products):
            staged[key]['products'].append(product)
        used = {k: common + staged[k]['products'] for k in units}

        def check(inputs, batch=56):
            check_mapped_batch(182, dict(batch=batch, used=inputs), pending, staged)

        check(used)
        self.assertRaises(ValueError, check, used, 58)
        self.assertRaises(ValueError, check, {**used, 'f000.ii': common})
        for key, names in used.items():
            self.assertRaises(ValueError, check, {k: v for k, v in used.items() if k != key})
            for name in names:
                self.assertRaises(ValueError, check, {**used, key: [v for v in names if v != name]})
            for product in products:
                self.assertRaises(ValueError, check, {**used, key: names + [product]})

    def test_cp_init_batch(self):
        self.check_batch(181, 55, 'gt-cp-init.h', 'f085.ii', 'f011.ii', 'f050.ii', 'f256.ii')

    def check_batch(self, number, batch, product, consumer, *peers):
        common = ['auto-host.h', 'config.h', 'gmp.h', 'gtype-desc.h', 'c++config.h']
        used = {key: common for key in peers}
        used[consumer] = common + [product]
        self.assertEqual(BATCH[number], batch)
        row = dict(batch=batch, used=used)
        check_sdk_batch(number, row)
        self.assertRaises(ValueError, check_sdk_batch, number, dict(row, batch=67))
        self.assertRaises(ValueError, check_sdk_batch, 175, row)
        for key, names in used.items():
            missing = {k: v for k, v in used.items() if k != key}
            self.assertRaises(ValueError, check_sdk_batch, number, dict(row, used=missing))
            for name in names:
                changed = {**used, key: [n for n in names if n != name]}
                self.assertRaises(ValueError, check_sdk_batch, number, dict(row, used=changed))
        for peer in peers:
            extra = {**used, peer: used[consumer]}
            self.assertRaises(ValueError, check_sdk_batch, number, dict(row, used=extra))
