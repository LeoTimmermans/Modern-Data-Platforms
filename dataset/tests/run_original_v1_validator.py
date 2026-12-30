"""Run the restored v1 validator against SMALL v2 generated records."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent/'_trial/dataset'
sys.path[:0]=[str(ROOT/'generators'),str(ROOT/'validation')]
from retail_entities_v1 import read_config
from retail_entities_v2 import generate_customers_v2,generate_products_v2,generate_orders_v2,generate_order_items_v2
from retail_validation_v1 import validate_retail
cfg=read_config(ROOT/'config/RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
result=validate_retail(generate_customers_v2(300,cfg),generate_products_v2(80,cfg),generate_orders_v2(1000,cfg),generate_order_items_v2(1000,cfg),cfg)
Path('/mnt/data/SMALL_V2_ORIGINAL_V1_VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
