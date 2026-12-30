"""SMALL baselinevergelijking vanuit dataset/tests/.
Importeer generatoren uit dataset/generators/; lees YAML uit dataset/config/;
schrijf rapport naar dataset/reports/acceptance/.
"""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASET = HERE.parent if HERE.name == 'tests' else HERE
GENERATORS = DATASET / 'generators'
CONFIG = DATASET / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'
REPORTS = DATASET / 'reports' / 'acceptance'
if not GENERATORS.is_dir():
    raise FileNotFoundError(f'Generatorenmap ontbreekt: {GENERATORS}')
if not CONFIG.is_file():
    raise FileNotFoundError(f'Configuratie ontbreekt: {CONFIG}')
sys.path.insert(0, str(GENERATORS))
from retail_entities_v1 import read_config, generate_customers, generate_products
from retail_transactions_v1 import generate_orders, generate_all_order_items
from retail_small_integrated_v1 import generate, canonical, digest

KEYS = {'customers':'customer_id','products':'product_id','orders':'order_id'}
def row_key(table, row):
    return (row['order_id'],row['line_number']) if table == 'order_items' else row[KEYS[table]]

def main():
    cfg = read_config(CONFIG)
    original = (generate_customers(300,cfg), generate_products(80,cfg),
                generate_orders(1000,cfg), generate_all_order_items(1000,cfg))
    reconstructed = generate(cfg)
    result = {'original_hash_with_common_canonicalizer':digest(list(original)),
              'reconstructed_hash':digest(list(reconstructed)),
              'previous_reported_baseline_hash':'37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2',
              'tables':{}, 'examples':[]}
    for name, a, b in zip(('customers','products','orders','order_items'),original,reconstructed):
        left={row_key(name,r):canonical(r) for r in a}
        right={row_key(name,r):canonical(r) for r in b}
        fields=Counter()
        for k in sorted(left.keys() & right.keys()):
            for field in sorted(left[k].keys() | right[k].keys()):
                if left[k].get(field)!=right[k].get(field):
                    fields[field]+=1
                    if len(result['examples'])<30:
                        result['examples'].append({'table':name,'key':str(k),'field':field,'original':left[k].get(field),'reconstructed':right[k].get(field)})
        result['tables'][name]={'original_count':len(a),'reconstructed_count':len(b),
                               'missing_keys':len(left.keys()-right.keys()),
                               'extra_keys':len(right.keys()-left.keys()),
                               'different_values_by_field':dict(fields)}
    result['record_equivalence']=all(not x['missing_keys'] and not x['extra_keys'] and not x['different_values_by_field'] for x in result['tables'].values())
    REPORTS.mkdir(parents=True,exist_ok=True)
    output=REPORTS/'ORIGINAL_SMALL_RECORD_COMPARISON.json'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'record_equivalence':result['record_equivalence'],'original_hash':result['original_hash_with_common_canonicalizer'],'reconstructed_hash':result['reconstructed_hash'],'output':str(output)},indent=2))
if __name__=='__main__':main()
