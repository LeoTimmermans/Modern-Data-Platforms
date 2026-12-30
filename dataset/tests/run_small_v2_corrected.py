"""Run SMALL v2 with corrected customer selection from dataset/tests/.
Does not modify v1 modules or publish a release.
"""
import sys
import json
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
if ROOT.name == 'tests' and ROOT.parent.name == 'dataset':
    ROOT = ROOT.parent
else:
    ROOT = ROOT / 'dataset'
sys.path.insert(0, str(ROOT / 'generators'))
sys.path.insert(0, str(ROOT / 'validation'))


def main():
    import yaml
    from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2
    from retail_customer_selection_v2 import generate_orders_v2_fixed

    config_path = ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'
    with config_path.open(encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    customers = generate_customers_v2(300, cfg)
    products = generate_products_v2(80, cfg)
    orders = generate_orders_v2_fixed(1000, cfg)
    items = generate_order_items_v2(len(orders), cfg, seed=20261229)
    tables = {'customers': customers, 'products': products, 'orders': orders, 'order_items': items}
    blob = json.dumps(tables, sort_keys=True, ensure_ascii=False, separators=(',', ':'), default=str).encode('utf-8')
    by_id = {c['customer_id']: c['segment'] for c in customers}
    segment_counts = dict(Counter(by_id[o['customer_id']] for o in orders))
    result = {
        'status': 'TRIAL_ONLY',
        'counts': {k: len(v) for k, v in tables.items()},
        'channels': dict(Counter(o['channel'] for o in orders)),
        'customer_selection_segments': segment_counts,
        'sha256_canonical_json': hashlib.sha256(blob).hexdigest(),
        'foreign_key_customer_valid': all(o['customer_id'] in by_id for o in orders),
        'contract_validation': 'NOT_RUN',
        'statistical_acceptance': 'NOT_RUN',
        'release': 'NOT_READY',
    }
    out = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_CORRECTED_TRIAL.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
