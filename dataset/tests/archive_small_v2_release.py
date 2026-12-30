"""Maak een geverifieerd, niet-overschrijfbaar lokaal archief van SMALL v2.
Plaats in dataset/tests. Wijzigt de bestaande release of v1-baseline niet.
"""
from __future__ import annotations
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'releases' / 'mdp-retail-small-v2'
REPORTS = ROOT / 'reports' / 'acceptance'
CONFIG = ROOT / 'config'
ARCHIVES = ROOT / 'archives'
ARCHIVE = ARCHIVES / 'mdp-retail-small-v2-approved.zip'

CONFIG_FILES = [
    'RETAIL_DATASET_PROFILES_v1.1.yaml',
    'RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml',
    'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml',
    'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml',
]
REPORT_FILES = [
    'SMALL_V2_CENTRAL_ACCEPTANCE.json',
    'SMALL_V2_REMAINING_CHECKS.json',
    'SMALL_V2_CONDITIONAL_CALENDAR.json',
    'SMALL_V2_PROFILE_PREFIX_TRIAL.json',
    'SMALL_V2_LARGE_BOUNDARY.json',
    'SMALL_V2_RELEASE_GATE.json',
    'SMALL_V2_APPROVAL_RECORD.json',
    'SMALL_V2_APPROVAL_MANIFEST.json',
    'SMALL_V2_APPROVAL_DECISION_DRAFT.md',
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    manifest_path = RELEASE / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest.get('publication_status') != 'LOCAL_PACKAGE_ONLY':
        raise RuntimeError('Onverwachte publicatiestatus')
    gate = json.loads((REPORTS / 'SMALL_V2_RELEASE_GATE.json').read_text(encoding='utf-8'))
    if gate.get('release_decision') != 'READY' or gate.get('failed_gates') or gate.get('pending_gates'):
        raise RuntimeError('Release-gate niet READY')
    approval = json.loads((REPORTS / 'SMALL_V2_APPROVAL_RECORD.json').read_text(encoding='utf-8'))
    if approval.get('approval', {}).get('decision') != 'APPROVED':
        raise RuntimeError('Goedkeuringsregistratie ontbreekt')
    members = {}
    for name, metadata in manifest['files'].items():
        path = RELEASE / metadata['filename']
        data = path.read_bytes()
        if sha(data) != metadata['sha256']:
            raise RuntimeError(f'Parquet-hash mismatch: {name}')
        members[f'data/{path.name}'] = data
    members['data/manifest.json'] = manifest_path.read_bytes()
    for name in CONFIG_FILES:
        path = CONFIG / name
        data = path.read_bytes()
        if sha(data) != manifest['configuration_sha256'][name]:
            raise RuntimeError(f'Configuratiehash mismatch: {name}')
        members[f'config/{name}'] = data
    for name in REPORT_FILES:
        path = REPORTS / name
        members[f'evidence/{name}'] = path.read_bytes()
    inventory = {
        'archive_type': 'MDP Retail SMALL v2 local evidence archive',
        'release_id': manifest['release_id'],
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'SMALL v2; STANDARD/LARGE only boundary tests',
        'external_publication': False,
        'members_sha256': {name: sha(data) for name, data in sorted(members.items())},
    }
    members['ARCHIVE_INVENTORY.json'] = (json.dumps(inventory, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    ARCHIVES.mkdir(parents=True, exist_ok=True)
    if ARCHIVE.exists():
        raise FileExistsError(f'Archief bestaat al en wordt niet overschreven: {ARCHIVE}')
    try:
        with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED) as z:
            for name, data in sorted(members.items()):
                z.writestr(name, data)
        with zipfile.ZipFile(ARCHIVE, 'r') as z:
            if z.testzip() is not None:
                raise RuntimeError('ZIP CRC-verificatie mislukt')
            for name, expected in inventory['members_sha256'].items():
                if sha(z.read(name)) != expected:
                    raise RuntimeError(f'Archiefcontrole mislukt: {name}')
    except Exception:
        # Laat een eventueel onvolledig archief niet als geldig bestaan.
        ARCHIVE.unlink(missing_ok=True)
        raise
    checksum = sha(ARCHIVE.read_bytes())
    checksum_path = ARCHIVES / (ARCHIVE.name + '.sha256')
    checksum_path.write_text(f'{checksum}  {ARCHIVE.name}\n', encoding='utf-8')
    print(json.dumps({'status': 'LOCAL_ARCHIVE_VERIFIED', 'archive': str(ARCHIVE),
                      'archive_sha256': checksum, 'checksum_file': str(checksum_path),
                      'files_archived': len(members), 'external_publication': False},
                     indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
