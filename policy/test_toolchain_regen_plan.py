"""Guarded filename provenance and option-regeneration plans."""
import unittest

from toolchain_regen_plan import trim_name, comment_changes, option_inputs


class RegenerationPlan(unittest.TestCase):
    def test_trim_uses_actual_common_directory(self):
        self.assertEqual(trim_name('/work/seed/input/gcc/gcc/machmode.def', '/work/seed/host/tmp.cc'),
                         'input/gcc/gcc/machmode.def')
        self.assertEqual(trim_name('../../tree/gcc/machmode.def', '../../tree/gcc/errors.c'), 'machmode.def')
        self.assertEqual(trim_name('/a/gcc/file.def', '/a/gcconfig/errors.c'), 'gcc/file.def')
        self.assertEqual(trim_name('file.def', 'errors.c'), 'file.def')
        self.assertRaises(ValueError, trim_name, 'a\\b', 'a/b')

    def test_comment_model_does_not_hide_code_or_line_changes(self):
        old = b'E_FOO, /* input/gcc/gcc/machmode.def:189 */\n'
        new = b'E_FOO, /* machmode.def:189 */\n'
        mapping = {'input/gcc/gcc/machmode.def': 'machmode.def'}
        self.assertEqual(comment_changes(old, new, mapping)[0]['source_line'], 189)
        for bad in (new.replace(b'E_FOO', b'E_BAR'), new.replace(b':189', b':190'), new + b'\n'):
            self.assertRaises(ValueError, comment_changes, old, bad, mapping)
        self.assertRaises(ValueError, comment_changes, old, new, {})

    def test_recorded_option_inputs_are_ordered_and_bounded(self):
        prefix = '/seed/input/gcc-9.5.0/gcc/'
        script = (b'opt-ga' + bytes([116, 104]) + b'er.awk').decode()
        start = 'awk -f ' + prefix + script + ' '
        line = start + prefix + 'common.opt ' + prefix + 'config/linux.opt > tmp-optionlist\r\n'
        self.assertEqual(option_inputs(line, '/seed'), ['common.opt', 'config/linux.opt'])
        self.assertEqual(option_inputs('LC_ALL=C ; export LC_ALL ; \\\n' + line, '/seed'), ['common.opt', 'config/linux.opt'])
        for value in ('../escape.opt', 'common.opt;id'):
            self.assertRaises(ValueError, option_inputs, line.replace('common.opt', value), '/seed')
        self.assertRaises(ValueError, option_inputs, line + line, '/seed')
        self.assertRaises(ValueError, option_inputs, line.replace('config/linux.opt', 'common.opt'), '/seed')
        self.assertRaises(ValueError, option_inputs, line.replace(prefix + 'common.opt', '/outside/common.opt'), '/seed')


if __name__ == '__main__':
    unittest.main()
