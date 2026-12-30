from pathlib import Path
import sys,json,collections
ROOT=Path(__file__).resolve().parent/'_trial/dataset'
sys.path[:0]=[str(ROOT/'generators'),str(ROOT/'validation'),str(Path(__file__).resolve().parent)]
from retail_entities_v1 import read_config
from retail_entities_v2 import generate_customers_v2,generate_products_v2,generate_orders_v2,generate_order_items_v2
from retail_conditional_validation_v2 import check
cfg=read_config(ROOT/'config/RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
def generate(c,p,o):return (generate_customers_v2(c,cfg),generate_products_v2(p,cfg),generate_orders_v2(o,cfg),generate_order_items_v2(o,cfg))
rows=check(*generate(300,80,1000),cfg,generate)
base=json.load(open('/mnt/data/SMALL_V2_STATISTICAL_ACCEPTANCE.json'))
base['results']=[r for r in base['results'] if r['status']!='NOT_IMPLEMENTED']+rows
base['failed_checks']=sum(r['status']=='FAIL' for r in base['results'])
base['unimplemented_checks']=0
base['release_accepted']=False
base['release_status']='FAIL' if base['failed_checks'] else 'NOT_READY'
base['qualification']='Additional checks are diagnostic; calendar weighted fit and provenance of reconstructed sources/config remain unverified.'
Path('/mnt/data/SMALL_V2_EXTENDED_ACCEPTANCE.json').write_text(json.dumps(base,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(rows,indent=2));print('TOTAL',collections.Counter(r['status'] for r in base['results']))
