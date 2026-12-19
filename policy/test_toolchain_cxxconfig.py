"""Exercise ordered SDK substitutions and rejection before publication."""
import os
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which('gcc'),'A C compiler is needed')
class SDKGenerator(unittest.TestCase):
    def test_ordered_replacement_filter_and_rejected_input(self):
        tmp=tempfile.TemporaryDirectory()
        try:
            root=__file__.rsplit(os.sep,2)[0]
            source=open(root+'/guest/cxxconfig.c',encoding='utf-8').read().replace('/src/repro/',tmp.name+'/')
            f=open(tmp.name+'/gen.c','w',encoding='utf-8');f.write(source);f.close()
            settings='static const char *const keys[]={"ONE","TWO"};\nstatic const char *const values[]={"TWO","DONE"};\nstatic const char *const config_keys[]={"HAVE_"};\nstatic const char *const config_values[]={"_GLIBCXX_HAVE_"};\n#define COUNT 2\n#define CONFIG_COUNT 1\n'
            f=open(tmp.name+'/settings.h','w');f.write(settings);f.close()
            exe=tmp.name+'/gen'
            subprocess.run(['gcc','-O2','-I'+tmp.name,'-I'+root+'/guest',tmp.name+'/gen.c','-o',exe],check=True,capture_output=True)
            f=open(tmp.name+'/template.in','wb');f.write(b'ONE\n');f.close()
            good=b'#define HAVE_X 1\n#define _GLIBCXX_LONG_DOUBLE_COMPAT 1\n'
            for data,valid in [(good,True),(good+bytes([0]),False),(good+bytes([255]),False)]:
                f=open(tmp.name+'/config.in','wb');f.write(data);f.close()
                result=subprocess.run([exe],capture_output=True)
                self.assertEqual(result.returncode,0 if valid else 2)
                self.assertEqual(result.stdout,b'DONE\n#define _GLIBCXX_HAVE_X 1\n\n#endif // _GLIBCXX_CXX_CONFIG_H\n' if valid else b'')
        finally:tmp.cleanup()


if __name__=='__main__':unittest.main()
