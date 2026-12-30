"""Read-only preflight for the SMALL v2 corrected generator project."""
from pathlib import Path
import ast
import json
import sys

root = Path(__file__).resolve().parent
if root.name == 'tests' and root.parent.name == 'dataset':
    root = root.parent
else:
    root = root / 'dataset'

required = {
    'generators/retail_determinism_v1.py': [],
    'generators/retail_entities_v1.py': [],
    'generators/retail_transactions_v1.py': ['weighted_values', '_order_date'],
    'generators/retail_quota_v2.py': [],
    'generators/retail_entities_v2.py': ['generate_customers_v2', 'generate_products_v2', 'generate_orders_v2', 'generate_order_items_v2'],
    'generators/retail_customer_selection_v2.py': ['generate_orders_v2_fixed'],
    'config/RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml': [],
}
issues = []
for relative, names in required.items():
    path = root / relative
    if not path.is_file():
        issues.append(f'MISSING: {relative}')
        continue
    if path.suffix == '.py':
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        except (SyntaxError, UnicodeError) as exc:
            issues.append(f'SYNTAX: {relative}: {exc}')
            continue
        defined = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for name in names:
            if name not in defined:
                issues.append(f'FUNCTION_MISSING: {relative}: {name}')
    else:
        try:
            import yaml
            cfg = yaml.safe_load(path.read_text(encoding='utf-8'))
            if not isinstance(cfg, dict) or not {'customers', 'products', 'orders'} <= cfg.keys():
                issues.append(f'CONFIG_STRUCTURE: {relative}')
        except Exception as exc:
            issues.append(f'CONFIG_ERROR: {relative}: {exc}')
result = {'project_root': str(root), 'passed': not issues, 'issues': issues}
print(json.dumps(result, indent=2, ensure_ascii=False))
sys.exit(0 if not issues else 1)
