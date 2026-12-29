"""Paired configuration probes must preserve every staged byte."""
import unittest
from unittest.mock import patch
from toolchain_consume import BATCH
import toolchain_config_consumers as config


class ConfigurationConsumers(unittest.TestCase):
    def setUp(self):
        self.files = {}
        self.products = {}
        self.selection = dict(used={'unit': ['auto-host.h', 'gmp.h']}, targets={})
        for key in (config.HEADER, config.LIMB):
            name = key.split('/')[-1]
            data = name.encode()
            prefix = b'#line 1 "header"\n'
            self.files[key] = prefix + data
            self.products[key] = dict(data=data, name=name, artifact='new/' + name)
            self.selection['targets'][key] = dict(product=name, artifact='old/' + name,
                native_sha256=config.sha(data), projected_sha256=config.sha(prefix + data),
                prefix_bytes=len(prefix))

    def test_routes(self):
        self.assertEqual(set(config.ROUTES), {257, 258, 259})
        for number, (prior, attempt, index, pin) in config.ROUTES.items():
            self.assertEqual(BATCH[number], BATCH[prior])
            self.assertEqual((attempt, index), (107, 65) if prior == 250 else (105, 63))
            self.assertEqual(len(pin), 64)

    def test_preserves_projection(self):
        old = self.files.copy()
        config.replace(self.selection, self.files, self.products)
        self.assertEqual(self.files, old)
        for key, row in self.selection['targets'].items():
            self.assertEqual(row['artifact'], self.products[key]['artifact'])

    def test_fail_closed(self):
        targets = self.selection['targets']
        for key in targets:
            for field in ('product', 'native_sha256', 'projected_sha256', 'prefix_bytes'):
                changed = {**targets, key: {**targets[key], field: None}}
                self.assertRaises(ValueError, config.replace, dict(self.selection, targets=changed),
                                  self.files, self.products)
        self.products[config.LIMB]['data'] = b'changed'
        self.assertRaises(ValueError, config.replace, self.selection, self.files, self.products)
        self.assertEqual(targets[config.HEADER]['artifact'], 'old/auto-host.h')

    def test_missing_user(self):
        self.selection['used']['second'] = ['gmp.h']
        self.assertRaises(ValueError, config.replace, self.selection, self.files, self.products)

    @patch.object(config, 'manifest')
    @patch.object(config, 'plan')
    def test_baseline(self, plan, manifest):
        manifest.side_effect = [{'sha256': {'consume-247-105/inputs/projections.json': 'pin'}}, {}]
        plan.return_value = dict(consumption=self.selection), self.files
        self.assertRaises(ValueError, config.replay, 'base', 257, 120)
