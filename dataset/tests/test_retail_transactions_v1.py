"""Functionele tests voor Orders en OrderItems op een kleine steekproef."""
import unittest
from datetime import timezone
from decimal import Decimal
from pathlib import Path
from retail_entities_v1 import read_config, generate_customer, generate_product
from retail_transactions_v1 import (generate_order, generate_order_items,
                                    generate_orders, generate_all_order_items, realized_revenue)
CFG = read_config(Path(__file__).with_name('RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'))

class TransactionTests(unittest.TestCase):
    def test_repeatable_and_order_independent(self):
        self.assertEqual(generate_order(17, CFG), generate_order(17, CFG))
        self.assertEqual(generate_order_items(17, CFG), generate_order_items(17, CFG))
        a = {i: generate_order(i, CFG) for i in [3, 1, 2]}
        b = {i: generate_order(i, CFG) for i in [2, 3, 1]}
        self.assertEqual(a, b)

    def test_fk_and_dates(self):
        for i in range(1, 101):
            order = generate_order(i, CFG)
            ci = int(order['customer_id'][1:])
            customer = generate_customer(ci, CFG)
            self.assertLessEqual(customer['registration_date'], order['order_date'].date())
            self.assertEqual(order['order_date'].tzinfo, timezone.utc)
            self.assertTrue(2023 <= order['order_date'].year <= 2025)
            for item in generate_order_items(i, CFG):
                self.assertEqual(item['order_id'], order['order_id'])
                pi = int(item['product_id'][1:])
                self.assertEqual(item['unit_price_eur'], generate_product(pi, CFG)['unit_price_eur'])
                self.assertGreaterEqual(item['quantity'], 1)
                self.assertTrue(Decimal('0') <= item['discount_pct'] <= Decimal('100'))

    def test_unique_composite_keys_and_count(self):
        items = generate_all_order_items(100, CFG)
        self.assertEqual(len({(x['order_id'],x['line_number']) for x in items}), len(items))
        self.assertTrue(all(1 <= len(generate_order_items(i, CFG)) <= 5 for i in range(1,101)))

    def test_prefix_and_revenue(self):
        orders10, items10 = generate_orders(10, CFG), generate_all_order_items(10, CFG)
        self.assertEqual(orders10, generate_orders(20, CFG)[:10])
        self.assertEqual(items10, [x for x in generate_all_order_items(20, CFG) if int(x['order_id'][1:]) <= 10])
        self.assertGreaterEqual(realized_revenue(orders10, items10), Decimal('0.00'))

if __name__ == '__main__': unittest.main()
