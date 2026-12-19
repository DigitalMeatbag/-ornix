"""GMP answer substitutions must be exact, complete and single pass."""
import json
import unittest
from toolchain_gmp_header import KEYS,project


class GMPHeader(unittest.TestCase):
    def test_substitution_and_rejection(self):
        keys=sorted(KEYS)
        template=b' '.join(b'@'+k+b'@' for k in keys)
        status=b'\n'.join(b'S["'+k+b'"]='+json.dumps('v'+str(i)).encode() for i,k in enumerate(keys))
        result,answers=project(template,status)
        self.assertEqual(result,b' '.join(answers[k] for k in keys))
        for bad in (status.split(b'\n',1)[1],status+b'\n'+status.splitlines()[0]):
            self.assertRaises(ValueError,project,template,bad)
        self.assertRaises(ValueError,project,template+b' @EXTRA@',status)
        value=status.replace(b'"v0"',json.dumps('@CC@').encode())
        self.assertIn(b'@CC@',project(template,value)[0])


if __name__=='__main__':unittest.main()
