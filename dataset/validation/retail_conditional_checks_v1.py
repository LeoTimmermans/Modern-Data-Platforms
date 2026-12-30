"""Conditionele audit SMALL, gebaseerd op de canonieke indexzones.

Resultaten zijn diagnostisch, behalve exact controleerbare financiële en
recordintegriteitsregels. De statistische toleranties komen uit YAML.
"""
from collections import Counter,defaultdict
from decimal import Decimal,ROUND_HALF_UP
from datetime import date,timedelta
from math import sqrt
from retail_small_integrated_v1 import idx,customer,zone,calendar,digest


def conditionals(customers,products,orders,items,cfg,accept):
    floor=accept['policy']['categorical_tolerance']['floor_proportion']
    z=accept['policy']['categorical_tolerance']['z_multiplier']
    out=[]
    def result(name,observed,expected,variance,n,notes=''):
        if n<=0:return
        delta=abs(observed-expected)/n
        tolerance=max(floor,z*sqrt(variance)/n)
        out.append({'name':name,'n':n,'observed':observed,'expected':round(expected,5),
                    'difference_pp':round(delta*100,4),'tolerance_pp':round(tolerance*100,4),
                    'status':'PASS' if delta<=tolerance+1e-12 else 'FAIL','notes':notes})
    # Segmentverdeling: exact per-order kandidaten, conditioneel op de gegenereerde klantpool.
    observed=Counter(next(c['segment'] for c in customers if c['customer_id']==o['customer_id']) for o in orders)
    expected=defaultdict(float);variance=defaultdict(float)
    for o in orders:
        oi=int(o['order_id'][1:]);pool,_,_=zone(oi,cfg);rid=o['order_id']
        candidates=[customer(1+idx(pool,'orders',rid,f'customer_candidate_{slot}'),cfg) for slot in range(8)]
        weights=[cfg['orders']['customer_selection']['segment_weights'][c['segment']] for c in candidates]
        total=sum(weights)
        for seg in cfg['customers']['segments']:
            p=sum(w for c,w in zip(candidates,weights) if c['segment']==seg)/total
            expected[seg]+=p;variance[seg]+=p*(1-p)
    for seg in cfg['customers']['segments']:
        result('customer_segment_given_candidates:'+seg,observed[seg],expected[seg],variance[seg],len(orders))
    # Productpopulariteit conditioneel op orderindexzone en orderregelaantallen.
    byzone=defaultdict(list)
    for item in items:
        oi=int(item['order_id'][1:]);_,pool,_=zone(oi,cfg)
        byzone[pool].append(item)
    for pool,rows in byzone.items():
        weights=[max(1,10000//r) for r in range(1,pool+1)]
        total=sum(weights)
        for rank in (1,2,3,5,10):
            if rank>pool:continue
            p=weights[rank-1]/total
            actual=sum(int(r['product_id'][1:])==rank for r in rows)
            result(f'product_rank_{rank}_pool_{pool}',actual,len(rows)*p,len(rows)*p*(1-p),len(rows))
    # Kalenderverdeling: conditioneel op registratiedatum, geaggregeerd per jaar.
    tm=cfg['orders']['time_model'];period=cfg['period']
    days,cum=calendar(period['start_inclusive'],period['end_exclusive'],tuple(tm['year_weights'].items()),tuple(tm['monthly_weights']),tuple(tm['weekday_weights_monday_to_sunday']))
    counts=Counter(o['order_date'].year for o in orders)
    exp=defaultdict(float);var=defaultdict(float)
    from bisect import bisect_left,bisect_right
    lookup={c['customer_id']:c for c in customers}
    for o in orders:
        start=bisect_left(days,max(days[0],lookup[o['customer_id']]['registration_date']))
        before=cum[start-1] if start else 0
        total=cum[-1]-before
        for year in (2023,2024,2025):
            a=bisect_left(days,date(year,1,1));b=bisect_left(days,date(year+1,1,1))
            a=max(a,start)
            weight=(cum[b-1]-(cum[a-1] if a else 0)) if a<b else 0
            p=weight/total
            exp[year]+=p;var[year]+=p*(1-p)
    for year in (2023,2024,2025):
        result(f'order_year_conditioned:{year}',counts[year],exp[year],var[year],len(orders))
    # Financiële onafhankelijke recomputatie, zonder import van de bestaande validator.
    completed={o['order_id'] for o in orders if o['status']=='Completed'}
    revenue=Decimal('0.00')
    for r in items:
        if r['order_id'] in completed:
            amount=Decimal(r['quantity'])*r['unit_price_eur']*(Decimal(1)-r['discount_pct']/Decimal(100))
            revenue+=amount.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    return {'checks':out,'conditional_passed':all(r['status']=='PASS' for r in out),
            'independent_revenue_eur':str(revenue),
            'total_conditional_checks':len(out)}
