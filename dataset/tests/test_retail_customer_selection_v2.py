"""Dependency-isolated regression tests for the v2 customer-selection adapter."""
import importlib.util
import sys
import types
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def load(monkeypatch):
    customers=[{'customer_id':f'C{i:08d}', 'segment':('Consumer' if i<=225 else 'Business' if i<=255 else 'Loyalty'), 'registration_date':'2023-01-01'} for i in range(1,301)]
    def get_customers(n,cfg,seed):
        if n!=300: raise AssertionError('Unexpected canonical pool')
        return [dict(c) for c in customers]
    def get_orders(n,cfg,seed):
        return [{'order_id':f'O{i:010d}', 'customer_id':'C00000001','order_date':'2024-01-01', 'status':'Completed','channel':'Webshop'} for i in range(1,n+1)]
    ent=types.ModuleType('retail_entities_v2'); ent.generate_customers_v2=get_customers; ent.generate_orders_v2=get_orders
    tx=types.ModuleType('retail_transactions_v1')
    import hashlib
    def weighted_values(values,weights,entity,rid,field,seed):
        ticket=int(hashlib.sha256(f'{seed}:{rid}:{field}'.encode()).hexdigest(),16)%sum(weights)
        for value,weight in zip(values,weights):
            if ticket<weight:return value
            ticket-=weight
        raise AssertionError
    tx.weighted_values=weighted_values
    tx._order_date=lambda c,cfg,rid,seed: datetime(2024,1,1,tzinfo=timezone.utc)
    monkeypatch.setitem(sys.modules,'retail_entities_v2',ent)
    monkeypatch.setitem(sys.modules,'retail_transactions_v1',tx)
    spec=importlib.util.spec_from_file_location('retail_customer_selection_v2_under_test',Path(__file__).with_name('retail_customer_selection_v2.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod,customers


def test_weighted_segments_and_prefix(monkeypatch):
    mod,customers=load(monkeypatch)
    cfg={'orders':{'customer_selection':{'segment_weights':{'Consumer':100,'Business':140,'Loyalty':190}}}}
    short=mod.generate_orders_v2_fixed(100,cfg)
    full=mod.generate_orders_v2_fixed(1000,cfg)
    assert short==full[:100]
    segments={c['customer_id']:c['segment'] for c in customers}
    observed=Counter(segments[o['customer_id']] for o in full)
    weights={'Consumer':225*100,'Business':30*140,'Loyalty':45*190}
    total=sum(weights.values())
    assert all(abs(observed[k]/1000-weights[k]/total)<.06 for k in weights),observed
    assert len(set(o['order_id'] for o in full))==1000
    assert all(o['order_date'].tzinfo is not None for o in full)


def test_invalid_count(monkeypatch):
    mod,_=load(monkeypatch)
    try:mod.generate_orders_v2_fixed(-1,{},20261229)
    except ValueError:pass
    else:raise AssertionError('negative count accepted')
