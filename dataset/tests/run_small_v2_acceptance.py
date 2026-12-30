"""Centrale SMALL v2 acceptatierunner. Geen mutatie of publicatie."""
from __future__ import annotations
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for directory in ('generators', 'validation'):
    sys.path.insert(0, str(ROOT / directory))

from retail_entities_v1 import read_config
from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2
from retail_customer_selection_v2 import generate_orders_v2_fixed
from retail_validation_v1 import validate_retail
from retail_statistical_validation_v1 import evaluate_statistical

SEED = 20261229
COUNTS = {'customers': 300, 'products': 80, 'orders': 1000, 'order_items': 1872}


def acceptance_policy():
    definitions = [
        ('customer_country', 'customers.country', 'customers.countries'),
        ('customer_segment', 'customers.segment', 'customers.segments'),
        ('customer_active', 'customers.active', 'customers.active'),
        ('product_category', 'products.category', 'products.categories'),
        ('product_active', 'products.active', 'products.active'),
        ('order_status', 'orders.status', 'orders.statuses'),
        ('order_channel', 'orders.channel', 'orders.channels'),
        ('item_quantity', 'order_items.quantity', 'order_items.quantity'),
        ('item_discount', 'order_items.discount_pct', 'order_items.discounts'),
    ]
    return {
        'policy': {'categorical_tolerance': {'floor_proportion': 0.03, 'z_multiplier': 3}},
        'profile_policy': {'SMALL': {
            'categorical_frequency_fit': True,
            'required_presence': ['completed_order', 'cancelled_order', 'zero_discount',
                                  'positive_discount', 'repeat_customer', 'multi_item_order',
                                  'all_channels', 'all_product_categories']}},
        'checks': {name: {'source': source, 'target_config': target}
                   for name, source, target in definitions},
    }


def generate(cfg):
    return {
        'customers': generate_customers_v2(300, cfg, seed=SEED),
        'products': generate_products_v2(80, cfg, seed=SEED),
        'orders': generate_orders_v2_fixed(1000, cfg, seed=SEED),
        'order_items': generate_order_items_v2(1000, cfg, seed=SEED),
    }


def canonical_hash(tables):
    payload = json.dumps(tables, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=False, default=str).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def segment_check(tables):
    customers = tables['customers']
    orders = tables['orders']
    by_id = {c['customer_id']: c['segment'] for c in customers}
    counts = Counter(c['segment'] for c in customers)
    observed = Counter(by_id[o['customer_id']] for o in orders)
    weights = {'Consumer': 100, 'Business': 140, 'Loyalty': 190}
    total = sum(counts[s] * weights[s] for s in weights)
    n = len(orders)
    rows = []
    for segment in sorted(weights):
        p = counts[segment] * weights[segment] / total
        actual = observed[segment] / n
        tolerance = max(0.03, 3 * math.sqrt(p * (1 - p) / n))
        rows.append({'segment': segment, 'customers': counts[segment],
                     'expected_pct': round(p * 100, 4),
                     'actual_pct': round(actual * 100, 4),
                     'difference_pp': round((actual - p) * 100, 4),
                     'tolerance_pp': round(tolerance * 100, 4),
                     'passed': abs(actual - p) <= tolerance + 1e-12})
    return {'status': 'PASS' if all(r['passed'] for r in rows) else 'FAIL',
            'assumption': 'Segmentgewichten 100/140/190 uit eerder vastgelegde criteria',
            'rows': rows}


def revenue_check(tables, contract):
    statuses = {o['order_id']: o['status'] for o in tables['orders']}
    total = Decimal('0.00')
    for item in tables['order_items']:
        if statuses[item['order_id']] != 'Completed':
            continue
        gross = Decimal(item['quantity']) * item['unit_price_eur']
        discount = item['discount_pct'] / Decimal('100')
        total += (gross * (Decimal('1') - discount)).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP)
    expected = Decimal(contract['metrics']['realized_revenue_eur'])
    return {'status': 'PASS' if total == expected else 'FAIL',
            'independent_eur': str(total), 'contract_eur': str(expected),
            'rounding_assumption': 'ROUND_HALF_UP per orderregel'}


def descriptive_checks(tables):
    popularity = Counter(i['product_id'] for i in tables['order_items'])
    months = Counter(o['order_date'].month for o in tables['orders'])
    weekdays = Counter(o['order_date'].weekday() for o in tables['orders'])
    return {
        'product_popularity': {'status': 'NOT_IMPLEMENTED',
            'reason': 'Geen formele populariteitsverwachting of tolerantie gekoppeld',
            'distinct_products': len(popularity)},
        'order_calendar': {'status': 'NOT_IMPLEMENTED',
            'reason': 'Maand-, weekdag- en jaargewichten nog niet formeel getoetst',
            'month_counts': dict(sorted(months.items())),
            'weekday_counts_monday_0': dict(sorted(weekdays.items()))},
        'cross_profile_consistency': {'status': 'NOT_IMPLEMENTED',
            'reason': 'STANDARD/LARGE referentieprofielen ontbreken'},
    }


def main():
    config_file = ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'
    if not config_file.is_file():
        raise FileNotFoundError(f'Configuratie ontbreekt: {config_file}')
    cfg = read_config(config_file)
    tables = generate(cfg)
    contract = validate_retail(**tables, cfg=cfg)
    statistics = evaluate_statistical(**tables, parameters=cfg,
                                      acceptance=acceptance_policy(), profile='SMALL')
    segments = segment_check(tables)
    revenue = revenue_check(tables, contract)
    other = descriptive_checks(tables)
    first_hash = canonical_hash(tables)
    second_hash = canonical_hash(generate(cfg))
    reproducibility = {'status': 'PASS' if first_hash == second_hash else 'FAIL',
                       'scope': 'Tweemaal gegenereerd binnen hetzelfde Python-proces',
                       'first_sha256': first_hash, 'second_sha256': second_hash,
                       'independent_process_verified': False,
                       'reference_hash_match_not_checked': True}
    counts = {k: len(v) for k, v in tables.items()}
    counts_ok = all(counts[k] == n for k, n in COUNTS.items())
    core_ok = (counts_ok and contract['passed'] and statistics['failed_checks'] == 0
               and segments['status'] == 'PASS' and revenue['status'] == 'PASS'
               and reproducibility['status'] == 'PASS')
    pending = [name for name, value in other.items() if value['status'] == 'NOT_IMPLEMENTED']
    pending.append('independent_process_reproducibility')
    pending.append('original_acceptance_yaml_provenance')
    report = {'profile': 'SMALL', 'generator': 'v2 with generate_orders_v2_fixed',
              'seed': SEED, 'record_counts': counts, 'expected_counts_passed': counts_ok,
              'contract': contract, 'statistics_v1': statistics,
              'customer_selection_by_segment': segments,
              'independent_revenue_recalculation': revenue,
              'additional_checks': other, 'reproducibility': reproducibility,
              'pending_release_requirements': pending,
              'acceptance_policy_provenance': 'Reconstructed; original acceptance YAML not loaded',
              'release_decision': 'NOT_READY' if core_ok else 'FAIL'}
    output = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_CENTRAL_ACCEPTANCE.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
    print(json.dumps({'record_counts': counts, 'contract_passed': contract['passed'],
        'statistical_pass': statistics['failed_checks'] == 0,
        'statistical_pass_count': sum(x['status'] == 'PASS' for x in statistics['results']),
        'segment_status': segments['status'], 'revenue_status': revenue['status'],
        'reproducibility_status': reproducibility['status'],
        'pending_release_requirements': pending,
        'release_decision': report['release_decision'], 'report': str(output)},
        ensure_ascii=False, indent=2))
    if not core_ok:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
