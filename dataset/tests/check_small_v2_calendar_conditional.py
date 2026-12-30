"""Conditionele kalenderacceptatie voor SMALL v2, zonder generatorwijzigingen.
Plaats in dataset/tests naast run_small_v2_acceptance.py.
"""
from __future__ import annotations
import json
import math
import sys
from bisect import bisect_left
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_small_v2_acceptance import generate
from retail_entities_v1 import read_config


def calendar_check(tables, cfg):
    orders = tables['orders']
    customers = {c['customer_id']: c for c in tables['customers']}
    tm = cfg['orders']['time_model']
    years = tm['year_weights']
    months = tm['monthly_weights']
    weekdays = tm['weekday_weights_monday_to_sunday']
    start = date.fromisoformat(cfg['period']['start_inclusive'][:10])
    end = date.fromisoformat(cfg['period']['end_exclusive'][:10])
    days, day_weights = [], []
    day = start
    while day < end:
        days.append(day)
        day_weights.append(int(years[str(day.year)]) * int(months[day.month - 1]) * int(weekdays[day.weekday()]))
        day += timedelta(days=1)
    suffix_total = [0] * (len(days) + 1)
    for i in range(len(days) - 1, -1, -1):
        suffix_total[i] = suffix_total[i + 1] + day_weights[i]
    fields = {'month': lambda d: str(d.month), 'weekday': lambda d: str(d.weekday()),
              'year': lambda d: str(d.year)}
    suffix_by_field = {}
    for field, fn in fields.items():
        categories = sorted({fn(d) for d in days}, key=int)
        arrays = {cat: [0] * (len(days) + 1) for cat in categories}
        for i in range(len(days) - 1, -1, -1):
            for cat in categories:
                arrays[cat][i] = arrays[cat][i + 1]
            arrays[fn(days[i])][i] += day_weights[i]
        suffix_by_field[field] = arrays
    expected = {field: {cat: 0.0 for cat in arrays} for field, arrays in suffix_by_field.items()}
    observed = {field: Counter() for field in fields}
    invalid = []
    for order in orders:
        customer = customers.get(order['customer_id'])
        if customer is None:
            invalid.append({'order_id': order['order_id'], 'reason': 'unknown_customer'})
            continue
        earliest = max(start, customer['registration_date'])
        index = bisect_left(days, earliest)
        if index >= len(days) or suffix_total[index] <= 0:
            invalid.append({'order_id': order['order_id'], 'reason': 'no_eligible_date'})
            continue
        actual_day = order['order_date'].date()
        if actual_day < earliest or actual_day >= end:
            invalid.append({'order_id': order['order_id'], 'reason': 'date_outside_eligible_range'})
        for field, fn in fields.items():
            observed[field][fn(actual_day)] += 1
            for cat, sums in suffix_by_field[field].items():
                expected[field][cat] += sums[index] / suffix_total[index]
    n = len(orders)
    results = {}
    for field in fields:
        rows = []
        for cat, exp_count in expected[field].items():
            p = exp_count / n if n else 0
            q = observed[field][cat] / n if n else 0
            tolerance = max(0.03, 3 * math.sqrt(p * (1 - p) / n)) if n else 0
            rows.append({'category': cat, 'expected_pct': round(100 * p, 4),
                         'actual_pct': round(100 * q, 4),
                         'difference_pp': round(100 * (q - p), 4),
                         'tolerance_pp': round(100 * tolerance, 4),
                         'passed': abs(q - p) <= tolerance + 1e-12})
        results[field] = {'status': 'PASS' if rows and all(r['passed'] for r in rows) else 'FAIL', 'rows': rows}
    status = 'PASS' if not invalid and n > 0 and all(x['status'] == 'PASS' for x in results.values()) else 'FAIL'
    return {'status': status, 'orders': n, 'invalid_dates': invalid,
            'checks': results, 'policy': 'max(3 percentage points, 3 standard errors)',
            'method': 'Per order: calendar-day weights conditioned on selected customer registration date'}


def main():
    cfg = read_config(ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
    result = calendar_check(generate(cfg), cfg)
    output = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_CONDITIONAL_CALENDAR.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'orders': result['orders'],
                      'invalid_dates': len(result['invalid_dates']),
                      'checks': {k: v['status'] for k, v in result['checks'].items()},
                      'report': str(output)}, indent=2, ensure_ascii=False))
    if result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
