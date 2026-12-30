"""Contract- en determinismetests voor de eerste twee entiteiten."""
import unittest
from pathlib import Path
from decimal import Decimal
from retail_entities_v1 import (read_config, generate_customer, generate_product,
                                generate_customers, generate_products, weighted_choice)

CFG = read_config(Path(__file__).with_name('RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml'))

class EntityTests(unittest.TestCase):
    def test_customer_reproducible(self):
        self.assertEqual(generate_customer(17, CFG), generate_customer(17, CFG))

    def test_product_reproducible(self):
        self.assertEqual(generate_product(17, CFG), generate_product(17, CFG))

    def test_prefix_stability(self):
        self.assertEqual(generate_customers(12, CFG), generate_customers(300, CFG)[:12])
        self.assertEqual(generate_products(15, CFG), generate_products(80, CFG)[:15])

    def test_independent_of_order(self):
        ids = [3, 1, 2]
        a = {i: generate_customer(i, CFG) for i in ids}
        b = {i: generate_customer(i, CFG) for i in reversed(ids)}
        self.assertEqual(a, b)

    def test_schema_and_ranges(self):
        for row in generate_customers(300, CFG):
            self.assertEqual(set(row), {'customer_id','country','segment','registration_date','active'})
            self.assertIn(row['country'], CFG['customers']['countries'])
            self.assertIn(row['segment'], CFG['customers']['segments'])
            self.assertTrue(row['registration_date'].isoformat() <= '2025-12-31')
        for row in generate_products(80, CFG):
            self.assertEqual(set(row), {'product_id','product_name','category','unit_price_eur','active'})
            lo, hi = (Decimal(x) for x in CFG['products']['price_bands_eur'][row['category']])
            self.assertTrue(lo <= row['unit_price_eur'] <= hi)
            self.assertEqual(row['unit_price_eur'].as_tuple().exponent, -2)

    def test_unique_ids(self):
        self.assertEqual(len({r['customer_id'] for r in generate_customers(300, CFG)}), 300)
        self.assertEqual(len({r['product_id'] for r in generate_products(80, CFG)}), 80)

    def test_weighted_choice(self):
        options = {'A': 3, 'B': 1}
        self.assertEqual(weighted_choice(options,'test','id1','field'),
                         weighted_choice(options,'test','id1','field'))
        self.assertIn(weighted_choice(options,'test','id2','field'), options)

if __name__ == '__main__':
    unittest.main()
