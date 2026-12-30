"""Zelfstandige SMALL-hergeneratie volgens eerder vastgelegde hash/record-regels.

Deze reconstructie is expliciet een kandidaatimplementatie: byte-identiteit
met eerdere bronmodules wordt niet aangenomen maar moet worden aangetoond.
"""
import hashlib,json,collections,bisect
from datetime import date,datetime,timedelta,timezone
from decimal import Decimal,ROUND_HALF_UP
from functools import lru_cache
from itertools import accumulate
import yaml

SEED=20261229

def u64(entity,rid,field,draw=0):
    key=['mdp-record-hash-v1',SEED,entity,rid,field,draw]
    raw=json.dumps(key,ensure_ascii=False,separators=(',',':')).encode()
    return int.from_bytes(hashlib.sha256(raw).digest()[:8],'big')

def idx(n,entity,rid,field):
    assert 0<n<=2**64
    lim=2**64-(2**64%n)
    draw=0
    while True:
        x=u64(entity,rid,field,draw)
        if x<lim:return x%n
        draw+=1

def weighted(vals,weights,entity,rid,field):
    ticket=idx(sum(weights),entity,rid,field)
    for value,weight in zip(vals,weights):
        if ticket<weight:return value
        ticket-=weight
    raise RuntimeError('weights')

def choice(mapping,entity,rid,field):
    return weighted(list(mapping),list(mapping.values()),entity,rid,field)

def customer(i,cfg):
    rid=f'C{i:08d}';c=cfg['customers'];reg=c['registration']
    start=date.fromisoformat(reg['earliest']);end=date.fromisoformat(reg['latest'])
    return dict(customer_id=rid,country=choice(c['countries'],'customers',rid,'country'),
        segment=choice(c['segments'],'customers',rid,'segment'),
        registration_date=start+timedelta(days=idx((end-start).days+1,'customers',rid,'registration_date')),
        active=choice({'true':c['active']['true_weight'],'false':c['active']['false_weight']},'customers',rid,'active')=='true')

def product(i,cfg):
    rid=f'P{i:06d}';p=cfg['products'];category=choice(p['categories'],'products',rid,'category')
    low,high=[int(Decimal(x)*100) for x in p['price_bands_eur'][category]]
    cents=low+idx(high-low+1,'products',rid,'unit_price_eur')
    return dict(product_id=rid,product_name=f'{category} product {i:06d}',category=category,
      unit_price_eur=(Decimal(cents)/100).quantize(Decimal('0.01')),
      active=choice({'true':p['active']['true_weight'],'false':p['active']['false_weight']},'products',rid,'active')=='true')

def zone(i,cfg):
    for z in cfg['orders']['item_count']['zones']:
        if z['order_index_from']<=i<=z['order_index_to']:
            return (300,80,z['weights']) if z['order_index_to']==1000 else ((12000,500,z['weights']) if z['order_index_to']==50000 else (250000,3000,z['weights']))
    raise ValueError(i)

@lru_cache(maxsize=8)
def calendar(start,end,years,months,weekdays):
    d=date.fromisoformat(start[:10]);end=date.fromisoformat(end[:10]);days=[];weights=[];yw=dict(years)
    while d<end:
        days.append(d);weights.append(int(yw[str(d.year)])*months[d.month-1]*weekdays[d.weekday()]);d+=timedelta(days=1)
    return days,list(accumulate(weights))

def order(i,cfg):
    rid=f'O{i:010d}';pool,_,_=zone(i,cfg)
    candidates=[customer(1+idx(pool,'orders',rid,f'customer_candidate_{slot}'),cfg) for slot in range(8)]
    weights=[cfg['orders']['customer_selection']['segment_weights'][c['segment']] for c in candidates]
    c=weighted(candidates,weights,'orders',rid,'customer_choice')
    tm=cfg['orders']['time_model'];period=cfg['period']
    days,cum=calendar(period['start_inclusive'],period['end_exclusive'],tuple(tm['year_weights'].items()),tuple(tm['monthly_weights']),tuple(tm['weekday_weights_monday_to_sunday']))
    start=bisect.bisect_left(days,max(c['registration_date'],days[0]))
    prev=cum[start-1] if start else 0
    ticket=prev+idx(cum[-1]-prev,'orders',rid,'order_day')
    d=days[bisect.bisect_right(cum,ticket)]
    dt=datetime(d.year,d.month,d.day,tzinfo=timezone.utc)+timedelta(seconds=idx(86400,'orders',rid,'second_of_day'))
    return dict(order_id=rid,customer_id=c['customer_id'],order_date=dt,
      status=choice(cfg['orders']['statuses'],'orders',rid,'status'),channel=choice(cfg['orders']['channels'],'orders',rid,'channel'))

def items(i,cfg):
    _,pool,weights=zone(i,cfg);oid=f'O{i:010d}'
    count=weighted(list(range(1,len(weights)+1)),weights,'orders',oid,'item_count')
    ranks=list(range(1,pool+1));rankweights=[max(1,10000//r) for r in ranks]
    q=cfg['order_items']['quantity'];d=cfg['order_items']['discounts'];out=[]
    for line in range(1,count+1):
        rid=f'{oid}:{line}'
        rank=weighted(ranks,rankweights,'order_items',rid,'product_rank')
        p=product(rank,cfg)
        out.append(dict(order_id=oid,line_number=line,product_id=p['product_id'],
          quantity=weighted(q['values'],q['weights'],'order_items',rid,'quantity'),
          unit_price_eur=p['unit_price_eur'],
          discount_pct=Decimal(weighted(d['values_pct'],d['weights'],'order_items',rid,'discount_pct'))))
    return out

def generate(cfg):
    return ([customer(i,cfg) for i in range(1,301)],
            [product(i,cfg) for i in range(1,81)],
            [order(i,cfg) for i in range(1,1001)],
            [row for i in range(1,1001) for row in items(i,cfg)])

def canonical(x):
    if isinstance(x,(date,datetime)):return x.isoformat()
    if isinstance(x,Decimal):return format(x,'f')
    if isinstance(x,dict):return {k:canonical(v) for k,v in sorted(x.items())}
    if isinstance(x,list):return [canonical(v) for v in x]
    return x

def digest(x):return hashlib.sha256(json.dumps(canonical(x),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
