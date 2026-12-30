"""Statistische acceptatie voor MDP Retail: marginaal + orderregelzones.

Deze module is onafhankelijk van de generator; invoer is de vier tabellen als
iterables van dicts, de statistische parameters en de acceptatieconfiguratie.
Geen aanpassing van seeds of data, geen automatische publicatie.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from decimal import Decimal
from math import sqrt


def _weights(spec):
    """Normaliseer een mapping of waarden/gewichten-paar, zonder floats in invoer."""
    if 'values' in spec or 'values_pct' in spec:
        values=spec.get('values',spec.get('values_pct'))
        pairs=list(zip(values,spec['weights']))
        if len(values)!=len(spec['weights']):raise ValueError('Lengtes ongelijk')
    else:pairs=list(spec.items())
    if not pairs or any(type(w) is not int or w<=0 for _,w in pairs):
        raise ValueError('Ongeldige gewichten')
    total=sum(w for _,w in pairs)
    return {str(k):w/total for k,w in pairs}


def _compare(name, observations, targets, policy):
    counts=Counter(str(x) for x in observations)
    n=sum(counts.values())
    floor=policy['floor_proportion'];z=policy['z_multiplier']
    rows=[]
    if n==0:return [{'check':name,'category':'*','n':0,'status':'FAIL','reason':'Geen waarnemingen'}]
    for category,p in targets.items():
        observed=counts.get(category,0)
        q=observed/n
        tol=max(floor,z*sqrt(p*(1-p)/n))
        rows.append({'check':name,'category':category,'n':n,'observed_count':observed,
                     'expected_share':round(p,8),'observed_share':round(q,8),
                     'difference_pp':round(100*(q-p),4),
                     'tolerance_pp':round(100*tol,4),
                     'status':'PASS' if abs(q-p)<=tol+1e-12 else 'FAIL'})
    unknown=set(counts)-set(targets)
    for category in sorted(unknown):
        rows.append({'check':name,'category':category,'n':n,'observed_count':counts[category],
                     'status':'FAIL','reason':'Categorie niet in configuratie'})
    return rows


def evaluate_statistical(customers,products,orders,order_items,parameters,acceptance,profile='SMALL'):
    """Toets frequenties; rapporteer overige vereisten expliciet als NOT_IMPLEMENTED.

    Een PASS voor de marginale checks is nog geen volledige datasetacceptatie.
    """
    if profile not in acceptance['profile_policy']:raise ValueError('Onbekend profiel')
    tables={'customers':list(customers),'products':list(products),
            'orders':list(orders),'order_items':list(order_items)}
    checks=acceptance['checks']; policy=acceptance['policy']['categorical_tolerance']
    rows=[]
    if acceptance['profile_policy'][profile]['categorical_frequency_fit']:
        for name,spec in checks.items():
            table,field=spec['source'].split('.')
            section,config_name=spec['target_config'].split('.')
            if section=='customers':cfg=parameters['customers'][config_name]
            elif section=='products':cfg=parameters['products'][config_name]
            elif section=='orders':cfg=parameters['orders'][config_name]
            else:cfg=parameters['order_items'][config_name]
            if config_name=='active':
                target={'True':cfg['true_weight'],'False':cfg['false_weight']}
            else:target=cfg
            try:
                observations=[r[field] for r in tables[table]]
                rows.extend(_compare(name,observations,_weights(target),policy))
            except (KeyError,TypeError,ValueError) as exc:
                rows.append({'check':name,'category':'*','status':'FAIL','reason':str(exc)})
    else:
        rows.append({'check':'marginal_frequency','status':'NOT_APPLICABLE','reason':'MICRO is gecureerd'})

    # De zone-afhankelijke orderregelverdeling kan rechtstreeks worden getoetst.
    if profile!='MICRO':
        per_order=Counter(r['order_id'] for r in tables['order_items'])
        for zone in parameters['orders']['item_count']['zones']:
            start,end=zone['order_index_from'],zone['order_index_to']
            selected=[per_order[r['order_id']] for r in tables['orders']
                      if start<=int(r['order_id'][1:])<=end]
            if selected:
                targets=_weights({'values':list(range(1,len(zone['weights'])+1)),
                                  'weights':zone['weights']})
                rows.extend(_compare(f'order_item_count_{start}_{end}',selected,targets,policy))
    pending=['customer_selection_by_segment','product_popularity','order_calendar',
             'cross_profile_consistency','independent_revenue_recalculation']
    for name in pending:rows.append({'check':name,'status':'NOT_IMPLEMENTED'})
    required=acceptance['profile_policy'][profile].get('required_presence',[])
    order_customer_counts=Counter(r['customer_id'] for r in tables['orders'])
    per_order=Counter(r['order_id'] for r in tables['order_items'])
    presence={
      'completed_order':any(r['status']=='Completed' for r in tables['orders']),
      'cancelled_order':any(r['status']=='Cancelled' for r in tables['orders']),
      'zero_discount':any(r['discount_pct']==0 for r in tables['order_items']),
      'positive_discount':any(r['discount_pct']>0 for r in tables['order_items']),
      'repeat_customer':any(n>=2 for n in order_customer_counts.values()),
      'multi_item_order':any(n>=2 for n in per_order.values()),
      'all_channels':set(parameters['orders']['channels'])<=set(r['channel'] for r in tables['orders']),
      'all_product_categories':set(parameters['products']['categories'])<=set(r['category'] for r in tables['products']),
      'multiple_channels':len(set(r['channel'] for r in tables['orders']))>=2,
      'discount':any(r['discount_pct']>0 for r in tables['order_items']),
    }
    for key in required:
        rows.append({'check':'presence_'+key,'status':'PASS' if presence.get(key,False) else 'FAIL'})
    failures=sum(r['status']=='FAIL' for r in rows)
    pending_count=sum(r['status']=='NOT_IMPLEMENTED' for r in rows)
    return {'profile':profile,'marginal_and_zone_passed':failures==0,
            'release_accepted':False,'release_status':'FAIL' if failures else 'NOT_READY',
            'failed_checks':failures,'unimplemented_checks':pending_count,'results':rows}
