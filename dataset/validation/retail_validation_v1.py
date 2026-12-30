"""Centrale contractvalidatie voor MDP Retail v1.0.

Controleert vier tabellen in geheugen. Geeft een rapport terug, publiceert niets.
Statistische acceptatie en cross-run-reproduceerbaarheid zijn aparte gates.
"""
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from retail_determinism_v1 import net_line_amount

SCHEMAS = {
    'customers': {'customer_id','country','segment','registration_date','active'},
    'products': {'product_id','product_name','category','unit_price_eur','active'},
    'orders': {'order_id','customer_id','order_date','status','channel'},
    'order_items': {'order_id','line_number','product_id','quantity','unit_price_eur','discount_pct'},
}


def validate_retail(customers, products, orders, order_items, cfg, max_issues=100):
    """Valideer PK/FK, verplichte waarden, typen, relaties en omzet.

    `passed` heeft alleen betrekking op de controles in deze module.
    """
    if max_issues < 1:
        raise ValueError('max_issues moet positief zijn')
    tables = dict(zip(SCHEMAS, map(list, (customers,products,orders,order_items))))
    issues=[]; truncated=False
    def add(code, table, row, detail):
        nonlocal truncated
        if len(issues) < max_issues:
            issues.append({'code':code,'table':table,'row':row,'detail':str(detail)})
        else: truncated=True
    pk={}; lookup={}
    for table, rows in tables.items():
        seen=set(); by_key={}
        for i,r in enumerate(rows,1):
            if not isinstance(r,dict):
                add('ROW_TYPE',table,i,'Geen dictionary');continue
            missing=SCHEMAS[table]-r.keys()
            extra=r.keys()-SCHEMAS[table]
            if missing or extra:
                add('SCHEMA',table,i,f'missing={sorted(missing)} extra={sorted(extra)}')
            if missing:continue
            if any(v is None or (isinstance(v,str) and not v.strip()) for v in r.values()):
                add('NULL_OR_EMPTY',table,i,'Verplicht veld ontbreekt');continue
            try:
                key=(r['order_id'],r['line_number']) if table=='order_items' else r[{
                    'customers':'customer_id','products':'product_id','orders':'order_id'}[table]]
                if key in seen:add('DUPLICATE_KEY',table,i,key)
                seen.add(key);by_key[key]=r
                if table=='customers':
                    assert isinstance(r['customer_id'],str)
                    assert r['country'] in cfg['customers']['countries']
                    assert r['segment'] in cfg['customers']['segments']
                    assert isinstance(r['registration_date'],date) and not isinstance(r['registration_date'],datetime)
                    assert type(r['active']) is bool
                elif table=='products':
                    assert isinstance(r['product_id'],str) and isinstance(r['product_name'],str)
                    assert r['category'] in cfg['products']['categories']
                    assert type(r['active']) is bool
                    assert isinstance(r['unit_price_eur'],Decimal) and r['unit_price_eur'].is_finite()
                    assert r['unit_price_eur']>=0 and r['unit_price_eur'].as_tuple().exponent==-2
                elif table=='orders':
                    assert isinstance(r['order_id'],str) and isinstance(r['customer_id'],str)
                    assert r['status'] in cfg['orders']['statuses'] and r['channel'] in cfg['orders']['channels']
                    assert isinstance(r['order_date'],datetime) and r['order_date'].tzinfo is not None
                    assert r['order_date'].utcoffset().total_seconds()==0
                    start=datetime.fromisoformat(cfg['period']['start_inclusive'].replace('Z','+00:00'))
                    end=datetime.fromisoformat(cfg['period']['end_exclusive'].replace('Z','+00:00'))
                    assert start<=r['order_date']<end
                else:
                    assert isinstance(r['order_id'],str) and isinstance(r['product_id'],str)
                    assert type(r['line_number']) is int and r['line_number']>=1
                    assert type(r['quantity']) is int and r['quantity']>=1
                    for field in ('unit_price_eur','discount_pct'):
                        assert isinstance(r[field],Decimal) and r[field].is_finite()
                        assert r[field].as_tuple().exponent==-2
                    assert r['unit_price_eur']>=0 and Decimal('0')<=r['discount_pct']<=Decimal('100')
            except (AssertionError,TypeError,ValueError,KeyError,AttributeError,OverflowError) as exc:
                add('FIELD_CONTRACT',table,i,type(exc).__name__)
        pk[table]=seen;lookup[table]=by_key
    line_count=Counter();statuses=Counter();channels=Counter();discounts=Counter()
    revenue=Decimal('0.00')
    for i,r in enumerate(tables['orders'],1):
        if not isinstance(r,dict) or not SCHEMAS['orders']<=r.keys():continue
        if r['customer_id'] not in pk['customers']:
            add('FK_CUSTOMER','orders',i,r['customer_id'])
        else:
            customer=lookup['customers'][r['customer_id']]
            if isinstance(r['order_date'],datetime) and isinstance(customer['registration_date'],date):
                if r['order_date'].date()<customer['registration_date']:
                    add('ORDER_BEFORE_REGISTRATION','orders',i,r['order_id'])
        statuses[r['status']]+=1;channels[r['channel']]+=1
    for i,r in enumerate(tables['order_items'],1):
        if not isinstance(r,dict) or not SCHEMAS['order_items']<=r.keys():continue
        if r['order_id'] not in pk['orders']:add('FK_ORDER','order_items',i,r['order_id'])
        if r['product_id'] not in pk['products']:add('FK_PRODUCT','order_items',i,r['product_id'])
        line_count[r['order_id']]+=1
        try:
            discounts['zero' if r['discount_pct']==0 else 'positive']+=1
            if lookup['orders'].get(r['order_id'],{}).get('status')=='Completed':
                revenue+=net_line_amount(r['quantity'],r['unit_price_eur'],r['discount_pct'])
        except (ValueError,TypeError,ArithmeticError):
            add('AMOUNT','order_items',i,'Ongeldig regelbedrag')
    for order_id in pk['orders']:
        if not line_count[order_id]:add('ORDER_WITHOUT_ITEMS','orders',0,order_id)
    return {
        'passed':not issues and not truncated,
        'issues':issues,'issue_count_reported':len(issues),'issues_truncated':truncated,
        'record_counts':{k:len(v) for k,v in tables.items()},
        'metrics':{'realized_revenue_eur':str(revenue),
                   'completed_orders':statuses['Completed'],'cancelled_orders':statuses['Cancelled'],
                   'channel_counts':dict(channels),'discount_cases':dict(discounts)},
        'statistical_tolerance_check':'not_implemented',
        'reproducibility_check':'not_implemented',
    }
