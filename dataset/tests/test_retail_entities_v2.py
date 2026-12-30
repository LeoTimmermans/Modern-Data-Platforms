"""Integration wiring tests using controlled v1 fixtures; not full SMALL acceptance."""
import sys
import types
import importlib
from decimal import Decimal
from collections import Counter


def test_v2_adapter_with_v1_fixtures(monkeypatch):
    det = types.ModuleType('retail_determinism_v1')
    det.uniform_index = lambda n, *args: 0
    entities = types.ModuleType('retail_entities_v1')
    entities.generate_customers = lambda n,c,s: [{'customer_id':f'C{i:08d}','country':'NL','segment':'Consumer'} for i in range(1,n+1)]
    entities.generate_products = lambda n,c,s: [{'product_id':f'P{i:06d}','category':'Old','unit_price_eur':Decimal('1.00'),'product_name':'Old'} for i in range(1,n+1)]
    trans = types.ModuleType('retail_transactions_v1')
    trans.generate_orders = lambda n,c,s: [{'order_id':f'O{i:010d}','status':'Completed','channel':'App'} for i in range(1,n+1)]
    trans.generate_all_order_items = lambda n,c,s: [{'product_id':'P000001','unit_price_eur':Decimal('1.00')}] if n else []
    for name, mod in [('retail_determinism_v1',det),('retail_entities_v1',entities),('retail_transactions_v1',trans)]:
        monkeypatch.setitem(sys.modules,name,mod)
    sys.modules.pop('retail_entities_v2',None)
    v2=importlib.import_module('retail_entities_v2')
    cfg={'customers':{'countries':{'NL':2,'BE':1},'segments':{'Consumer':2,'Business':1}},'products':{'categories':{'A':1,'B':1},'price_bands_eur':{'A':[10,20],'B':[30,40]}},'orders':{'statuses':{'Completed':9,'Cancelled':1},'channels':{'Webshop':55,'Store':20,'App':20,'Partner':5}}}
    orders=v2.generate_orders_v2(1000,cfg)
    assert Counter(x['channel'] for x in orders)=={'Webshop':550,'Store':200,'App':200,'Partner':50}
    assert v2.generate_orders_v2(10,cfg)==orders[:10]
    assert Counter(x['country'] for x in v2.generate_customers_v2(300,cfg))=={'NL':200,'BE':100}
    products=v2.generate_products_v2(80,cfg)
    assert Counter(x['category'] for x in products)=={'A':40,'B':40}
    assert v2.generate_order_items_v2(1,cfg)[0]['unit_price_eur']==products[0]['unit_price_eur']
