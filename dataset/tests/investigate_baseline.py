import json,yaml
from pathlib import Path
from retail_small_integrated_v1 import generate,digest
from retail_validation_v1 import validate_retail
p=Path(__file__).parent
cfg=yaml.safe_load((p/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').read_text())
t=generate(cfg);v=validate_retail(*t,cfg)
old={'counts':{'customers':300,'products':80,'orders':1000,'order_items':1872},'completed_orders':922,'cancelled_orders':78,'revenue':'646206.97','hash':'37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2'}
new={'counts':v['record_counts'],'completed_orders':v['metrics']['completed_orders'],'cancelled_orders':v['metrics']['cancelled_orders'],'revenue':v['metrics']['realized_revenue_eur'],'hash':digest(list(t))}
(p/'BASELINE_DIFFERENCES.json').write_text(json.dumps({'previous_reported':old,'reconstructed':new,'matches':{k:old[k]==new[k] for k in old}},indent=2))
lines=['# Onderzoek baselineverschillen','', '## Vastgestelde vergelijking','', '| Metriek | Eerdere SMALL-run | Gereconstrueerde run | Gelijk? |','|---|---:|---:|---|']
for k in old:lines.append(f'| {k} | {old[k]} | {new[k]} | {old[k]==new[k]} |')
lines+=['','## Diagnose','', '- De nieuwe run is intern deterministisch: beide nieuwe processen leveren dezelfde SHA-256 op.', '- De eerdere baseline is alleen als geaggregeerd rapport en hash beschikbaar, niet als volledige rijdata. Daardoor is een veld-voor-veld diff met de oorspronkelijke run onmogelijk.', '- De nieuwe generator en YAML zijn gereconstrueerde kandidaten, geen geverifieerde exacte kopie van de eerdere bronmodules. Wijzigingen in recordlogica, YAML-waarden, sleutelafleiding of canonieke serialisatie kunnen een andere hash veroorzaken.', '- Het vergelijken van hashes alleen toont ongelijkheid, niet welk veld afwijkt.', '', '## Statistische afwijking (afzonderlijk van baselinehash)','', '- Kanaal App: 238 van 1000 (23,8%) tegen doel 20,0%; afwijking 3,8 procentpunt versus grens 3,7947 procentpunt. De toets faalt nipt. Dit verklaart niet automatisch het baselineverschil.', '', '## Vervolg en acceptatie', '', '1. Herstel de originele generatorbron, configuratie en canonicalizer van de eerste SMALL-run uit versiebeheer.', '2. Genereer beide varianten met dezelfde vastgepinde omgeving en exporteer canonieke JSONL per entiteit, gesorteerd op PK.', '3. Vergelijk per entiteit en record-ID de hashes; maak daarna per kolom een verschilrapport.', '4. Bepaal of de oorzaak een bronwijziging of alleen serialisatie is. Pas geen statistische grenzen achteraf aan.', '5. Behoud status NOT READY totdat de oorspronkelijke baseline reproduceerbaar is en de overige verplichte gates slagen.', '', 'Geen nieuwe datasetrelease of Parquet-publicatie.']
(p/'BASELINE_DIFFERENCES_REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'old':old,'new':new},ensure_ascii=False))
