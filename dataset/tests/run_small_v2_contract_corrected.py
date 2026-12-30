"""Run the original v1 contract validator against corrected SMALL v2 data."""
from pathlib import Path
import sys, json
import yaml

root = Path(__file__).resolve().parents[1] if Path(__file__).resolve().parent.name == 'tests' else Path(__file__).resolve().parent / 'dataset'
sys.path.insert(0, str(root / 'generators'))
sys.path.insert(0, str(root / 'validation'))
from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2
from retail_customer_selection_v2 import generate_orders_v2_fixed
from retail_validation_v1 import validate_retail

with (root / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').open(encoding='utf-8') as f:
    cfg = yaml.safe_load(f)
seed = 20261229
customers = generate_customers_v2(300, cfg, seed)
products = generate_products_v2(80, cfg, seed)
orders = generate_orders_v2_fixed(1000, cfg, seed)
items = generate_order_items_v2(len(orders), cfg, seed=seed)
result = validate_retail(customers, products, orders, items, cfg)
result['dataset_profile'] = 'SMALL'
result['generator'] = 'v2 with generate_orders_v2_fixed'
result['release_decision'] = 'NOT_READY'
out = root / 'reports' / 'acceptance' / 'SMALL_V2_CORRECTED_CONTRACT.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
sys.exit(0 if result['passed'] else 1)
