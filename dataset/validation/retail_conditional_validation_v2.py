"""Additional SMALL v2 diagnostic checks. Non-normative until thresholds approved."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
import math

def tolerance(p,n): return max(.03,3*math.sqrt(p*(1-p)/n))
def check(customers,products,orders,items,cfg,generate):
    out=[]
    def add(name,ok,**detail):out.append(dict(check=name,status='PASS' if ok else 'FAIL',**detail))
    segments={c['customer_id']:c['segment'] for c in customers}
    counts=Counter(segments[o['customer_id']] for o in orders)
    pool=Counter(segments.values()); weights=cfg['orders']['customer_selection']['segment_weights']; total=sum(pool[k]*weights[k] for k in pool)
    deviations={k:round(counts[k]/len(orders)-pool[k]*weights[k]/total,5) for k in pool}
    add('customer_selection_by_segment',all(abs(v)<=tolerance(pool[k]*weights[k]/total,len(orders)) for k,v in deviations.items()),deviations=deviations)
    # Compare observed product selections against the rank-weighted distribution.
    ids=[p['product_id'] for p in products]; freq=Counter(i['product_id'] for i in items)
    w=[max(1,10000//rank) for rank in range(1,len(ids)+1)]; denom=sum(w)
    maxdev=max(abs(freq[pid]/len(items)-w[j]/denom) for j,pid in enumerate(ids))
    ok=all(abs(freq[pid]/len(items)-w[j]/denom)<=tolerance(w[j]/denom,len(items)) for j,pid in enumerate(ids))
    add('product_popularity',ok,max_absolute_deviation=round(maxdev,6))
    # Date-weighted model: registration constraints alter theoretical distribution.
    dates=[datetime.fromisoformat(str(o['order_date']).replace('Z','+00:00')) for o in orders]
    monthly=Counter(d.month for d in dates)
    add('order_calendar',all(1<=d.month<=12 and 2023<=d.year<=2025 for d in dates) and len(monthly)==12,months_present=len(monthly),scope='coverage only; weighted temporal fit not yet established')
    # Compare common IDs between 300/80/1000 and larger profile prefixes.
    larger=generate(350,100,1100)
    keys=['customer_id','product_id','order_id']
    base=[customers,products,orders]; mismatches=[]
    for a,b,key in zip(base,larger[:3],keys):
        mapping={r[key]:r for r in b}
        mismatches.extend([r[key] for r in a if mapping.get(r[key])!=r])
    add('cross_profile_consistency',not mismatches,mismatch_count=len(mismatches),first_mismatches=mismatches[:5],scope='SMALL vs 350/100/1100 records')
    completed={o['order_id'] for o in orders if o['status']=='Completed'}
    revenue=sum((Decimal(str(i['unit_price_eur']))*Decimal(str(i['quantity']))*(Decimal('1')-Decimal(str(i['discount_pct']))/100)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP) for i in items if i['order_id'] in completed)
    from retail_transactions_v1 import realized_revenue
    expected=realized_revenue(orders,items)
    add('independent_revenue_recalculation',revenue==expected,independent=str(revenue),generator_calculation=str(expected))
    return out
