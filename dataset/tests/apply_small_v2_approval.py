"""Pas expliciet door Leo verleende SMALL v2-configuratiegoedkeuring gecontroleerd toe.
Maak backups, registreer hashes, verander geen generatorcode of baseline.
"""
from __future__ import annotations
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / 'config'
REPORT = ROOT / 'reports' / 'acceptance'
DISTRIBUTION = CFG / 'RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml'
ACCEPTANCE = CFG / 'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    targets = (DISTRIBUTION, ACCEPTANCE)
    for path in targets:
        if not path.is_file():
            raise FileNotFoundError(path)
    originals = {p.name: sha(p) for p in targets}
    docs = {p: yaml.safe_load(p.read_text(encoding='utf-8')) for p in targets}
    if not all(isinstance(d, dict) for d in docs.values()):
        raise ValueError('Configuratie-root is geen YAML-mapping')
    distribution = docs[DISTRIBUTION]
    acceptance = docs[ACCEPTANCE]
    if distribution.get('status') not in ('draft', 'approved'):
        raise ValueError('Onverwachte distributiestatus')
    if acceptance.get('status') not in ('PENDING_APPROVAL', 'APPROVED'):
        raise ValueError('Onverwachte acceptatiestatus')
    if distribution.get('algorithm') != 'mdp-quota-v2' or distribution.get('master_seed') != 20261229:
        raise ValueError('Distributie-algoritme/seed wijkt af')
    if acceptance.get('acceptance_version') not in ('1.0.0-candidate', '1.0.0'):
        raise ValueError('Onbekende acceptatieversie')
    if not (REPORT / 'SMALL_V2_APPROVAL_MANIFEST.json').is_file():
        raise FileNotFoundError('Goedkeuringsmanifest ontbreekt')
    manifest = json.loads((REPORT / 'SMALL_V2_APPROVAL_MANIFEST.json').read_text(encoding='utf-8'))
    if manifest.get('technical_gate_consistent_with_pending_approval') is not True:
        raise ValueError('Technische release-gate niet bevestigd in manifest')
    previous = {x['file']: x.get('sha256') for x in manifest.get('configurations', [])}
    for path in targets:
        if previous.get(path.name) != originals[path.name]:
            raise ValueError(f'Hash gewijzigd sinds goedkeuringsmanifest: {path.name}')
    now = datetime.now(timezone.utc).isoformat()
    for path in targets:
        backup = path.with_suffix(path.suffix + '.pre_approval.bak')
        if backup.exists():
            raise FileExistsError(f'Backup bestaat al: {backup}')
    distribution['status'] = 'approved'
    acceptance['status'] = 'APPROVED'
    acceptance['acceptance_version'] = '1.0.0'
    acceptance.setdefault('additional_checks', {})['original_acceptance_yaml_provenance'] = {
        'status': 'APPROVED_NEW_NORMATIVE',
        'note': 'Nieuw normatief vastgesteld; niet het teruggevonden historische origineel',
    }
    approval = {'approver': 'Leo Timmermans', 'approved_at_utc': now,
                'scope': 'SMALL v2 only', 'decision': 'APPROVED',
                'historical_original_acceptance_yaml_verified': False,
                'source': 'Expliciete goedkeuring door projecteigenaar in gesprek'}
    for path in targets:
        shutil.copy2(path, path.with_suffix(path.suffix + '.pre_approval.bak'))
        path.write_text(yaml.safe_dump(docs[path], sort_keys=False, allow_unicode=True), encoding='utf-8')
    record = {'approval': approval, 'before_sha256': originals,
              'after_sha256': {p.name: sha(p) for p in targets},
              'release_decision': 'NOT_READY',
              'reason': 'Laatste release-gate nog opnieuw uit te voeren'}
    output = REPORT / 'SMALL_V2_APPROVAL_RECORD.json'
    output.write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({'approval': approval, 'record': str(output),
                      'after_sha256': record['after_sha256'],
                      'release_decision': 'NOT_READY'}, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
