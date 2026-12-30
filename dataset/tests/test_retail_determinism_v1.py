"""Tests voor de deterministische bouwstenen, zonder externe afhankelijkheden."""
import unittest
from decimal import Decimal
from retail_determinism_v1 import random_u64, uniform_index, choose, net_line_amount, MASTER_SEED


class DeterminismTests(unittest.TestCase):
    def test_repeatable(self):
        args = (MASTER_SEED, 'orders', 'O0000000001', 'status')
        self.assertEqual(random_u64(*args), random_u64(*args))

    def test_independent_of_iteration_order(self):
        ids = ['O0000000001', 'O0000000002', 'O0000000003']
        forward = {i: random_u64(MASTER_SEED, 'orders', i, 'channel') for i in ids}
        reverse = {i: random_u64(MASTER_SEED, 'orders', i, 'channel') for i in reversed(ids)}
        self.assertEqual(forward, reverse)

    def test_field_and_entity_isolation(self):
        base = random_u64(MASTER_SEED, 'orders', 'O0000000001', 'status')
        self.assertNotEqual(base, random_u64(MASTER_SEED, 'orders', 'O0000000001', 'channel'))
        self.assertNotEqual(base, random_u64(MASTER_SEED, 'customers', 'O0000000001', 'status'))

    def test_prefix_stability_primitive(self):
        small = [random_u64(MASTER_SEED, 'orders', f'O{i:010d}', 'status') for i in range(1, 11)]
        large = [random_u64(MASTER_SEED, 'orders', f'O{i:010d}', 'status') for i in range(1, 101)]
        self.assertEqual(small, large[:10])

    def test_ranges(self):
        for i in range(200):
            self.assertTrue(0 <= uniform_index(7, MASTER_SEED, 'orders', str(i), 'channel') < 7)

    def test_money_round_half_up(self):
        self.assertEqual(net_line_amount(1, Decimal('0.05'), Decimal('50.00')), Decimal('0.03'))
        self.assertEqual(net_line_amount(2, Decimal('10.00'), Decimal('10.00')), Decimal('18.00'))

    def test_choice(self):
        opts = ('Webshop', 'Store', 'App', 'Partner')
        self.assertIn(choose(opts, MASTER_SEED, 'orders', 'O0000000001', 'channel'), opts)


if __name__ == '__main__':
    unittest.main()
