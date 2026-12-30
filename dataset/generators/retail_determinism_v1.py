"""Deterministische randomprimitieven voor MDP Retail, algoritmeversie 1.

Dit is geen volledige retailgenerator. Het modulecontract is onafhankelijk van
iteratievolgorde en globale RNG-toestand. SHA-256 is hier een stabiele
pseudo-random afleiding, geen beveiligings- of privacygarantie.
"""
from __future__ import annotations
import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP

ALGORITHM_VERSION = 'mdp-record-hash-v1'
MASTER_SEED = 20261229


def _canonical_payload(seed: int, entity: str, record_id: str,
                       field: str, draw: int = 0) -> bytes:
    """Canonieke UTF-8 serialisatie; veldnamen en ID's zijn case-sensitive."""
    if not all(isinstance(x, str) and x for x in (entity, record_id, field)):
        raise ValueError('entity, record_id en field moeten niet-lege strings zijn')
    if not isinstance(seed, int) or seed < 0 or not isinstance(draw, int) or draw < 0:
        raise ValueError('seed en draw moeten niet-negatieve gehele getallen zijn')
    data = [ALGORITHM_VERSION, seed, entity, record_id, field, draw]
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def random_u64(seed: int, entity: str, record_id: str,
               field: str, draw: int = 0) -> int:
    """Eerste 64 bits (big endian) van SHA-256 over de canonieke sleutel."""
    digest = hashlib.sha256(_canonical_payload(seed, entity, record_id, field, draw)).digest()
    return int.from_bytes(digest[:8], 'big')


def uniform_index(n: int, seed: int, entity: str, record_id: str,
                  field: str) -> int:
    """Onbevooroordeelde keuze in [0,n), met rejection sampling."""
    if not isinstance(n, int) or not 1 <= n <= 2**64:
        raise ValueError('n moet tussen 1 en 2**64 liggen')
    limit = 2**64 - (2**64 % n)
    draw = 0
    while True:
        value = random_u64(seed, entity, record_id, field, draw)
        if value < limit:
            return value % n
        draw += 1


def uniform_decimal_01(seed: int, entity: str, record_id: str,
                       field: str) -> Decimal:
    """Exacte fractie in [0,1), zonder float-conversie."""
    return Decimal(random_u64(seed, entity, record_id, field)) / Decimal(2**64)


def choose(values: tuple[str, ...], seed: int, entity: str,
           record_id: str, field: str) -> str:
    """Kies uit een stabiel geordende, versiebeheerde waardenlijst."""
    if not values:
        raise ValueError('Lege waardenlijst')
    return values[uniform_index(len(values), seed, entity, record_id, field)]


def net_line_amount(quantity: int, unit_price_eur: Decimal,
                    discount_pct: Decimal) -> Decimal:
    """Financiele regel volgens Retail Data Contract 1.0."""
    if quantity < 1 or unit_price_eur < 0 or not Decimal(0) <= discount_pct <= Decimal(100):
        raise ValueError('Ongeldige orderregel')
    gross = Decimal(quantity) * unit_price_eur
    return (gross * (Decimal(1) - discount_pct / Decimal(100))).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP)


if __name__ == '__main__':
    for idx in (1, 2, 1000):
        rid = f'O{idx:010d}'
        print(rid, random_u64(MASTER_SEED, 'orders', rid, 'status'),
              choose(('Completed', 'Cancelled'), MASTER_SEED, 'orders', rid, 'status'))
