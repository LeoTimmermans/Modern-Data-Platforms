"""MDP Retail: deterministische Customers- en Products-generatoren.

Ontwerpimplementatie, geen productie-release. Output bestaat uit Python-records;
geen bestanden worden stilzwijgend gepubliceerd. Vereist PyYAML voor config.
"""
from __future__ import annotations
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Mapping
import yaml
from retail_determinism_v1 import MASTER_SEED, uniform_index


def read_config(path: str | Path) -> dict:
    """Lees de versiebeheerde statistische YAML zonder dynamische code-evaluatie."""
    cfg = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    if cfg['algorithm'] != 'mdp-record-hash-v1' or cfg['contract_version'] != '1.0.0':
        raise ValueError('Onbekende algoritme- of contractversie')
    return cfg


def weighted_choice(weights: Mapping[str, int], entity: str, record_id: str,
                    field: str, seed: int = MASTER_SEED) -> str:
    """Kies exact uit integergewichten; YAML-invoervolgorde is normatief.

    Voor wijzigingen in de volgorde van opties is een nieuwe configuratieversie
    nodig. Dezelfde record-ID en veldnaam geven dezelfde keuze.
    """
    items = list(weights.items())
    if not items or any(type(w) is not int or w <= 0 for _, w in items):
        raise ValueError('Gewichten moeten positieve gehele getallen zijn')
    total = sum(w for _, w in items)
    if total > 2**64:
        raise ValueError('Gewichtensom te groot')
    ticket = uniform_index(total, seed, entity, record_id, field)
    for value, weight in items:
        if ticket < weight:
            return str(value)
        ticket -= weight
    raise AssertionError('Onbereikbare gewogen keuze')


def calendar_day(start: date, end: date, entity: str, record_id: str,
                 field: str, seed: int = MASTER_SEED) -> date:
    """Uniforme kalenderdag, beide grenzen inclusief."""
    n = (end - start).days + 1
    if n <= 0:
        raise ValueError('Ongeldig datumbereik')
    return start + timedelta(days=uniform_index(n, seed, entity, record_id, field))


def generate_customer(index: int, cfg: dict, seed: int = MASTER_SEED) -> dict:
    """Genereer een klant, zonder afhankelijkheid van andere records."""
    if index < 1:
        raise ValueError('Klantindex moet positief zijn')
    rid = f'C{index:08d}'
    section = cfg['customers']
    dates = section['registration']
    active = weighted_choice({'true': section['active']['true_weight'],
                              'false': section['active']['false_weight']},
                             'customers', rid, 'active', seed) == 'true'
    return {
        'customer_id': rid,
        'country': weighted_choice(section['countries'], 'customers', rid, 'country', seed),
        'segment': weighted_choice(section['segments'], 'customers', rid, 'segment', seed),
        'registration_date': calendar_day(date.fromisoformat(dates['earliest']),
                                          date.fromisoformat(dates['latest']),
                                          'customers', rid, 'registration_date', seed),
        'active': active,
    }


def generate_product(index: int, cfg: dict, seed: int = MASTER_SEED) -> dict:
    """Genereer product en exacte prijs in eurocenten.

    De productnaam is een transparant synthetisch label, geen merknaam.
    """
    if index < 1:
        raise ValueError('Productindex moet positief zijn')
    rid = f'P{index:06d}'
    section = cfg['products']
    category = weighted_choice(section['categories'], 'products', rid, 'category', seed)
    lo, hi = (Decimal(x) for x in section['price_bands_eur'][category])
    lo_cent = int(lo * 100)
    hi_cent = int(hi * 100)
    if lo_cent < 0 or hi_cent < lo_cent:
        raise ValueError('Ongeldige prijsband')
    cents = lo_cent + uniform_index(hi_cent - lo_cent + 1, seed, 'products', rid, 'unit_price_eur')
    active = weighted_choice({'true': section['active']['true_weight'],
                              'false': section['active']['false_weight']},
                             'products', rid, 'active', seed) == 'true'
    return {
        'product_id': rid,
        'product_name': f'{category} product {index:06d}',
        'category': category,
        'unit_price_eur': (Decimal(cents) / Decimal(100)).quantize(Decimal('0.01')),
        'active': active,
    }


def generate_customers(count: int, cfg: dict, seed: int = MASTER_SEED) -> list[dict]:
    if count < 0:
        raise ValueError('Aantal mag niet negatief zijn')
    return [generate_customer(i, cfg, seed) for i in range(1, count + 1)]


def generate_products(count: int, cfg: dict, seed: int = MASTER_SEED) -> list[dict]:
    if count < 0:
        raise ValueError('Aantal mag niet negatief zijn')
    return [generate_product(i, cfg, seed) for i in range(1, count + 1)]


if __name__ == '__main__':
    cfg = read_config(Path(__file__).with_name('RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'))
    print('Customers:', generate_customers(3, cfg))
    print('Products:', generate_products(3, cfg))
