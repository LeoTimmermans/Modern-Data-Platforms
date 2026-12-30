"""MDP Retail: deterministische Orders en OrderItems (ontwerpimplementatie).

Bouwt voort op retail_determinism_v1.py en retail_entities_v1.py.
Geen publicatie naar schijf; resultaten zijn reproduceerbare Python-records.
"""
from __future__ import annotations
from bisect import bisect_left, bisect_right
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from functools import lru_cache
from itertools import accumulate
from typing import Mapping
from retail_determinism_v1 import MASTER_SEED, uniform_index, net_line_amount
from retail_entities_v1 import generate_customer, generate_product, weighted_choice


def weighted_values(values: list, weights: list[int], entity: str, rid: str,
                    field: str, seed: int = MASTER_SEED):
    """Selecteer een waarde met positieve gehele gewichten, zonder float."""
    if not values or len(values) != len(weights) or any(type(w) is not int or w <= 0 for w in weights):
        raise ValueError('Ongeldige waarden/gewichten')
    total = sum(weights)
    if total > 2**64:
        raise ValueError('Gewichtensom te groot')
    ticket = uniform_index(total, seed, entity, rid, field)
    return values[bisect_right(list(accumulate(weights)), ticket)]


def _zone(order_index: int, cfg: dict) -> tuple[int, int, list[int]]:
    """Poolgrenzen en aantalsgewichten zijn uitsluitend afhankelijk van orderindex."""
    for zone in cfg['orders']['item_count']['zones']:
        if zone['order_index_from'] <= order_index <= zone['order_index_to']:
            upper = zone['order_index_to']
            if upper == 1000:
                return 300, 80, zone['weights']
            if upper == 50000:
                return 12000, 500, zone['weights']
            return 250000, 3000, zone['weights']
    raise ValueError('Orderindex valt buiten de canonieke wereld')


@lru_cache(maxsize=16)
def _calendar(cfg_start: str, cfg_end: str, years: tuple, months: tuple,
              weekdays: tuple) -> tuple[tuple[date, ...], tuple[int, ...]]:
    """Voorberekende kalendergewichten, onafhankelijk van profiel en record."""
    start = date.fromisoformat(cfg_start[:10])
    end = date.fromisoformat(cfg_end[:10])
    days, weights = [], []
    d = start
    year_weights = dict(years)
    while d < end:
        days.append(d)
        weights.append(int(year_weights[str(d.year)]) * months[d.month-1] * weekdays[d.weekday()])
        d += timedelta(days=1)
    if not days:
        raise ValueError('Lege orderperiode')
    return tuple(days), tuple(accumulate(weights))


def _order_date(customer: dict, cfg: dict, rid: str, seed: int) -> datetime:
    """Kies een kalenderdag >= registratiedatum en een seconde in UTC."""
    time = cfg['orders']['time_model']
    period = cfg['period']
    days, cumulative = _calendar(period['start_inclusive'], period['end_exclusive'],
                                  tuple(time['year_weights'].items()),
                                  tuple(time['monthly_weights']),
                                  tuple(time['weekday_weights_monday_to_sunday']))
    earliest = max(customer['registration_date'], days[0])
    start_idx = bisect_left(days, earliest)
    if start_idx >= len(days):
        raise ValueError('Klant heeft geen geldige orderdatum')
    previous = cumulative[start_idx-1] if start_idx else 0
    ticket = previous + uniform_index(cumulative[-1] - previous, seed, 'orders', rid, 'order_day')
    day = days[bisect_right(cumulative, ticket)]
    second = uniform_index(86400, seed, 'orders', rid, 'second_of_day')
    return datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(seconds=second)


def _customer_for_order(index: int, cfg: dict, seed: int) -> dict:
    """Gewogen klantselectie met per-order indexpool; geen globale RNG."""
    rid = f'O{index:010d}'
    customer_max, _, _ = _zone(index, cfg)
    # Voor schaalbaarheid gebruikt dit ontwerp een vaste deterministische shortlist.
    # De shortlist is onafhankelijk van het gekozen profiel. Segmentweging wordt
    # op de kandidaten toegepast; hierdoor is het geen exacte globale weging.
    candidates = []
    for slot in range(8):
        ci = 1 + uniform_index(customer_max, seed, 'orders', rid, f'customer_candidate_{slot}')
        candidates.append(generate_customer(ci, cfg, seed))
    weights = [cfg['orders']['customer_selection']['segment_weights'][c['segment']]
               for c in candidates]
    return weighted_values(candidates, weights, 'orders', rid, 'customer_choice', seed)


def generate_order(index: int, cfg: dict, seed: int = MASTER_SEED) -> dict:
    """Genereer een order conform het kerncontract."""
    if index < 1:
        raise ValueError('Orderindex moet positief zijn')
    _zone(index, cfg)
    rid = f'O{index:010d}'
    customer = _customer_for_order(index, cfg, seed)
    return {
        'order_id': rid,
        'customer_id': customer['customer_id'],
        'order_date': _order_date(customer, cfg, rid, seed),
        'status': weighted_choice(cfg['orders']['statuses'], 'orders', rid, 'status', seed),
        'channel': weighted_choice(cfg['orders']['channels'], 'orders', rid, 'channel', seed),
    }


def generate_order_items(index: int, cfg: dict, seed: int = MASTER_SEED) -> list[dict]:
    """Genereer alle regels van een order met stabiele (order_id, line_number)."""
    _, product_max, count_weights = _zone(index, cfg)
    order_id = f'O{index:010d}'
    count = weighted_values(list(range(1, len(count_weights)+1)), count_weights,
                            'orders', order_id, 'item_count', seed)
    popularity = cfg['order_items']['product_popularity']
    if popularity['weight_formula'] != 'max_1_floor_10000_div_rank':
        raise ValueError('Onbekende populariteitsformule')
    ranks = list(range(1, product_max+1))
    rank_weights = [max(1, 10000//r) for r in ranks]
    q = cfg['order_items']['quantity']
    discounts = cfg['order_items']['discounts']
    result = []
    for line in range(1, count+1):
        rid = f'{order_id}:{line}'
        rank = weighted_values(ranks, rank_weights, 'order_items', rid, 'product_rank', seed)
        product = generate_product(rank, cfg, seed)
        quantity = weighted_values(q['values'], q['weights'], 'order_items', rid, 'quantity', seed)
        discount = Decimal(weighted_values(discounts['values_pct'], discounts['weights'],
                                           'order_items', rid, 'discount_pct', seed))
        result.append({
            'order_id': order_id,
            'line_number': line,
            'product_id': product['product_id'],
            'quantity': quantity,
            'unit_price_eur': product['unit_price_eur'],
            'discount_pct': discount,
        })
    return result


def generate_orders(count: int, cfg: dict, seed: int = MASTER_SEED) -> list[dict]:
    return [generate_order(i, cfg, seed) for i in range(1, count+1)]


def generate_all_order_items(count: int, cfg: dict, seed: int = MASTER_SEED) -> list[dict]:
    return [item for i in range(1, count+1) for item in generate_order_items(i, cfg, seed)]


def realized_revenue(orders: list[dict], items: list[dict]) -> Decimal:
    """Omzet exclusief btw, alleen voltooide orders, afgerond per regel."""
    completed = {o['order_id'] for o in orders if o['status'] == 'Completed'}
    return sum((net_line_amount(x['quantity'], x['unit_price_eur'], x['discount_pct'])
                for x in items if x['order_id'] in completed), Decimal('0.00'))
