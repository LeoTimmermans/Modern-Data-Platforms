"""SMALL audit: independent processes, contract, statistical and conditional checks."""
import json,subprocess,sys,hashlib
from pathlib import Path
import yaml
from retail_small_integrated_v1 import generate,digest
from retail_validation_v1 import validate_retail
from retail_statistical_validation_v1 import evaluate_statistical
from retail_conditional_checks_v1 import conditionals
P=Path(__file__).resolve().parent
CFG=P/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'; ACC=P/'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml'
if '--worker' in sys.argv:
    cfg=yaml.safe_load(CFG.read_text()); tables=generate(cfg)
    print(json.dumps({'hash':digest(list(tables)),'counts':[len(t) for t in tables]}));sys.exit(0)
cfg=yaml.safe_load(CFG.read_text());acc=yaml.safe_load(ACC.read_text())
tables=generate(cfg)
contract=validate_retail(*tables,cfg)
stat=evaluate_statistical(*tables,cfg,acc,'SMALL')
cond=conditionals(*tables,cfg,acc)
workers=[json.loads(subprocess.check_output([sys.executable,str(P/'run_small_joint_acceptance.py'),'--worker'],text=True)) for _ in range(2)]
local_hash=digest(list(tables));same=workers[0]==workers[1] and workers[0]['hash']==local_hash
old='37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2'
failed=[{'check':r.get('check'),'detail':r} for r in stat['results'] if r['status']=='FAIL']
failed += [{'check':r['name'],'detail':r} for r in cond['checks'] if r['status']=='FAIL']
pending=[r['check'] for r in stat['results'] if r['status']=='NOT_IMPLEMENTED']
revenue_match=contract['metrics']['realized_revenue_eur']==cond['independent_revenue_eur']
result={'status':'READY' if contract['passed'] and not failed and same and revenue_match and local_hash==old and not pending else 'NOT_READY',
'counts':contract['record_counts'],'contract':contract,'statistical':stat,'conditional':cond,
'reproducibility':{'independent_processes':workers,'local_hash':local_hash,'identical':same,'previous_baseline_hash':old,'previous_baseline_identical':local_hash==old},
'revenue_agrees':revenue_match,'failed_checks':failed,'unimplemented_checks':pending,
'notes':['De broncode en configuratie zijn gereconstrueerd; vergelijking met eerdere baseline is verplicht.','Cross-profile-consistentie vereist aanvullende profielen en is nog niet uitgevoerd.']}
(P/'SMALL_JOINT_ACCEPTANCE.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,default=str))
lines=['# Gezamenlijk SMALL-acceptatierapport','',f"**Releasebesluit: {result['status']}**",'',
'## Samenvatting',f"- Records: {result['counts']}",f"- Contract: {'PASS' if contract['passed'] else 'FAIL'} ({len(contract['issues'])} gerapporteerde problemen)",
f"- Statistische marginale/zonecontroles: {'PASS' if stat['marginal_and_zone_passed'] else 'FAIL'}; {len(stat['results'])} resultaten",
f"- Conditionele controles: {'PASS' if cond['conditional_passed'] else 'FAIL'}; {cond['total_conditional_checks']} toetsen",
f"- Twee onafhankelijke processen identiek: {same}",f"- Vergelijking vorige baseline: {local_hash==old}",f"- Huidige SHA-256: `{local_hash}`",f"- Vorige SHA-256: `{old}`",f"- Omzet: {cond['independent_revenue_eur']} EUR; onafhankelijke berekening gelijk: {revenue_match}",'',
'## Afwijkingen']
for f in failed:lines.append('- FAIL '+str(f['check'])+': '+json.dumps(f['detail'],ensure_ascii=False,default=str))
for f in contract['issues']:lines.append('- CONTRACT '+json.dumps(f,ensure_ascii=False,default=str))
if not failed and not contract['issues']:lines.append('- Geen afwijkingen in de uitgevoerde inhoudelijke controles.')
lines+=['','## Nog niet afgerond']+[f'- {x}' for x in pending]+['- Profielvergelijking SMALL/STANDARD/LARGE is niet uitgevoerd.','- Geen Parquet of release-manifest gepubliceerd.','', '## Volledige toetsresultaten']
for r in stat['results']:lines.append('- '+str(r.get('check'))+': '+r['status'])
for r in cond['checks']:lines.append('- '+r['name']+': '+r['status']+f" (afwijking {r['difference_pp']} pp, grens {r['tolerance_pp']} pp)")
(P/'SMALL_JOINT_ACCEPTANCE_REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'status':result['status'],'counts':result['counts'],'contract':contract['passed'],'stat_failures':len(failed),'pending':pending,'same':same,'baseline_same':local_hash==old,'hash':local_hash,'revenue_match':revenue_match},ensure_ascii=False))
