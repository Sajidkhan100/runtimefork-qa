import json, unittest
from runtimefork.core import Retrieval,VERSIONS
class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.engine=Retrieval()
    def test_size(self): self.assertGreater(len(self.engine.index),10000)
    def test_specified_old(self): self.assertFalse(self.engine.answer('itertools.batched','3.11')['indexed'])
    def test_specified_new(self): self.assertTrue(self.engine.answer('itertools.batched','3.12')['indexed'])
    def test_clarify(self): self.assertEqual(self.engine.answer('Where is itertools.batched documented?')['status'],'clarify_version')
    def test_stable(self): self.assertEqual(self.engine.answer('math.isqrt')['status'],'answered')
    def test_tombstone(self):
        r=self.engine.answer('distutils','3.12')
        self.assertFalse(r['indexed']); self.assertTrue(r['versions']['3.12']['removed']); self.assertIn('distutils.html',r['versions']['3.12']['citation'])
    def test_old_removed_module(self): self.assertTrue(self.engine.answer('distutils','3.11')['indexed'])
    def test_citation(self): self.assertIn('/3.12/library/itertools.html#itertools.batched',self.engine.answer('itertools.batched','3.12')['versions']['3.12']['citation'])
    def test_all_versions(self): self.assertEqual(tuple(self.engine.answer('itertools.batched')['versions']),VERSIONS)
    def test_case_exact(self): self.assertEqual(self.engine.answer('asyncio.timeout')['symbol'],'asyncio.timeout')
    def test_ambiguous(self): self.assertEqual(self.engine.answer('math.isqrt and math.prod')['status'],'ambiguous_symbol')
    def test_unknown(self): self.assertEqual(self.engine.answer('not_existing_api_xyz')['status'],'unknown_symbol')
    def test_invalid(self):
        for q,v in [(None,None),('',None),('x'*301,None),('math.isqrt','2.7')]:
            with self.assertRaises(ValueError): self.engine.answer(q,v)
    def test_baseline(self): self.assertEqual(self.engine.answer('itertools.batched','3.10','latest')['selected_version'],'3.14')
    def test_no_user_execution(self): self.assertEqual(self.engine.answer('__import__("os").system("ls")')['status'],'unknown_symbol')
if __name__=='__main__': unittest.main()
