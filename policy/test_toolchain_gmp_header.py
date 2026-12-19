"""GMP answer substitutions must be exact, complete and single pass."""
import json
import os
import shutil
import subprocess
import tempfile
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


@unittest.skipUnless(shutil.which('gcc'),'A C compiler is needed')
class GMPGuest(unittest.TestCase):
    def test_private_generator_validates_before_publication(self):
        tmp=tempfile.TemporaryDirectory()
        try:
            root=__file__.rsplit(os.sep,2)[0]
            keys=sorted(KEYS)
            values=['v'+str(i) for i in range(8)]
            settings='static const char *const keys[] = {'+','.join(json.dumps(k.decode()) for k in keys)+'};\n'
            settings+='static const char *const values[] = {'+','.join(json.dumps(v) for v in values)+'};\n'
            f=open(tmp.name+'/settings.h','w');f.write(settings);f.close()
            exe=tmp.name+'/gen'
            subprocess.run(['gcc','-O2','-I'+tmp.name,'-I'+root+'/guest',root+'/guest/gmp-header.c','-o',exe],check=True,capture_output=True)
            template=b' '.join(b'@'+k+b'@' for k in keys)
            file=tmp.name+'/template'
            bad=[template+b'@UNKNOWN@',template+b'@',template+b'\0',template+bytes([255]),template[:-4],b'x'*131072]
            for data,good in [(template,True)]+[(v,False) for v in bad]:
                f=open(file,'wb');f.write(data);f.close()
                result=subprocess.run([exe,file],capture_output=True)
                self.assertEqual(result.returncode,0 if good else 2)
                self.assertEqual(result.stdout,' '.join(values).encode() if good else b'')
        finally:tmp.cleanup()


if __name__=='__main__':unittest.main()
