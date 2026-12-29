"""Pinned machine products and consumer coverage."""
import unittest
from toolchain_consume import BATCH
import toolchain_machine_inputs as machine


class MachineProducts(unittest.TestCase):
    def test_routes(self):
        self.assertEqual({BATCH[i] for i in range(235, 244)}, set(machine.FOCUS))
        products = [k for _, names in machine.RUNS.values() for k in names]
        self.assertEqual(len(products), 19)
        self.assertEqual(len(set(products)), 19)
        required = {k for names in machine.FOCUS.values() for k in names}
        self.assertEqual(required, {k for k in products if k[-2:] == '.c'} | {'insn-target-def.h'})

    def test_actual_consumption(self):
        names = {'insn-target-def.h', 'insn-constants.h'}
        targets = {'a': dict(product='insn-target-def.h', artifact='rtl-222-86/guest/artifacts/insn-target-def.h'),
                   'b': dict(product='insn-constants.h', artifact='machine-214-76/guest/artifacts/insn-constants.h')}
        row = dict(targets=targets, batch=121, used={'f202.ii': sorted(names)})
        expected = names, {'f202.ii'}
        machine.check(row, expected)
        self.assertEqual(row['machine_index'], machine.INDEX)
        for bad in (dict(used={'f202.ii': []}), dict(used={'x': sorted(names)}),
                    dict(targets={'a': targets['a']}), dict(batch=35)):
            self.assertRaises(ValueError, machine.check, {**row, **bad}, expected)
