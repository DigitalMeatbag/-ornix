"""Native generator input integrity and filename binding."""
import unittest

from toolchain_as import sha
from toolchain_consume import BATCH, project
from toolchain_gtype_inputs import insert


class GeneratorInputs(unittest.TestCase):
    def setUp(self):
        self.native = {}
        self.view = bytes([116, 104]) + b'is_obj'
        self.data = 'þis_obj'.encode()
        self.args = ['host/gt-x.h', 'gt-x.h', self.data, sha(self.view), self.view]

    def test_view(self):
        insert(self.native, *self.args)
        item = self.native['host/gt-x.h']
        self.assertEqual(item['data'], self.data)
        self.assertEqual(item['original'], sha(self.view))
        self.assertEqual(item['artifact'], 'gtype-153-44/guest/artifacts/out/gt-x.h')
        prefix = b'#line 1 "x"\n'
        self.assertEqual(project(prefix + self.data, item['data']), prefix + self.data)

    def test_changed_view(self):
        for i, value in ((2, self.data + b' '), (3, sha(self.data)), (4, self.data)):
            args = list(self.args)
            args[i] = value
            self.assertRaises(ValueError, insert, self.native, *args)
            self.assertFalse(self.native)

    def test_duplicate(self):
        insert(self.native, *self.args)
        for i in (0, 1):
            args = list(self.args)
            args[i] = 'duplicate.h'
            self.assertRaises(ValueError, insert, self.native, *args)

    def test_selection(self):
        self.assertEqual([BATCH[n] for n in (148, 149, 154, 155, 156, 157)], [35, 121, 91, 33, 83, 78])
