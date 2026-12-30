"""
Statistische acceptatietoets voor SMALL v2.

Gebruikt:
- V2 Customers
- V2 Products
- V2 Orders met gecorrigeerde klantselectie
- V2 OrderItems
- Oorspronkelijke statistische v1-validator

Wijzigt geen generatorbestanden.
Publiceert geen datasetrelease.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

# ------------------------------------------------------------
# 1. Projectpaden
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

GENERATORS_DIR = ROOT / "generators"
VALIDATION_DIR = ROOT / "validation"
CONFIG_DIR = ROOT / "config"
REPORT_DIR = ROOT / "reports" / "acceptance"

sys.path.insert(0, str(GENERATORS_DIR))
sys.path.insert(0, str(VALIDATION_DIR))

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. Imports
# ------------------------------------------------------------

from retail_entities_v1 import read_config

from retail_entities_v2 import (
    generate_customers_v2,
    generate_products_v2,
    generate_order_items_v2,
)

from retail_customer_selection_v2 import generate_orders_v2_fixed

from retail_statistical_validation_v1 import evaluate_statistical

# ------------------------------------------------------------
# 3. Configuratie
# ------------------------------------------------------------

CONFIG_FILE = (
    CONFIG_DIR / "RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml"
)

REPORT_FILE = (
    REPORT_DIR / "SMALL_V2_STATISTICAL_ACCEPTANCE.json"
)

SEED = 20261229

# ------------------------------------------------------------
# 4. Statistische acceptatieconfiguratie
# ------------------------------------------------------------

def build_acceptance_config():

    checks = {}

    definitions = [
        (
            "customer_country",
            "customers.country",
            "customers.countries",
        ),
        (
            "customer_segment",
            "customers.segment",
            "customers.segments",
        ),
        (
            "customer_active",
            "customers.active",
            "customers.active",
        ),
        (
            "product_category",
            "products.category",
            "products.categories",
        ),
        (
            "product_active",
            "products.active",
            "products.active",
        ),
        (
            "order_status",
            "orders.status",
            "orders.statuses",
        ),
        (
            "order_channel",
            "orders.channel",
            "orders.channels",
        ),
        (
            "item_quantity",
            "order_items.quantity",
            "order_items.quantity",
        ),
        (
            "item_discount",
            "order_items.discount_pct",
            "order_items.discounts",
        ),
    ]

    for name, source, target in definitions:
        checks[name] = {
            "source": source,
            "target_config": target,
        }

    return {
        "policy": {
            "categorical_tolerance": {
                "floor_proportion": 0.03,
                "z_multiplier": 3,
            }
        },
        "profile_policy": {
            "SMALL": {
                "categorical_frequency_fit": True,
                "required_presence": [
                    "completed_order",
                    "cancelled_order",
                    "zero_discount",
                    "positive_discount",
                    "repeat_customer",
                    "multi_item_order",
                    "all_channels",
                    "all_product_categories",
                ],
            }
        },
        "checks": checks,
    }


# ------------------------------------------------------------
# 5. SMALL v2-generatie
# ------------------------------------------------------------

def generate_small(cfg):

    customers = generate_customers_v2(
        300,
        cfg,
        seed=SEED,
    )

    products = generate_products_v2(
        80,
        cfg,
        seed=SEED,
    )

    orders = generate_orders_v2_fixed(
        1000,
        cfg,
        seed=SEED,
    )

    order_items = generate_order_items_v2(
        1000,
        cfg,
        seed=SEED,
    )

    return customers, products, orders, order_items


# ------------------------------------------------------------
# 6. Hoofdprogramma
# ------------------------------------------------------------

def main():

    print("SMALL v2: statistische acceptatietoets gestart")

    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(
            f"Configuratiebestand ontbreekt: {CONFIG_FILE}"
        )

    cfg = read_config(CONFIG_FILE)

    acceptance = build_acceptance_config()

    customers, products, orders, order_items = generate_small(cfg)

    result = evaluate_statistical(
        customers,
        products,
        orders,
        order_items,
        cfg,
        acceptance,
        profile="SMALL",
    )

    # Samenvatting
    statuses = Counter(
        row["status"]
        for row in result["results"]
    )

    result["record_counts"] = {
        "customers": len(customers),
        "products": len(products),
        "orders": len(orders),
        "order_items": len(order_items),
    }

    result["status_counts"] = dict(statuses)

    result["generator"] = (
        "v2 with generate_orders_v2_fixed"
    )

    result["acceptance_config_provenance"] = (
        "Reconstructed from previously stated criteria; "
        "original acceptance YAML not loaded"
    )

    result["release_decision"] = "NOT_READY"

    # Rapport opslaan
    REPORT_FILE.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
            default=str,
        ) + "\n",
        encoding="utf-8",
    )

    # Resultaten tonen
    print("\n=== STATISTISCHE ACCEPTATIE ===")

    print(
        json.dumps(
            {
                "record_counts": result["record_counts"],
                "status_counts": result["status_counts"],
                "failed_checks": result["failed_checks"],
                "unimplemented_checks": result["unimplemented_checks"],
                "release_decision": result["release_decision"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )

    failures = [
        row
        for row in result["results"]
        if row["status"] == "FAIL"
    ]

    if failures:
        print("\n=== AFWIJKINGEN ===")
        print(
            json.dumps(
                failures,
                ensure_ascii=False,
                indent=2,
            )
        )

    print(f"\nRapport opgeslagen: {REPORT_FILE}")

    if failures:
        print("\nSTATISTISCHE TOETS: FAIL")
    elif result["unimplemented_checks"]:
        print("\nSTATISTISCHE TOETS: GEDEELTELIJK GESLAAGD")
    else:
        print("\nSTATISTISCHE TOETS: PASS")


if __name__ == "__main__":
    main()