"""SMALL v2 trial. Run from any directory within the project."""
from pathlib import Path
import sys, json, hashlib
from collections import Counter
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generators'))
sys.path.insert(0, str(ROOT / 'validation'))
from retail_entities_v1 import read_config
from retail_entities_v2 import (generate_customers_v2, generate_products_v2,
                                generate_orders_v2, generate_order_items_v2)
from retail_transactions_v1 import realized_revenue


def canonical(value):
    if isinstance(value, dict):
        return {k: canonical(v) for k,v in value.items()}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    if isinstance(value, Decimal):
        return str(value)
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    return value


def run():
    cfg = read_config(ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
    a = dict(customers=generate_customers_v2(300,cfg), products=generate_products_v2(80,cfg),
             orders=generate_orders_v2(1000,cfg), order_items=generate_order_items_v2(1000,cfg))
    customer_ids={x['customer_id'] for x in a['customers']}
    product_ids={x['product_id'] for x in a['products']}
    order_ids={x['order_id'] for x in a['orders']}
    issues=[]
    for o in a['orders']:
        if o['customer_id'] not in customer_ids: issues.append('Missing customer')
    for item in a['order_items']:
        if item['product_id'] not in product_ids or item['order_id'] not in order_ids:
            issues.append('Missing product or order')
    actual=Counter(x['channel'] for x in a['orders'])
    expected={'Webshop':550,'Store':200,'App':200,'Partner':50}
    if actual != expected: issues.append('Channel quotas differ')
    raw=json.dumps(canonical(a),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
    report={'status':'PASS_BASIC' if not issues else 'FAIL', 'counts':{k:len(v) for k,v in a.items()},
            'channels':dict(actual),'expected_channels':expected,
            'revenue_eur':str(realized_revenue(a['orders'],a['order_items'])),
            'sha256':hashlib.sha256(raw).hexdigest(),'issues':issues,
            'limitations':['Not a full contract/statistical acceptance suite','Second independent run not compared']}
    dest=ROOT/'reports'/'acceptance'/'SMALL_V2_TRIAL.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if issues: raise SystemExit(1)

if __name__=='__main__': run()
