"""Maak een controleerbaar manifest en conceptgoedkeuring; keur niets automatisch goed.
Plaats in dataset/tests en voer uit vanuit projecthoofdmap.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'config'
REPORTS = ROOT / 'reports' / 'acceptance'
NAMES = [
    'RETAIL_DATASET_PROFILES_v1.1.yaml',
    'RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml',
    'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml',
    'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml',
]
EVIDENCE = [
    'SMALL_V2_CENTRAL_ACCEPTANCE.json',
    'SMALL_V2_REMAINING_CHECKS.json',
    'SMALL_V2_CONDITIONAL_CALENDAR.json',
    'SMALL_V2_PROFILE_PREFIX_TRIAL.json',
    'SMALL_V2_LARGE_BOUNDARY.json',
    'SMALL_V2_RELEASE_GATE.json',
]


def file_info(path):
    if not path.is_file():
        return {'file': path.name, 'present': False, 'sha256': None}
    data = path.read_bytes()
    return {'file': path.name, 'present': True, 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def main():
    import yaml
    REPORTS.mkdir(parents=True, exist_ok=True)
    configurations = []
    for name in NAMES:
        path = CONFIG / name
        entry = file_info(path)
        if entry['present']:
            try:
                cfg = yaml.safe_load(path.read_text(encoding='utf-8'))
                if not isinstance(cfg, dict):
                    raise ValueError('YAML-root is geen mapping')
                entry['declared_version'] = cfg.get('configuration_version',
                    cfg.get('schema_version', cfg.get('statistics_version', cfg.get('acceptance_version'))))
                entry['declared_status'] = cfg.get('status', 'UNSPECIFIED')
            except Exception as exc:
                entry['parse_error'] = str(exc)
        configurations.append(entry)
    evidence = [file_info(REPORTS / name) for name in EVIDENCE]
    gate_file = REPORTS / 'SMALL_V2_RELEASE_GATE.json'
    gate = json.loads(gate_file.read_text(encoding='utf-8')) if gate_file.is_file() else {}
    technical = (gate.get('failed_gates') == [] and
                 gate.get('pending_gates') == ['configuration_approval'])
    manifest = {
        'manifest_kind': 'approval_candidate',
        'profile': 'SMALL', 'generator': 'v2',
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'configurations': configurations, 'evidence': evidence,
        'technical_gate_consistent_with_pending_approval': technical,
        'acceptance_yaml_provenance': 'candidate; original historical acceptance YAML not verified',
        'approver': None, 'approved_at_utc': None,
        'approval_decision': 'PENDING', 'release_decision': 'NOT_READY',
        'automatic_publication': False,
    }
    manifest_path = REPORTS / 'SMALL_V2_APPROVAL_MANIFEST.json'
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    lines = [
        '# SMALL v2 | Concept formeel goedkeuringsbesluit', '',
        '**Status: PENDING. Dit document verleent geen releasegoedkeuring.**', '',
        '## Reikwijdte', '',
        '- SMALL v2, canonieke retaildataset.',
        '- STANDARD en LARGE: alleen gerichte prefix-/grensproeven, geen volledige profielacceptatie.',
        '- Oorspronkelijke v1-baseline blijft ongewijzigd.', '',
        '## Configuraties en SHA-256', '',
    ]
    for item in configurations:
        lines.append(f"- `{item['file']}`: `{item.get('sha256') or 'ONTBREEKT'}`; status `{item.get('declared_status', 'onbekend')}`")
    lines += ['', '## Bewijsrapporten en SHA-256', '']
    for item in evidence:
        lines.append(f"- `{item['file']}`: `{item.get('sha256') or 'ONTBREEKT'}`")
    lines += ['', '## Nog te besluiten', '',
              '1. Bevestig dat deze kandidaatacceptatiecriteria de normatieve criteria worden; presenteer ze niet als teruggevonden historisch origineel.',
              '2. Beoordeel en autoriseer de distributieconfiguratie (momenteel draft).',
              '3. Beoordeel en autoriseer de acceptatieconfiguratie (momenteel PENDING_APPROVAL).',
              '4. Registreer naam, UTC-datum, besluit en eventuele voorwaarden van de bevoegde goedkeurder.',
              '5. Voer de release-gate na goedgekeurde, versiebeheerde configuratiewijzigingen opnieuw uit.', '',
              '## Goedkeuringsregistratie', '',
              '- Goedkeurder: **NOG IN TE VULLEN**',
              '- Datum/tijd (UTC): **NOG IN TE VULLEN**',
              '- Besluit: **PENDING**',
              '- Opmerkingen/voorwaarden: **NOG IN TE VULLEN**', '',
              '**Releasebesluit: NOT_READY**', '']
    document_path = REPORTS / 'SMALL_V2_APPROVAL_DECISION_DRAFT.md'
    document_path.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'manifest': str(manifest_path), 'approval_document': str(document_path),
                      'missing_files': [x['file'] for x in configurations + evidence if not x['present']],
                      'technical_gate_consistent': technical,
                      'approval_decision': 'PENDING', 'release_decision': 'NOT_READY'}, indent=2))


if __name__ == '__main__':
    main()
