"""Differential strict UTF-8 gate tests and guarded retained-source edits."""
import os
import asyncio
import random
import shutil
import struct
import subprocess
import tempfile
import unittest
from toolchain_cc1 import transport_batches, rebuild
from glyph import normalize
from toolchain_make_build import splice, cases, harness


class MakeEdits(unittest.TestCase):
    def test_exact_once_splices_fail_closed(self):
        self.assertEqual(splice(b'one anchor end','anchor','new'),b'one new end')
        self.assertRaises(ValueError,splice,b'anchor anchor','anchor','new')
        self.assertRaises(ValueError,splice,b'changed','anchor','new')

    def test_native_make_exports_are_complete_and_serial_bounded(self):
        files={'unit%d.o'%i for i in range(120)} | {'log%d.log'%i for i in range(120)}
        groups=transport_batches(files)
        self.assertGreater(len(groups),1)
        self.assertEqual([n for g in groups for n in g],sorted(files))
        self.assertTrue(all(len(' '.join(g).encode())<=780 for g in groups))
        self.assertRaises(ValueError,transport_batches,['þ'*351])
        calls=[]
        async def check(key,command,*args):
            calls.append((key,command))
            return b'STEP_OK\n'
        recipe=[['FIXTURE',':',' '.join(sorted(files))]]
        pkg={'resolved':{},'cc1_stage':'native make rebuild','steps':recipe}
        result=asyncio.run(rebuild(pkg,check))
        exports=[cmd for key,cmd in calls if key=='TRANSPORT']
        self.assertTrue(all(len(c.encode())<900 for c in exports))
        self.assertEqual(result,files|{'build.log','status.log'})
        sent=[n for c in exports for n in c.split('./evidence ',1)[1].split()]
        self.assertEqual(sent,sorted(result))

    def test_matrix_and_generated_source_are_canonical(self):
        data=harness()
        self.assertEqual(normalize(data),data)
        self.assertNotIn(bytes([255]),data)
        self.assertTrue(any(r['mode']=='effect' for r in cases()))
        self.assertTrue(any(r['offset']==8191 and r['good'] for r in cases()))


@unittest.skipUnless(shutil.which('gcc'),'A host C compiler is needed')
class StrictMakeText(unittest.TestCase):
    def test_snapshot_eof_refill_and_rejected_prefix_never_publish(self):
        root=tempfile.TemporaryDirectory()
        try:
            here=__file__.rsplit(os.sep,2)[0]
            shutil.copyfile(here+'/guest/make-utf8.h',root.name+'/glyph-text.h')
            code=r"""#include <stdio.h>
#include <stdlib.h>
#define fatal 0
#define NILF 0
#define _(s) s
#define O(a,b,s) do { fputs(s,stderr); exit(2); } while (0)
#include "make-source.h"
int main(void) {
    FILE *f=glyph_make_source(stdin);
    int c;
    while ((c=fgetc(f))!=EOF) putchar(c);
    return ferror(f) || fclose(f);
}
"""
            file=root.name+'/snapshot.c';f=open(file,'w');f.write(code);f.close()
            exe=root.name+'/snapshot'
            subprocess.run(['gcc','-O2','-I'+here+'/guest','-I'+root.name,file,'-o',exe],check=True,capture_output=True)
            bad=[bytes.fromhex(v) for v in ['c3','e282','f09f92','ff','00','7468','5468','5448']]
            good=['þ','Þ','€','😀','tH','t','T',''].copy()
            for data,valid in [(v,False) for v in bad]+[(v.encode(),True) for v in good]:
                for offset in [0,8190,8191,8192,16384]:
                    text=b'#'+b'x'*offset+data
                    proc=subprocess.run([exe],input=text,capture_output=True)
                    self.assertEqual(proc.returncode,0 if valid else 2)
                    self.assertEqual(proc.stdout,text if valid else b'')
        finally:root.cleanup()

    def test_decoder_matches_independent_unicode_and_pair_rules(self):
        root=tempfile.TemporaryDirectory()
        try:
            here=__file__.rsplit(os.sep,2)[0]
            code=r"""#include <stdio.h>
#include <stdlib.h>
#include "make-utf8.h"
int main(void) {
    unsigned int n;
    unsigned char data[20000];
    while (fread(&n,4,1,stdin)==1) {
        unsigned char last=0;
        if (n>sizeof(data) || fread(data,1,n,stdin)!=n) return 3;
        putchar(glyph_text(data,n,&last)?'1':'0');
    }
    return ferror(stdin)?4:0;
}
"""
            file=root.name+'/gate.c';f=open(file,'w');f.write(code);f.close()
            exe=root.name+'/gate'
            subprocess.run(['gcc','-O2','-I'+here+'/guest',file,'-o',exe],check=True,capture_output=True)
            rng=random.Random(24)
            vectors=[bytes([i]) for i in range(256)]
            vectors += [bytes([i,j]) for i in range(256) for j in range(256)]
            vectors += [bytes(rng.randrange(256) for _ in range(rng.randrange(3,12))) for _ in range(3000)]
            vectors += [chr(i).encode() for i in [0x80,0x7ff,0x800,0xd7ff,0xe000,0xffff,0x10000,0x10ffff]]
            vectors += [b'x'*8191+bytes.fromhex(r['hex']) for r in cases()]
            expected=bytearray()
            for data in vectors:
                try:
                    data.decode('utf-8')
                    good=b'\0' not in data and normalize(data)==data
                except UnicodeDecodeError:good=False
                expected.extend(b'1' if good else b'0')
            stream=b''.join(struct.pack('<I',len(v))+v for v in vectors)
            got=subprocess.run([exe],input=stream,check=True,capture_output=True).stdout
            self.assertEqual(got,bytes(expected))
        finally:root.cleanup()


if __name__=='__main__':unittest.main()
