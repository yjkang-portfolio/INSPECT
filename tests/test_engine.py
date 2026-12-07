import unittest,tempfile
from pathlib import Path
import engine as e
class Test(unittest.TestCase):
    def test_sample(self):
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)/'test.db'; s=e.inspect(e.sample(),db)
            self.assertEqual(s['total'],100); self.assertEqual(s['passed']+s['failed'],100)
            self.assertEqual(len(e.failed(100,db)),s['failed']); self.assertEqual(e.inspect(e.sample(),db),s)
    def test_rules(self):
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)/'test.db'; s=e.inspect('product_id,name,category,price,certificate\nA,,전기용품,-1,\nA,ok,생활용품,100,x\nB,ok,생활용품,100,x\n',db)
            self.assertEqual(s,{'total':3,'passed':1,'failed':2}); self.assertEqual(sum(x['count'] for x in e.errors(db)),5)
    def test_schema(self):
        with self.assertRaises(ValueError): e.inspect('wrong\n1')
