"""Vijf aanvullende SMALL v2 acceptatiecontroles.

Plaats naast run_small_v2_acceptance.py in dataset/tests.
Ontbrekende formele acceptatiecriteria leveren NOT_READY op, nooit een kunstmatige PASS.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_small_v2_acceptance import generate, canonical_hash
from retail_entities_v1 import read_config

CONFIG = ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'
ACCEPTANCE = ROOT / 'config' / 'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml'
OUTPUT = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_REMAINING_CHECKS.json'


def result(status, **kwargs):
    return {'status': status, **kwargs}


def load_yaml(path):
    import yaml
    return yaml.safe_load(path.read_text(encoding='utf-8'))


def compare_distribution(observed, weights, floor=0.03, z=3):
    """Gebruik alleen expliciete, numerieke doelgewichten."""
    from math import sqrt
    if not isinstance(weights, dict) or not weights or any(
        isinstance(w, bool) or not isinstance(w, (int, float)) or w <= 0 for w in weights.values()
    ):
        return result('NOT_READY', reason='Ongeldige of ontbrekende doelgewichten')
    total = sum(weights.values())
    n = sum(observed.values())
    if not n:
        return result('FAIL', reason='Geen waarnemingen')
    rows = []
    for key, weight in weights.items():
        p = weight / total
        q = observed.get(str(key), 0) / n
        tolerance = max(floor, z * sqrt(p * (1 - p) / n))
        rows.append({'category': str(key), 'observed': observed.get(str(key), 0),
                     'expected_pct': round(p * 100, 4), 'actual_pct': round(q * 100, 4),
                     'tolerance_pp': round(tolerance * 100, 4),
                     'passed': abs(p - q) <= tolerance + 1e-12})
    unknown = sorted(set(observed) - set(map(str, weights)))
    return result('PASS' if all(x['passed'] for x in rows) and not unknown else 'FAIL',
                  rows=rows, unknown_categories=unknown)


def configured_weights(policy, *path):
    current = policy
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def product_popularity(tables, policy):
    spec = configured_weights(policy, 'additional_checks', 'product_popularity')
    if not isinstance(spec, dict) or spec.get('weight_formula') != 'max_1_floor_10000_div_rank' or spec.get('rank_assignment') != 'stable_product_id_order':
        return result('NOT_READY', reason='Formele rangformule ontbreekt of wordt niet ondersteund')
    product_ids = sorted(str(p['product_id']) for p in tables['products'])
    if len(set(product_ids)) != len(product_ids):
        return result('FAIL', reason='Dubbele product-ID in catalogus')
    weights = {product_id: max(1, 10000 // rank)
               for rank, product_id in enumerate(product_ids, start=1)}
    counts = Counter(str(i['product_id']) for i in tables['order_items'])
    comparison = compare_distribution(counts, weights)
    comparison['model'] = 'max(1, floor(10000/rank)), stabiele product-ID-volgorde'
    return comparison


def calendar_patterns(tables, policy):
    spec = configured_weights(policy, 'additional_checks', 'order_calendar')
    if not isinstance(spec, dict):
        return result('NOT_READY', reason='Kalenderconfiguratie ontbreekt')
    orders = tables['orders']
    observed = {
        'month': Counter(str(o['order_date'].month) for o in orders),
        'weekday': Counter(str(o['order_date'].weekday()) for o in orders),
        'year': Counter(str(o['order_date'].year) for o in orders),
    }
    output = {}
    for field, counts in observed.items():
        weights = configured_weights(spec, field, 'weights')
        output[field] = (compare_distribution(counts, weights) if weights is not None
                         else result('NOT_READY', reason=f'Geen formele {field}-gewichten',
                                     observed=dict(sorted(counts.items()))))
    statuses = [v['status'] for v in output.values()]
    # De datumgenerator conditioneert op klantregistratie. Onvoorwaardelijke
    # maand-/weekdag-/jaarpercentages bewijzen daarom niet de juiste conditionele wet.
    if 'FAIL' in statuses:
        status = 'NOT_READY'
        reason = 'Marginale afwijking; conditionele datumverwachting nog niet berekend'
    else:
        status = 'NOT_READY'
        reason = 'Conditionele datumverwachting gegeven klantregistratie ontbreekt'
    return result(status, reason=reason, exploratory_marginal_checks=output)


def profile_consistency(cfg, small, policy):
    """Prefixvergelijking alleen bij expliciet geconfigureerde profielgroottes."""
    profiles = configured_weights(policy, 'additional_checks', 'cross_profile_consistency', 'profiles')
    if not isinstance(profiles, dict) or not all(k in profiles for k in ('STANDARD', 'LARGE')):
        return result('NOT_READY', reason='STANDARD/LARGE-profielgroottes ontbreken in acceptatie-YAML')
    fields = ('customers', 'products', 'orders', 'order_items')
    small_sizes = {k: len(small[k]) for k in fields}
    outputs = {}
    for name in ('STANDARD', 'LARGE'):
        sizes = profiles[name]
        if not isinstance(sizes, dict) or not all(isinstance(sizes.get(k), int) and
            sizes[k] >= small_sizes[k] for k in fields):
            outputs[name] = result('NOT_READY', reason='Profielgroottes ongeldig of kleiner dan SMALL')
            continue
        # De bestaande generate() is uitsluitend SMALL. Zonder geautoriseerde
        # profielgenerator mag hier geen STANDARD/LARGE-data worden verzonnen.
        outputs[name] = result('NOT_READY', reason='Geautoriseerde profielgenerator niet gekoppeld',
                               configured_counts=sizes)
    return result('NOT_READY', profiles=outputs)


def independent_reproducibility():
    command = [sys.executable, str(Path(__file__).resolve()), '--hash-only']
    hashes = []
    for _ in range(2):
        completed = subprocess.run(command, capture_output=True, text=True,
                                   check=True, timeout=180)
        hashes.append(completed.stdout.strip())
    return result('PASS' if hashes[0] == hashes[1] else 'FAIL',
                  first_sha256=hashes[0], second_sha256=hashes[1],
                  distinct_processes=True,
                  note='Vergelijking met eerdere kandidaat-hash is een aparte controle')


def acceptance_provenance():
    if not ACCEPTANCE.is_file():
        return result('NOT_READY', reason='Oorspronkelijke acceptatie-YAML ontbreekt',
                      expected_path=str(ACCEPTANCE))
    try:
        policy = load_yaml(ACCEPTANCE)
    except Exception as exc:
        return result('FAIL', reason=f'YAML niet leesbaar: {exc}')
    if not isinstance(policy, dict):
        return result('FAIL', reason='YAML-root is geen mapping')
    digest = hashlib.sha256(ACCEPTANCE.read_bytes()).hexdigest()
    # Bestandsaanwezigheid en hash bewijzen niet dat dit de originele versie is.
    return result('NOT_READY', reason='Herkomst moet worden bevestigd met oorspronkelijke bron/hash',
                  file_sha256=digest, file_exists=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--hash-only', action='store_true')
    args = parser.parse_args()
    cfg = read_config(CONFIG)
    tables = generate(cfg)
    if args.hash_only:
        print(canonical_hash(tables))
        return
    provenance = acceptance_provenance()
    policy = load_yaml(ACCEPTANCE) if ACCEPTANCE.is_file() else {}
    checks = {
        'product_popularity': product_popularity(tables, policy),
        'order_calendar': calendar_patterns(tables, policy),
        'cross_profile_consistency': profile_consistency(cfg, tables, policy),
        'independent_process_reproducibility': independent_reproducibility(),
        'original_acceptance_yaml_provenance': provenance,
    }
    statuses = [r['status'] for r in checks.values()]
    decision = 'FAIL' if 'FAIL' in statuses else 'PASS' if all(s == 'PASS' for s in statuses) else 'NOT_READY'
    report = {'profile': 'SMALL', 'checks': checks, 'additional_checks_decision': decision,
              'release_decision': 'NOT_READY' if decision == 'PASS' else decision,
              'note': 'Aanvullende toetsen alleen; centrale contract- en statistische resultaten apart behouden.'}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
    print(json.dumps({'statuses': {k: v['status'] for k, v in checks.items()},
                      'decision': report['release_decision'], 'report': str(OUTPUT)},
                     ensure_ascii=False, indent=2))
    if decision == 'FAIL':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
