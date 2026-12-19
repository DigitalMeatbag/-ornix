"""Inherited stdint branch and recipe structure must be explicit."""
import unittest
from toolchain_stdint import derive


class StdintRecipe(unittest.TestCase):
    def test_selector_uses_file_identifier_not_inventory_position(self):
        from toolchain_consume import BATCH
        from toolchain_preprocess import BATCHES
        self.assertIn(120,BATCHES[BATCH[169]])

    def test_exact_recipe_and_answer_guards(self):
        answers={'GCC':'yes','acx_cv_header_stdint':'stdint.h','ac_cv_type_u_int32_t':'',
                 'ac_cv_type_uint64_t':'yes','ac_cv_type_int_least32_t':'yes',
                 'ac_cv_type_int_fast32_t':'yes','ac_cv_type_uintmax_t':'yes'}
        import json
        prefix='\n'.join(k+'='+json.dumps(v) for k,v in answers.items())+'\n"gstdint.h":C)\n'
        block="sed 's/^ *//' >> tmp-stdint.h <<EOF\n  #define X 1\nEOF\n"
        data=(prefix+block*14).encode()
        parts,body=derive(data)
        self.assertEqual(len(parts),14)
        self.assertEqual(body,b'#define X 1\n#include <stdint.h>\n'+b'#define X 1\n'*4)
        for bad in (data.replace(b'GCC="yes"',b'GCC="no"'),data+block.encode(),data.replace(b'ac_cv_type_uint64_t="yes"',b'')):
            self.assertRaises(ValueError,derive,bad)


    def test_banner_binding_preserves_artifacts_and_rejects_body_changes(self):
        from toolchain_consume import bind
        from toolchain_as import sha
        import copy
        reference=b'/* old */\n#define X 1\n';native=b'/* new */\n#define X 1\n'
        original=b'#line 1 "original"\n'+reference
        source={'projections':[{'file':'h','sha256':sha(original),'origins':[{'original':'/r/header','original_sha256':'pin'}]}],
                'preprocess':{'u':{'dependencies':['h'],'source':'u.c'}}}
        products={'header':{'name':'gstdint.h','artifact':'native','original':'pin','data':native,'banner_reference':reference,'banner_audit':'bound'}}
        files={'h':original}
        result=bind(copy.deepcopy(source),files,'/r',products,{'u':['gstdint.h']})
        self.assertEqual(files['h'],b'#line 1 "original"\n'+native)
        self.assertEqual(original,b'#line 1 "original"\n'+reference)
        bad=copy.deepcopy(products);bad['header']['data']=native.replace(b'X 1',b'X 2')
        self.assertRaises(ValueError,bind,copy.deepcopy(source),{'h':original},'/r',bad,{'u':['gstdint.h']})
        bad=copy.deepcopy(products);bad['header']['name']='else.h'
        self.assertRaises(ValueError,bind,copy.deepcopy(source),{'h':original},'/r',bad,{'u':['gstdint.h']})


if __name__=='__main__':unittest.main()
