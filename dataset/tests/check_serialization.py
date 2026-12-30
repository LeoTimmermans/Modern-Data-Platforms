"""Onderzoek originele SMALL-hash: dictionary versus lijst."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import yaml
from retail_small_integrated_v1 import generate,digest
cfg=yaml.safe_load((HERE/'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml').read_text())
c,p,o,i=generate(cfg)
original={'customers':c,'products':p,'orders':o,'order_items':i}
result={'historical_hash':'37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2','dict_hash':digest(original),'list_hash':digest([c,p,o,i]),'dict_matches_historical':digest(original)=='37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2'}
(HERE/'SERIALIZATION_DIAGNOSIS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
