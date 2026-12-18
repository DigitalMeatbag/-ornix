"""Option stream and pinned script invocation regressions."""
import unittest
from toolchain_awk_replay import EXTRA, SCRIPTS, host_program, recipes
from toolchain_script_scope import option_order, FIXED
from toolchain_recipe import RECIPE, sha
from glyph import normalize
from toolchain_cc1 import fixed_generator


class Scripts(unittest.TestCase):
    def test_option_records_preserve_duplicates_and_reject_collisions(self):
        data = b'a\x1cx\na\x1cx\nb\x1cy\n'
        order = option_order(data, b'b\x1cy\na\x1cx\na\x1cx\n')
        self.assertEqual(order['displaced'], 2)
        self.assertFalse(order['identical'])
        self.assertRaises(ValueError, option_order, data, data[4:])
        self.assertRaises(ValueError, option_order, data, data[:-1])
        collision = bytes([116, 104, 10]) + 'þ\n'.encode()
        self.assertRaises(ValueError, option_order, collision, normalize(collision))

    def test_dispatch(self):
        self.assertFalse(fixed_generator(dict(recipe='build/genchecksum input')))
        self.assertFalse(fixed_generator(dict(recipe={})))
        self.assertTrue(fixed_generator(dict(recipe=dict(profile='pin', make='pin', canonical={}))))

    def test_ordered_programs(self):
        options = ['o%d.opt' % i for i in range(13)]
        jobs = recipes(options)
        self.assertEqual(jobs['optionlist'], ['-f', SCRIPTS[0]] + options)
        for i, name in enumerate(('options.c', 'options.h', 'options-save.c'), 3):
            self.assertEqual(jobs[name][:6], ['-f', SCRIPTS[1], '-f', SCRIPTS[2], '-f', SCRIPTS[i]])
        self.assertEqual(jobs['pass-instances.def'][-2:], ['passes.def', EXTRA])
        self.assertRaises(ValueError, recipes, options[:-1])
        self.assertRaises(ValueError, recipes, options[:-1] + options[:1])
        self.assertEqual(sha(RECIPE.encode()), FIXED)

    def test_host_builtin_projection(self):
        raw = b'v = leng' + bytes([116, 104]) + b' (x)'
        data = normalize(raw)
        self.assertEqual(host_program(data, raw), raw)
        self.assertRaises(ValueError, host_program, data + data, raw)
        self.assertRaises(ValueError, host_program, b'x' + data[4:], raw)
