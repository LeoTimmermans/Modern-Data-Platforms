"""Fail-closed release-gate voor MDP Retail SMALL v2.
Plaats in dataset/tests. Leest bestaande rapporten en configuraties; wijzigt geen brondata.
Prefixvergelijkingen worden uitsluitend PASS wanneer echte profielbewijzen aanwezig zijn.
"""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'config'
REPORTS = ROOT / 'reports' / 'acceptance'


def check(status, reason, **details):
    return {'status': status, 'reason': reason, **details}


def read_yaml(name):
    import yaml
    path = CONFIG / name
    if not path.is_file():
        return None, check('NOT_READY', 'Configuratie ontbreekt', file=str(path))
    try:
        value = yaml.safe_load(path.read_text(encoding='utf-8'))
        if not isinstance(value, dict):
            raise ValueError('YAML-root moet een mapping zijn')
        return value, check('PASS', 'YAML leesbaar', sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    except Exception as exc:
        return None, check('FAIL', f'Configuratie ongeldig: {exc}')


def read_report(name):
    path = REPORTS / name
    if not path.is_file():
        return None, check('NOT_READY', 'Acceptatierapport ontbreekt', file=str(path))
    try:
        obj = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(obj, dict):
            raise ValueError('JSON-root moet een object zijn')
        return obj, check('PASS', 'Rapport leesbaar', file=str(path))
    except Exception as exc:
        return None, check('FAIL', f'Rapport ongeldig: {exc}')


def profile_gate(profiles, stats):
    if profiles is None or stats is None:
        return check('NOT_READY', 'Profiel- of statistiekconfiguratie ontbreekt')
    declared = profiles.get('profiles', {})
    expected = {'SMALL': (300, 80, 1000), 'STANDARD': (12000, 500, 50000),
                'LARGE': (250000, 3000, 2000000)}
    discrepancies = []
    for name, sizes in expected.items():
        profile = declared.get(name, {})
        actual = tuple(profile.get(k) for k in ('customers', 'products', 'orders'))
        if actual != sizes or profile.get('selection') != 'canonical_prefix':
            discrepancies.append({'profile': name, 'actual': actual, 'expected': sizes,
                                  'selection': profile.get('selection')})
    internal = str(profiles.get('configuration_version', ''))
    expected_version = str(stats.get('profiles_config_version', ''))
    if internal != expected_version:
        discrepancies.append({'configuration_version': internal,
                              'expected_from_statistics': expected_version})
    return check('FAIL' if discrepancies else 'PASS',
                 'Profielgroottes, prefixbeleid en interne versie gecontroleerd',
                 discrepancies=discrepancies)


def config_gate(profiles, distribution, stats, acceptance):
    issues = []
    if any(v is None for v in (profiles, distribution, stats, acceptance)):
        return check('NOT_READY', 'Niet alle configuraties beschikbaar')
    seed = profiles.get('randomness', {}).get('master_seed')
    if seed != distribution.get('master_seed') or seed != 20261229:
        issues.append('master_seed mismatch')
    if profiles.get('randomness', {}).get('algorithm') != stats.get('algorithm'):
        issues.append('v1 record-hash algoritme mismatch')
    if distribution.get('algorithm') != 'mdp-quota-v2':
        issues.append('v2 quota-algoritme mismatch')
    if acceptance.get('source_statistics_version') != stats.get('statistics_version'):
        issues.append('statistiekversie mismatch')
    if acceptance.get('source_contract_version') != stats.get('contract_version'):
        issues.append('contractversie mismatch')
    if acceptance.get('source_profiles_config_version') != stats.get('profiles_config_version'):
        issues.append('profielreferentie mismatch')
    if distribution.get('status', '').lower() not in ('approved', 'released'):
        issues.append('distributieconfiguratie niet goedgekeurd')
    if acceptance.get('status', '').upper() != 'APPROVED':
        issues.append('acceptatieconfiguratie niet goedgekeurd')
    if acceptance.get('additional_checks', {}).get('original_acceptance_yaml_provenance', {}).get('status') != 'APPROVED_NEW_NORMATIVE':
        issues.append('nieuwe normatieve acceptatie-YAML niet formeel vastgesteld')
    approval_record = REPORTS / 'SMALL_V2_APPROVAL_RECORD.json'
    if not approval_record.is_file():
        issues.append('ondertekend/registreerd goedkeuringsrecord ontbreekt')
    else:
        record = json.loads(approval_record.read_text(encoding='utf-8'))
        if record.get('approval', {}).get('decision') != 'APPROVED':
            issues.append('goedkeuringsbesluit ontbreekt')
        for name, expected_hash in record.get('after_sha256', {}).items():
            path = CONFIG / name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
                issues.append('configuratiehash mismatch: ' + name)
    return check('NOT_READY' if issues else 'PASS', 'Versies, algoritmen, seed en approvals', issues=issues)


def report_gates():
    central, central_load = read_report('SMALL_V2_CENTRAL_ACCEPTANCE.json')
    extra, extra_load = read_report('SMALL_V2_REMAINING_CHECKS.json')
    calendar, calendar_load = read_report('SMALL_V2_CONDITIONAL_CALENDAR.json')
    checks = {'central_report': central_load, 'additional_report': extra_load,
              'calendar_report': calendar_load}
    if central is not None:
        valid = (central.get('contract', {}).get('passed') is True
                 and central.get('statistics_v1', {}).get('failed_checks') == 0
                 and central.get('statistics_v1', {}).get('marginal_and_zone_passed') is True
                 and central.get('customer_selection_by_segment', {}).get('status') == 'PASS'
                 and central.get('independent_revenue_recalculation', {}).get('status') == 'PASS')
        checks['central_acceptance'] = check('PASS' if valid else 'FAIL', 'Contract en basistoetsen')
    if extra is not None:
        selected = extra.get('checks', {})
        for name in ('product_popularity', 'independent_process_reproducibility'):
            status = selected.get(name, {}).get('status', 'NOT_READY')
            checks[name] = check(status, 'Resultaat uit aanvullend rapport')
    if calendar is not None:
        passed = (calendar.get('status') == 'PASS' and not calendar.get('invalid_dates')
                  and all(calendar.get('checks', {}).get(k, {}).get('status') == 'PASS'
                          for k in ('month', 'weekday', 'year')))
        checks['conditional_calendar'] = check('PASS' if passed else 'FAIL', 'Conditionele kalendercontrole')
    return checks


def prefix_gate():
    """Lees daadwerkelijke grensproefrapporten; accepteer geen verzonnen PASS."""
    standard, standard_load = read_report('SMALL_V2_PROFILE_PREFIX_TRIAL.json')
    large, large_load = read_report('SMALL_V2_LARGE_BOUNDARY.json')
    if standard is None or large is None:
        return check('NOT_READY', 'STANDARD- of LARGE-bewijsrapport ontbreekt',
                     standard_report=standard_load, large_report=large_load)
    required_standard = (
        'customers_SMALL_in_STANDARD', 'products_SMALL_in_STANDARD',
        'orders_SMALL_in_STANDARD', 'order_items_SMALL_in_STANDARD',
    )
    required_large = (
        'customers_prefix', 'products_prefix', 'orders_prefix_in_LARGE_zone',
        'order_items_prefix', 'large_boundary_order',
    )
    def verified(report, keys):
        checks = report.get('checks', {})
        if not isinstance(checks, dict):
            return False
        for key in keys:
            entry = checks.get(key, {})
            if not isinstance(entry, dict) or entry.get('status') != 'PASS':
                return False
            if key != 'large_boundary_order':
                left = entry.get('small_sha256')
                right = entry.get('expanded_prefix_sha256', entry.get('expanded_sha256'))
                if not left or not right or left != right:
                    return False
        return True
    standard_pass = verified(standard, required_standard)
    large_pass = verified(large, required_large)
    if not standard_pass or not large_pass:
        return check('FAIL', 'Ontbrekend of afwijkend prefixbewijs',
                     standard_pass=standard_pass, large_pass=large_pass)
    return check('PASS', 'STANDARD- en LARGE-grensrapporten consistent',
                 standard_pass=True, large_pass=True,
                 scope='Gerichte grensproeven; geen volledige STANDARD/LARGE-acceptatie',
                 provenance='Bestaande lokale JSON-rapporten; geen onafhankelijke bronattestatie')


def main():
    configs = {}
    checks = {}
    names = {
        'profiles': 'RETAIL_DATASET_PROFILES_v1.1.yaml',
        'distribution': 'RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml',
        'statistics': 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml',
        'acceptance': 'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml',
    }
    for key, name in names.items():
        configs[key], checks['load_' + key] = read_yaml(name)
    checks['profile_configuration'] = profile_gate(configs['profiles'], configs['statistics'])
    checks['configuration_approval'] = config_gate(configs['profiles'], configs['distribution'],
                                                   configs['statistics'], configs['acceptance'])
    checks.update(report_gates())
    checks['standard_large_prefix'] = prefix_gate()
    failures = [k for k, v in checks.items() if v['status'] == 'FAIL']
    pending = [k for k, v in checks.items() if v['status'] == 'NOT_READY']
    decision = 'READY' if not failures and not pending else 'NOT_READY'
    result = {'profile': 'SMALL', 'generator_version': 'v2', 'checks': checks,
              'failed_gates': failures, 'pending_gates': pending,
              'release_decision': decision, 'automatic_publication': False}
    REPORTS.mkdir(parents=True, exist_ok=True)
    target = REPORTS / 'SMALL_V2_RELEASE_GATE.json'
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
    print(json.dumps({'release_decision': decision, 'failed_gates': failures,
                      'pending_gates': pending, 'report': str(target)},
                     indent=2, ensure_ascii=False))
    if decision != 'READY':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
