"""LARGE-zone grensproef. Expliciete opt-in vanwege 50.001 orders / 250.000 klanten.
Plaats in dataset/tests. Wijzigt geen bronbestanden of datasets.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generators'))
from retail_entities_v1 import read_config
from retail_customer_selection_v2 import generate_orders_v2_fixed
from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2


def hash_rows(rows):
    data = json.dumps(rows, sort_keys=True, separators=(',', ':'), default=str, ensure_ascii=False)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def compare(a, b):
    return {'status': 'PASS' if a == b and hash_rows(a) == hash_rows(b) else 'FAIL',
            'small_sha256': hash_rows(a), 'expanded_sha256': hash_rows(b), 'rows': len(a)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-large', action='store_true',
                        help='Genereer 50.001 orders, inclusief LARGE-klantenpool; kan veel geheugen/tijd kosten')
    args = parser.parse_args()
    report_path = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_LARGE_BOUNDARY.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if not args.run_large:
        report = {'status': 'NOT_READY', 'reason': 'LARGE-grensgeneratie vereist expliciet --run-large',
                  'scope': 'Gerichte grensproef, geen volledige LARGE-profielacceptatie'}
    else:
        cfg = read_config(ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
        seed = 20261229
        small_orders = generate_orders_v2_fixed(1000, cfg, seed=seed)
        small_customers = generate_customers_v2(300, cfg, seed=seed)
        small_products = generate_products_v2(80, cfg, seed=seed)
        small_items = generate_order_items_v2(1000, cfg, seed=seed)
        # Overschrijdt de grens 50.000. De bestaande adapter gebruikt daarbij
        # de canonieke pool van 250.000 klanten voor order 50.001.
        expanded_orders = generate_orders_v2_fixed(50001, cfg, seed=seed)
        order_prefix = expanded_orders[:1000]
        # De klant-/productprefix is onafhankelijk van het orderprofiel.
        # Voor deze proef controleren we de v2-blokgrenzen met een extra blok.
        expanded_customers = generate_customers_v2(301, cfg, seed=seed)
        expanded_products = generate_products_v2(81, cfg, seed=seed)
        expanded_items = generate_order_items_v2(1001, cfg, seed=seed)
        ids = {o['order_id'] for o in small_orders}
        item_prefix = [i for i in expanded_items if i['order_id'] in ids]
        checks = {
            'customers_prefix': compare(small_customers, expanded_customers[:300]),
            'products_prefix': compare(small_products, expanded_products[:80]),
            'orders_prefix_in_LARGE_zone': compare(small_orders, order_prefix),
            'order_items_prefix': compare(small_items, item_prefix),
        }
        boundary = expanded_orders[-1]
        checks['large_boundary_order'] = {
            'status': 'PASS' if boundary['order_id'] == 'O0000050001' else 'FAIL',
            'order_id': boundary['order_id'], 'customer_id': boundary['customer_id'],
        }
        failed = [name for name, item in checks.items() if item['status'] != 'PASS']
        report = {'status': 'FAIL' if failed else 'PASS', 'checks': checks,
                  'failed': failed, 'generated_orders': len(expanded_orders),
                  'scope': 'Grens 50.001 en SMALL-prefix; geen volledige LARGE-profielacceptatie'}
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'report': str(report_path),
                      'checks': {k: v['status'] for k, v in report.get('checks', {}).items()}}, indent=2))
    if report['status'] == 'FAIL':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
