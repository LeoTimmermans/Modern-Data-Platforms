import unittest
import yaml
from pathlib import Path
from retail_statistical_validation_v1 import _compare,_weights,evaluate_statistical
A=yaml.safe_load(Path(__file__).with_name('RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml').read_text())
P={'customers':{'countries':{'NL':70,'BE':30},'segments':{'Consumer':100},'active':{'true_weight':100,'false_weight':1}},
   'products':{'categories':{'Books':100},'active':{'true_weight':100,'false_weight':1}},
   'orders':{'statuses':{'Completed':90,'Cancelled':10},'channels':{'Webshop':100},
             'item_count':{'zones':[{'order_index_from':1,'order_index_to':1000,'weights':[100]}]}},
   'order_items':{'quantity':{'values':[1],'weights':[100]},
                  'discounts':{'values_pct':['0.00'],'weights':[100]}}}
class Tests(unittest.TestCase):
 def test_weights(self):
  self.assertAlmostEqual(_weights({'A':3,'B':1})['A'],.75)
 def test_pass_and_fail(self):
  policy=A['policy']['categorical_tolerance']
  self.assertTrue(all(x['status']=='PASS' for x in _compare('test',['A']*75+['B']*25,{'A':.75,'B':.25},policy)))
  self.assertTrue(any(x['status']=='FAIL' for x in _compare('test',['A']*100,{'A':.5,'B':.5},policy)))
 def test_unknown_category(self):
  r=_compare('test',['X'],{'A':1.0},A['policy']['categorical_tolerance'])
  self.assertTrue(any(x['status']=='FAIL' for x in r))
 def test_not_ready_even_if_marginal_passes(self):
  customers=[{'country':'NL','segment':'Consumer','active':True} for _ in range(70)]+[{'country':'BE','segment':'Consumer','active':True} for _ in range(30)]
  products=[{'category':'Books','active':True} for _ in range(100)]
  orders=[{'order_id':f'O{i:010d}','customer_id':'C1','status':'Completed','channel':'Webshop'} for i in range(1,91)]
  orders += [{'order_id':f'O{i:010d}','customer_id':'C1','status':'Cancelled','channel':'Webshop'} for i in range(91,101)]
  items=[{'order_id':o['order_id'],'quantity':1,'discount_pct':0} for o in orders]
  result=evaluate_statistical(customers,products,orders,items,P,A,'MICRO')
  self.assertFalse(result['release_accepted']);self.assertEqual(result['release_status'],'NOT_READY')
  self.assertGreater(result['unimplemented_checks'],0)
if __name__=='__main__':unittest.main()
