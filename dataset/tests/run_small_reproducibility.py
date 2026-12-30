"""Twee-processen SMALL-proef: geen datasetpublicatie of Parquet-manifest."""
import argparse,collections,hashlib,json,platform,sys
from datetime import date,datetime
from decimal import Decimal
from pathlib import Path
from retail_entities_v1 import read_config,generate_customers,generate_products
from retail_transactions_v1 import generate_orders,generate_all_order_items
from retail_validation_v1 import validate_retail

BASE=Path(__file__).resolve().parent

def canonical(obj):
    if isinstance(obj,(date,datetime)):return obj.isoformat()
    if isinstance(obj,Decimal):return format(obj,'f')
    if isinstance(obj,dict):return {k:canonical(v) for k,v in sorted(obj.items())}
    if isinstance(obj,list):return [canonical(v) for v in obj]
    return obj

def digest(obj):
    raw=json.dumps(canonical(obj),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def run():
    cfg=read_config(BASE/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
    customers=generate_customers(300,cfg)
    products=generate_products(80,cfg)
    orders=generate_orders(1000,cfg)
    items=generate_all_order_items(1000,cfg)
    data={'customers':customers,'products':products,'orders':orders,'order_items':items}
    validation=validate_retail(customers,products,orders,items,cfg)
    country=collections.Counter(x['country'] for x in customers)
    segment=collections.Counter(x['segment'] for x in customers)
    categories=collections.Counter(x['category'] for x in products)
    status=collections.Counter(x['status'] for x in orders)
    channels=collections.Counter(x['channel'] for x in orders)
    qty=collections.Counter(x['quantity'] for x in items)
    discounts=collections.Counter(str(x['discount_pct']) for x in items)
    return {
      'run_type':'independent_process_SMALL_reproducibility',
      'algorithm':'mdp-record-hash-v1',
      'profile':'SMALL',
      'python':platform.python_version(),
      'config_sha256':hashlib.sha256((BASE/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').read_bytes()).hexdigest(),
      'table_hashes':{k:digest(v) for k,v in data.items()},
      'all_records_hash':digest(data),
      'validation':validation,
      'distributions':{'country':dict(country),'segment':dict(segment),'category':dict(categories),
                       'status':dict(status),'channel':dict(channels),
                       'quantity':{str(k):v for k,v in qty.items()},'discount_pct':dict(discounts)},
    }

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args()
    result=run()
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(result['all_records_hash'],result['validation']['passed'])
