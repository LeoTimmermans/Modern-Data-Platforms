"""Gerichte prefixproef voor SMALL -> STANDARD/LARGE-zoneovergangen.
Geen volledige STANDARD/LARGE-acceptatie: alleen eerste SMALL-prefix en grensrecords.
Plaats in dataset/tests naast run_small_v2_acceptance.py.
"""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generators'))
from retail_entities_v1 import read_config
from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2
from retail_customer_selection_v2 import generate_orders_v2_fixed

SEED = 20261229


def digest(rows):
    text = json.dumps(rows, sort_keys=True, separators=(',', ':'), default=str, ensure_ascii=False)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def compare(label, base, larger, n):
    prefix = larger[:n]
    differences = []
    for i, (left, right) in enumerate(zip(base, prefix), 1):
        if left != right:
            differences.append({'index': i, 'baseline': left, 'expanded': right})
            if len(differences) == 5:
                break
    passed = len(base) == n and len(prefix) == n and not differences and digest(base) == digest(prefix)
    return {'status': 'PASS' if passed else 'FAIL', 'rows': n,
            'small_sha256': digest(base), 'expanded_prefix_sha256': digest(prefix),
            'first_differences': differences}


def main():
    cfg = read_config(ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
    small_customers = generate_customers_v2(300, cfg, seed=SEED)
    small_products = generate_products_v2(80, cfg, seed=SEED)
    small_orders = generate_orders_v2_fixed(1000, cfg, seed=SEED)
    small_items = generate_order_items_v2(1000, cfg, seed=SEED)

    # De 1001e order activeert de STANDARD-zone; geen 50.000 orders nodig.
    std_customers = generate_customers_v2(12000, cfg, seed=SEED)
    std_products = generate_products_v2(500, cfg, seed=SEED)
    std_orders = generate_orders_v2_fixed(1001, cfg, seed=SEED)
    std_items = generate_order_items_v2(1001, cfg, seed=SEED)
    first_order_ids = {o['order_id'] for o in small_orders}
    std_prefix_items = [x for x in std_items if x['order_id'] in first_order_ids]

    checks = {
        'customers_SMALL_in_STANDARD': compare('customers', small_customers, std_customers, 300),
        'products_SMALL_in_STANDARD': compare('products', small_products, std_products, 80),
        'orders_SMALL_in_STANDARD': compare('orders', small_orders, std_orders, 1000),
        'order_items_SMALL_in_STANDARD': compare('order_items', small_items, std_prefix_items, len(small_items)),
    }
    # LARGE vereist een echte derde-zone-proef. Een herhaling van SMALL
    # is geen onafhankelijk bewijs voor de LARGE-context.
    checks['SMALL_in_LARGE'] = {
        'status': 'NOT_READY',
        'reason': 'LARGE-zone (vanaf order 50001) nog niet uitgevoerd; geen LARGE-profielbewijs',
    }
    failed = [name for name, item in checks.items() if item['status'] == 'FAIL']
    pending = [name for name, item in checks.items() if item['status'] == 'NOT_READY']
    result = {
        'profile': 'SMALL', 'comparison_scope': 'STANDARD boundary 1001; LARGE pending',
        'checks': checks, 'failed': failed, 'pending': pending,
        'release_evidence_status': 'FAIL' if failed else 'NOT_READY' if pending else 'PASS',
        'note': 'Geen formeel STANDARD/LARGE-releasebewijs totdat beide profielen zijn geverifieerd.',
    }
    output = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_PROFILE_PREFIX_TRIAL.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
    print(json.dumps({'statuses': {k: v['status'] for k, v in checks.items()},
                      'release_evidence_status': result['release_evidence_status'],
                      'report': str(output)}, ensure_ascii=False, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
