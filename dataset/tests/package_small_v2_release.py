"""Verpak goedgekeurde SMALL v2 als Parquet, met controles en onveranderlijk manifest.
Plaats in dataset/tests. Vereist pyarrow. Publiceert niets extern.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generators'))
sys.path.insert(0, str(ROOT / 'validation'))
from retail_entities_v1 import read_config
from retail_entities_v2 import generate_customers_v2, generate_products_v2, generate_order_items_v2
from retail_customer_selection_v2 import generate_orders_v2_fixed
from retail_validation_v1 import validate_retail

SEED = 20261229
RELEASE_ID = 'mdp-retail-small-v2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-root', default=str(ROOT / 'releases'),
                        help='Lokale uitvoermap; bestaande release wordt nooit overschreven')
    args = parser.parse_args()
    import pyarrow as pa
    import pyarrow.parquet as pq

    gate_path = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_RELEASE_GATE.json'
    gate = json.loads(gate_path.read_text(encoding='utf-8'))
    if gate.get('release_decision') != 'READY' or gate.get('failed_gates') or gate.get('pending_gates'):
        raise RuntimeError('Release-gate is niet READY')
    approval_path = ROOT / 'reports' / 'acceptance' / 'SMALL_V2_APPROVAL_RECORD.json'
    approval = json.loads(approval_path.read_text(encoding='utf-8'))
    if approval.get('approval', {}).get('decision') != 'APPROVED':
        raise RuntimeError('Goedkeuring ontbreekt')
    for filename, expected in approval.get('after_sha256', {}).items():
        if sha(ROOT / 'config' / filename) != expected:
            raise RuntimeError(f'Configuratiehash wijkt af: {filename}')

    cfg = read_config(ROOT / 'config' / 'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml')
    tables = {
        'customers': generate_customers_v2(300, cfg, seed=SEED),
        'products': generate_products_v2(80, cfg, seed=SEED),
        'orders': generate_orders_v2_fixed(1000, cfg, seed=SEED),
        'order_items': generate_order_items_v2(1000, cfg, seed=SEED),
    }
    contract = validate_retail(**tables, cfg=cfg)
    if not contract.get('passed'):
        raise RuntimeError('Contractvalidatie faalt bij releasegeneratie')
    expected = {'customers': 300, 'products': 80, 'orders': 1000, 'order_items': 1872}
    if {k: len(v) for k, v in tables.items()} != expected:
        raise RuntimeError('Recordaantallen wijken af')
    out = Path(args.output_root).resolve() / RELEASE_ID
    if out.exists():
        raise FileExistsError(f'Release bestaat al, wordt niet overschreven: {out}')
    out.mkdir(parents=True, exist_ok=False)
    try:
        schemas = {
            'customers': pa.schema([('customer_id', pa.string()), ('country', pa.string()),
                ('segment', pa.string()), ('registration_date', pa.date32()), ('active', pa.bool_())]),
            'products': pa.schema([('product_id', pa.string()), ('product_name', pa.string()),
                ('category', pa.string()), ('unit_price_eur', pa.decimal128(12, 2)), ('active', pa.bool_())]),
            'orders': pa.schema([('order_id', pa.string()), ('customer_id', pa.string()),
                ('order_date', pa.timestamp('us', tz='UTC')), ('status', pa.string()), ('channel', pa.string())]),
            'order_items': pa.schema([('order_id', pa.string()), ('line_number', pa.int32()),
                ('product_id', pa.string()), ('quantity', pa.int32()),
                ('unit_price_eur', pa.decimal128(12, 2)), ('discount_pct', pa.decimal128(5, 2))]),
        }
        sorting = {'customers': ('customer_id',), 'products': ('product_id',),
                   'orders': ('order_id',), 'order_items': ('order_id', 'line_number')}
        files = {}
        for name, rows in tables.items():
            ordered = sorted(rows, key=lambda r: tuple(r[key] for key in sorting[name]))
            table = pa.Table.from_pylist(ordered, schema=schemas[name])
            path = out / f'{name}.parquet'
            pq.write_table(table, path, compression='zstd', version='2.6')
            reread = pq.read_table(path)
            if reread.num_rows != len(rows) or reread.schema != schemas[name]:
                raise RuntimeError(f'Parquet-verificatie mislukt: {name}')
            if reread.to_pylist() != ordered:
                raise RuntimeError(f'Parquet-roundtrip verschilt: {name}')
            files[name] = {'filename': path.name, 'rows': len(rows), 'sha256': sha(path),
                           'bytes': path.stat().st_size}
        source_configs = [
            'RETAIL_DATASET_PROFILES_v1.1.yaml', 'RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml',
            'RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml', 'RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml',
        ]
        manifest = {
            'release_id': RELEASE_ID, 'profile': 'SMALL', 'generator': 'v2',
            'created_at_utc': datetime.now(timezone.utc).isoformat(), 'seed': SEED,
            'approval': approval['approval'], 'release_gate_sha256': sha(gate_path),
            'approval_record_sha256': sha(approval_path),
            'configuration_sha256': {n: sha(ROOT / 'config' / n) for n in source_configs},
            'files': files, 'record_counts': expected,
            'expected_aggregates': contract['metrics'],
            'publication_status': 'LOCAL_PACKAGE_ONLY',
            'scope_note': 'STANDARD/LARGE alleen op grensconsistentie getoetst',
        }
        (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False,
                                                    default=str) + '\n', encoding='utf-8')
        print(json.dumps({'status': 'LOCAL_PACKAGE_VERIFIED', 'release_dir': str(out),
                          'files': files, 'manifest_sha256': sha(out / 'manifest.json')},
                         indent=2, ensure_ascii=False))
    except Exception:
        # Laat de onvolledige map bestaan voor diagnose, maar markeer haar duidelijk.
        (out / 'INCOMPLETE.txt').write_text('Packaging failed; not a valid release.\n', encoding='utf-8')
        raise


if __name__ == '__main__':
    main()
