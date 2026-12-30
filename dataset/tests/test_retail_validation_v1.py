"""Positieve en negatieve integratietests voor centrale validatie."""
import copy
import unittest
from pathlib import Path
from retail_entities_v1 import read_config,generate_customers,generate_products
from retail_transactions_v1 import generate_orders,generate_all_order_items
from retail_validation_v1 import validate_retail
CFG=read_config(Path(__file__).with_name('RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'))

class ValidationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=[generate_customers(300,CFG),generate_products(80,CFG),generate_orders(1000,CFG),generate_all_order_items(1000,CFG)]
 def validate(self,data):return validate_retail(*data,CFG)
 def test_baseline_small(self):
  r=self.validate(self.data)
  self.assertTrue(r['passed'],r['issues'][:5]);self.assertEqual(r['record_counts']['orders'],1000)
 def test_duplicate_key(self):
  d=copy.deepcopy(self.data);d[2].append(dict(d[2][0]))
  self.assertIn('DUPLICATE_KEY',{x['code'] for x in self.validate(d)['issues']})
 def test_missing_customer(self):
  d=copy.deepcopy(self.data);d[2][0]['customer_id']='C99999999'
  self.assertIn('FK_CUSTOMER',{x['code'] for x in self.validate(d)['issues']})
 def test_invalid_discount(self):
  d=copy.deepcopy(self.data);d[3][0]['discount_pct']=d[3][0]['discount_pct']+101
  self.assertIn('FIELD_CONTRACT',{x['code'] for x in self.validate(d)['issues']})
 def test_missing_item(self):
  d=copy.deepcopy(self.data);target=d[2][0]['order_id'];d[3]=[x for x in d[3] if x['order_id']!=target]
  self.assertIn('ORDER_WITHOUT_ITEMS',{x['code'] for x in self.validate(d)['issues']})

if __name__=='__main__':unittest.main()
