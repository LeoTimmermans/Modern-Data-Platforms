"""Centrale, niet-mutatieve contractvalidatie voor vier MDP-retailentiteiten.

De validator neemt iterables van dictionaries, materialiseert die voor checks
in geheugen en geeft een gestructureerd rapport terug. Geen I/O of publicatie.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Iterable
from retail_determinism_v1 import net_line_amount

SCHEMA = {
 'customers': ('customer_id','country','segment','registration_date','active'),
 'products': ('product_id','product_name','category','unit_price_eur','active'),
 'orders': ('order_id','customer_id','order_date','status','channel'),
 'order_items': ('order_id','line_number','product_id','quantity','unit_price_eur','discount_pct'),
}

@dataclass(frozen=True)
class Issue:
    code: str
    table: str
    row: int
    detail: str


def validate_retail(customers: Iterable[dict], products: Iterable[dict],
                    orders: Iterable[dict], order_items: Iterable[dict],
                    cfg: dict, max_issues: int = 100) -> dict:
    """Valideer contract, relaties, bedragen en indicatieve statistieken.

    `max_issues` beperkt de omvang van het rapport; aantallen na de limiet
    worden niet volledig geteld. Een rapport is alleen 'passed' zonder issues.
    """
    if max_issues < 1:
        raise ValueError('max_issues moet positief zijn')
    tables = {k:list(v) for k,v in zip(SCHEMA,(customers,products,orders,order_items))}
    issues=[]; truncated=False
    def err(code,table,row,detail):
        nonlocal truncated
        if len(issues)<max_issues:issues.append(Issue(code,table,row,str(detail)))
        else:truncated=True
    ids={}; lookup={}
    keys={'customers':lambda r:r['customer_id'], 'products':lambda r:r['product_id'],
          'orders':lambda r:r['order_id'], 'order_items':lambda r:(r['order_id'],r['line_number'])}
    for table,rows in tables.items():
        seen=set(); good={}
        for i,row in enumerate(rows,1):
            if not isinstance(row,dict):err('ROW_TYPE',table,i,'Rij is geen dictionary');continue
            missing=set(SCHEMA[table])-set(row)
            extra=set(row)-set(SCHEMA[table])
            if missing or extra:err('SCHEMA',table,i,f'missing={sorted(missing)}, extra={sorted(extra)}')
            if missing:continue
            if any(row[k] is None or (isinstance(row[k],str) and not row[k].strip()) for k in SCHEMA[table]):
                err('NULL_OR_EMPTY',table,i,'Verplicht veld ontbreekt of is leeg')
                continue
            try:key=keys[table](row)
            except (KeyError,TypeError):err('KEY_TYPE',table,i,'Sleutel niet leesbaar');continue
            if key in seen:err('DUPLICATE_KEY',table,i,key)
            seen.add(key);good[key]=row
            try:
                if table=='customers':
                    assert isinstance(row['customer_id'],str) and isinstance(row['country'],str)
                    assert row['country'] in cfg['customers']['countries']
                    assert row['segment'] in cfg['customers']['segments']
                    assert isinstance(row['registration_date'],date) and not isinstance(row['registration_date'],datetime)
                    assert type(row['active']) is bool
                elif table=='products':
                    assert isinstance(row['product_id'],str) and isinstance(row['product_name'],str)
                    assert row['category'] in cfg['products']['categories']
                    assert type(row['active']) is bool
                    assert isinstance(row['unit_price_eur'],Decimal)
                    assert row['unit_price_eur'].is_finite() and row['unit_price_eur']>=0
                    assert row['unit_price_eur'].as_tuple().exponent==-2
                elif table=='orders':
                    assert isinstance(row['order_id'],str) and isinstance(row['customer_id'],str)
                    assert row['status'] in cfg['orders']['statuses']
                    assert row['channel'] in cfg['orders']['channels']
                    assert isinstance(row['order_date'],datetime) and row['order_date'].utcoffset().total_seconds()==0
                    assert row['order_date'].tzinfo is not None
                    start=datetime.fromisoformat(cfg['period']['start_inclusive'].replace('Z','+00:00'))
                    end=datetime.fromisoformat(cfg['period']['end_exclusive'].replace('Z','+00:00'))
                    assert start <= row['order_date'] < end
                else:
                    assert isinstance(row['order_id'],str) and isinstance(row['product_id'],str)
                    assert type(row['line_number']) is int and row['line_number']>=1
                    assert type(row['quantity']) is int and row['quantity']>=1
                    for field in ('unit_price_eur','discount_pct'):
                        value=row[field]
                        assert isinstance(value,Decimal) and value.is_finite()
                        assert value.as_tuple().exponent==-2
                    assert row['unit_price_eur']>=0
                    assert Decimal('0')<=row['discount_pct']<=Decimal('100')
            except (AssertionError,TypeError,ValueError,AttributeError,OverflowError):
                err('FIELD_CONTRACT',table,i,'Type, waarde, bereik of tijdzone ongeldig')
        ids[table]=seen;lookup[table]=good
    lines_per_order=Counter();status=Counter();channels=Counter()
    for i,r in enumerate(tables['orders'],1):
        if not isinstance(r,dict) or not all(k in r for k in SCHEMA['orders']):continue
        if r['customer_id'] not in ids['customers']:err('FK_CUSTOMER','orders',i,r['customer_id'])
        else:
            c=lookup['customers'][r['customer_id']]
            if isinstance(r['order_date'],datetime) and isinstance(c['registration_date'],date):
                if r['order_date'].date()<c['registration_date']:err('ORDER_BEFORE_REGISTRATION','orders',i,r['order_id'])
        status[r['status']]+=1;channels[r['channel']]+=1
    revenue=Decimal('0.00');discounts=Counter()
    for i,r in enumerate(tables['order_items'],1):
        if not isinstance(r,dict) or not all(k in r for k in SCHEMA['order_items']):continue
        if r['order_id'] not in ids['orders']:err('FK_ORDER','order_items',i,r['order_id'])
        if r['product_id'] not in ids['products']:err('FK_PRODUCT','order_items',i,r['product_id'])
        lines_per_order[r['order_id']]+=1
        try:
            discounts['zero' if r['discount_pct']==0 else 'positive']+=1
            if lookup['orders'].get(r['order_id'],{}).get('status')=='Completed':
                revenue+=net_line_amount(r['quantity'],r['unit_price_eur'],r['discount_pct'])
        except (ValueError,TypeError,ArithmeticError):err('AMOUNT','order_items',i,'Regelbedrag ongeldig')
    for order_id in ids['orders']:
        if lines_per_order[order_id]==0:err('ORDER_WITHOUT_ITEMS','orders',0,order_id)
    # Verdelingen zijn informatief totdat formele toleranties zijn vastgesteld.
    return {
      'passed':not issues and not truncated,
      'issue_count_reported':len(issues),
      'issues_truncated':truncated,
      'issues':[asdict(x) for x in issues],
      'record_counts':{k:len(v) for k,v in tables.items()},
      'metrics':{'realized_revenue_eur':str(revenue),
                 'completed_orders':status['Completed'],
                 'cancelled_orders':status['Cancelled'],
                 'channel_counts':dict(channels),
                 'discount_cases':dict(discounts)},
      'statistical_tolerance_check':'not_implemented',
      'reproducibility_check':'not_implemented',
    }
