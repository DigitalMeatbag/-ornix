"""Make probe transport, exact fixture proofs and script boundary inventory."""
import os
import unittest
from glyph import normalize
from toolchain_as import read_bytes, elf_record
from toolchain_evidence import Image
from toolchain_make_probe import BAD, fixture_source, fixture_proofs, parse_status, steps
from toolchain_script_profile import sites, contract


class ProbeInputs(unittest.TestCase):
    def test_status_transport_rejects_duplicates_and_incomplete_sets(self):
        data=''.join('%d 2\n'%i for i in range(len(BAD))).encode()
        self.assertEqual(parse_status(data),dict.fromkeys(range(10),2))
        for bad in (data+b'0 2\n',data[:-4],data+b'10 2\n',data.replace(b'0 2',b'00 2'),b''):
            self.assertRaises(ValueError,parse_status,bad)

    def test_invalid_payloads_are_numeric_and_recipe_is_canonical(self):
        source=fixture_source()
        self.assertEqual(normalize(source),source)
        source.decode('utf-8')
        self.assertEqual(BAD[3][1][8191:8193],bytes([116,104]))
        for i,(_,data,_) in enumerate(BAD):
            vector=('static const unsigned char c%d[] = {%s};'%(i,','.join(str(v) for v in data))).encode()
            self.assertIn(vector,source)
        self.assertEqual(len(steps({})),17)

    def test_source_anchor_reconstruction_and_missing_site(self):
        data=b'first\n'+bytes([116,104])+b'ird anchor\nlast\n'
        found=sites(data,['þird anchor'])[0]
        self.assertEqual(found['occurrences'],1)
        self.assertEqual(found['sites'][0]['line'],2)
        self.assertIn('þird anchor',found['sites'][0]['canonical_context'])
        self.assertRaises(ValueError,sites,data,['missing anchor'])
        self.assertRaises(UnicodeDecodeError,sites,bytes([255]),['anchor'])

    def test_design_cannot_enable_utilities(self):
        plan=contract()
        for key in ('enabled','can_install','enforcement_implemented'):
            self.assertIs(plan[key],False)
        self.assertIn('process pipes',plan['awk']['denied'])
        self.assertIn('script file reads/writes',plan['sed']['denied'])


@unittest.skipUnless(os.environ.get('GLYPH_AS_FIXTURES'),'Retained native artifact is needed')
class NativeFixtureProof(unittest.TestCase):
    def test_exact_arrays_pass_and_unrelated_payload_mutation_fails(self):
        data=read_bytes(os.environ['GLYPH_AS_FIXTURES']+'/makeprobe-140-32/guest/artifacts/fixtures')
        records=fixture_proofs(data)
        self.assertEqual(len(records),4)
        self.assertTrue(elf_record('fixtures',data,2,[],records)['passed'])
        image=Image(data)
        changed=bytearray(data)
        changed[image.offset(image.symbol('c0'))]=ord('!')
        changed=bytes(changed)
        self.assertEqual(len(fixture_proofs(changed)),3)
        self.assertFalse(elf_record('fixtures',changed,2,[],fixture_proofs(changed))['passed'])


if __name__=='__main__':
    unittest.main()
