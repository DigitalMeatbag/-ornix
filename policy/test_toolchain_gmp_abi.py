"""Keep standard GMP decisions separate from inherited compiler choices."""
import unittest
from unittest.mock import patch
import toolchain_gmp_abi as abi
import toolchain_gmp_guest as guest
from toolchain_gmp_header import KEYS


class StandardABI(unittest.TestCase):
    def test_choices(self):
        cmd = '--host=none-pc-linux-musl --enable-static --disable-shared'
        args = abi.choices(cmd)
        self.assertEqual(args, [abi.HOST, '--disable-shared', '--disable-nails'])
        for extra in ('--enable-nails', '--enable-shared', '--disable-static', '--host=powerpc'):
            self.assertRaises(ValueError, abi.choices, cmd + ' ' + extra)
        self.assertRaises(ValueError, abi.choices, cmd.replace('none', 'powerpc'))
        rows = guest.steps(dict(probe=dict(arguments=args)))
        self.assertEqual(rows[3:], [guest.steps()[0][:1] +
                         [guest.steps()[0][1].replace('-I/src/repro', '-I.'), 'gmpgen cc.log']] + guest.steps()[1:])
        self.assertIn('> settings.h', rows[2][1])
        self.assertEqual(guest.steps(dict(number=166)), guest.steps())

    def test_no_inherited_results(self):
        template = b'\n' * 143 + b'typedef unsigned long int\tmp_limb_t;\n'
        answers = dict.fromkeys(KEYS, b'forbidden')
        answers.update({b'CC': b'compiler', b'CFLAGS': b'-O2'})
        data = abi.options(template, answers)
        self.assertNotIn(b'forbidden', data)
        self.assertIn(b'-O2', data)
        self.assertRaises(ValueError, abi.options, template.replace(b'long', b'short'), answers)

    @patch.object(abi, 'elf_record', return_value=dict(passed=True))
    def test_audit(self, elf):
        info = dict(settings=abi.sha(b'answers'), inherited=['CC', 'CFLAGS'])
        files = {'abi': b'', 'settings.h': b'answers', 'abi.log': b'', 'invalid.log': b''}
        self.assertEqual(abi.audit(info, files)['inherited'], info['inherited'])
        for key in ('abi.log', 'invalid.log', 'settings.h'):
            self.assertRaises(ValueError, abi.audit, info, {**files, key: b'changed'})
        elf.return_value = dict(passed=False)
        self.assertRaises(ValueError, abi.audit, info, files)
