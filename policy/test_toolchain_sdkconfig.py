"""Private SDK definition replay preserves empty and repeated answers."""
import os,shutil,subprocess,tempfile,unittest


@unittest.skipUnless(shutil.which('gcc'),'A C compiler is needed')
class SDKReplay(unittest.TestCase):
    def test_actual_guest_replay_and_conflict_rejection(self):
        tmp=tempfile.TemporaryDirectory()
        try:
            root=__file__.rsplit(os.sep,2)[0];exe=tmp.name+'/replay'
            subprocess.run(['gcc','-O2',root+'/guest/sdkconfig.c','-o',exe],check=True,capture_output=True)
            data=b'A 1\nA 1\nEMPTY \n\n#undef A\n#undef EMPTY\n#undef MISSING\n'
            result=subprocess.run([exe],input=data,capture_output=True)
            self.assertEqual(result.returncode,0)
            self.assertEqual(result.stdout,b'/* config.h.  Generated from config.h.in by configure.  */\n#define A 1\n#define EMPTY \n/* #undef MISSING */\n')
            bad=subprocess.run([exe],input=b'A 1\nA 2\n\n#undef A\n',capture_output=True)
            self.assertEqual(bad.returncode,2);self.assertEqual(bad.stdout,b'')
        finally:tmp.cleanup()


if __name__=='__main__':unittest.main()
