"""Check stable batch selection and configuration inputs."""
import unittest
from toolchain_config_inventory import version_header
from toolchain_consume import BATCH, select_batches


class ConsumerRoutes(unittest.TestCase):
    def setUp(self):
        self.routes = dict(routes={'a': [64], 'b': [69], 'c': [69], 'd': [64, 69], 'e': [1]},
                           pending={'69': dict(unique=['b', 'c']), '64': dict(unique=['a'])})
        self.prior = dict(generated=['e', 'd'])

    def test_order(self):
        self.assertEqual(select_batches(self.routes, self.prior), [69, 64])
        del self.routes['routes']['c']
        self.routes['pending']['69']['unique'].remove('c')
        self.assertEqual(select_batches(self.routes, self.prior), [64, 69])
        self.assertEqual([BATCH[158], BATCH[159]], [64, 69])

    def test_collision(self):
        self.routes['pending']['64']['unique'].append('b')
        self.assertRaises(ValueError, select_batches, self.routes, self.prior)

    def test_missing(self):
        del self.routes['pending']['69']
        self.assertRaises(ValueError, select_batches, self.routes, self.prior)

    def test_version(self):
        data = version_header(b'9.5.0\n')
        self.assertEqual(len(data.splitlines()), 4)
        self.assertIn(b'MINOR 5\n', data)
        for bad in (b'9.5', b'9.5.0\n1', b'9.5.x', b'9..0'):
            self.assertRaises(ValueError, version_header, bad)
