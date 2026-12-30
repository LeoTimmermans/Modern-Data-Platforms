"""Recalculate SMALL v2 customer-selection segment acceptance from real generators."""
from pathlib import Path
from collections import Counter
import json, math, sys
import yaml

root = Path(__file__).resolve().parents[1] if Path(__file__).resolve().parent.name == 'tests' else Path(__file__).resolve().parent / 'dataset'
sys.path.insert(0, str(root / 'generators'))
from retail_entities_v2 import generate_customers_v2
from retail_customer_selection_v2 import generate_orders_v2_fixed

with (root / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').open(encoding='utf-8') as f:
    cfg = yaml.safe_load(f)
customers = generate_customers_v2(300, cfg)
orders = generate_orders_v2_fixed(1000, cfg)
customer_counts = Counter(c['segment'] for c in customers)
segment_by_id = {c['customer_id']: c['segment'] for c in customers}
actual = Counter(segment_by_id[o['customer_id']] for o in orders)
weights = cfg['orders']['customer_selection']['segment_weights']
denominator = sum(customer_counts[s] * weights[s] for s in customer_counts)
rows = []
for segment in sorted(customer_counts):
    p = customer_counts[segment] * weights[segment] / denominator
    observed = actual[segment] / len(orders)
    tolerance = max(0.03, 3 * math.sqrt(p * (1-p) / len(orders)))
    rows.append({'segment': segment, 'customers': customer_counts[segment], 'weight': weights[segment], 'expected_pct': round(p*100, 4), 'actual_orders': actual[segment], 'actual_pct': round(observed*100, 4), 'difference_pp': round((observed-p)*100, 4), 'tolerance_pp': round(tolerance*100, 4), 'passed': abs(observed-p) <= tolerance})
result = {'check': 'customer_selection_by_segment', 'passed': all(r['passed'] for r in rows), 'rows': rows, 'policy': 'max(3 percentage points, 3 standard errors)', 'release': 'NOT_READY'}
out = root / 'reports' / 'acceptance' / 'SMALL_V2_SEGMENT_ACCEPTANCE.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2, ensure_ascii=False))
sys.exit(0 if result['passed'] else 1)
