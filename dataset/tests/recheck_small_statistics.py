import sys,json,math
from pathlib import Path
from collections import Counter
import yaml
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from retail_entities_v1 import generate_customers,generate_products
from retail_transactions_v1 import generate_orders,generate_all_order_items
from retail_statistical_validation_v1 import evaluate_statistical
from retail_conditional_checks_v1 import conditionals
cfg=yaml.safe_load((P/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').read_text())
acc=yaml.safe_load((P/'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml').read_text())
tables=(generate_customers(300,cfg),generate_products(80,cfg),generate_orders(1000,cfg),generate_all_order_items(1000,cfg))
stat=evaluate_statistical(*tables,cfg,acc,'SMALL')
cond=conditionals(*tables,cfg,acc)
counts=dict(Counter(o['channel'] for o in tables[2]))
p=.2;n=1000; observed=counts.get('App',0)/n; tol=max(.03,3*math.sqrt(p*(1-p)/n))
result={'orders':n,'channels':counts,'app_expected':p,'app_observed':observed,'app_difference_pp':100*(observed-p),'tolerance_pp':100*tol,'excess_pp':100*(observed-p-tol),'app_pass':abs(observed-p)<=tol,'statistical_failures':[x for x in stat['results'] if x['status']=='FAIL'],'conditional_failures':[x for x in cond['checks'] if x['status']=='FAIL'],'not_implemented':[x for x in stat['results'] if x['status']=='NOT_IMPLEMENTED']}
(P/'SMALL_STATISTICAL_RECHECK.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,default=str))
(P/'SMALL_STATISTICAL_RECHECK.md').write_text('# Hercontrole statistische afwijking SMALL\n\nGebaseerd op originele entiteits- en transactiegeneratoren en bestaande YAML, zonder aanpassing van seeds of acceptatiegrenzen.\n\n'+f"- App: {counts.get('App',0)} van {n} ({100*observed:.4f}%).\n- Verwacht: 20%.\n- Afwijking: {100*(observed-p):.6f} procentpunt.\n- Toegestaan: {100*tol:.6f} procentpunt.\n- Overschrijding: {100*(observed-p-tol):.6f} procentpunt.\n- Resultaat: {'PASS' if result['app_pass'] else 'FAIL'}.\n- Andere statistische FAIL: {len(result['statistical_failures'])-int(not result['app_pass'])}.\n- Conditionele FAIL: {len(result['conditional_failures'])}.\n- Nog niet geïmplementeerd: {len(result['not_implemented'])}.\n\nConclusie: overschrijding is echt onder de vastgelegde engineeringregel, maar bewijst op zichzelf geen defect in de randomgenerator. Niet achteraf tolerantie of seed wijzigen. Release NOT READY.\n")
print(json.dumps({'channels':counts,'app_pass':result['app_pass'],'stat_failures':len(result['statistical_failures']),'conditional_failures':len(result['conditional_failures']),'pending':len(result['not_implemented'])},ensure_ascii=False))
