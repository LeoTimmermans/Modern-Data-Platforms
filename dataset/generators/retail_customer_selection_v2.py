"""Fix v2 order/customer mismatch without modifying v1 or existing v2 files.

The original v1 order generator chooses customers from the v1 segment catalogue.
This adapter chooses from the *quota-assigned v2* catalogue and recalculates the
order date for the selected customer's registration date.
"""
from functools import lru_cache
from retail_entities_v2 import generate_customers_v2, generate_orders_v2 as _orders_v2
from retail_transactions_v1 import weighted_values, _order_date

# Canonical pool sizes are determined by the v1 order index zones.
# Never derive them from the requested profile size: that would change old IDs.
_CANONICAL_POOLS = ((1000, 300), (50000, 12000), (2000000, 250000))


def _pool_size(order_index):
    if not isinstance(order_index, int) or order_index < 1:
        raise ValueError('order_index must be a positive integer')
    for maximum, pool in _CANONICAL_POOLS:
        if order_index <= maximum:
            return pool
    raise ValueError('order index exceeds configured canonical range')


def generate_orders_v2_fixed(count, cfg, seed=20261229):
    """Generate orders with v2-consistent weighted customer selection.

    The selected customer and date depend on order ID, seed, config and the
    fixed canonical pool, not on generation order or the requested count.
    """
    if type(count) is not int or count < 0:
        raise ValueError('count must be a non-negative integer')
    orders = _orders_v2(count, cfg, seed)
    pool_cache = {}
    for index, order in enumerate(orders, start=1):
        pool_size = _pool_size(index)
        if pool_size not in pool_cache:
            customers = generate_customers_v2(pool_size, cfg, seed)
            segment_weights = cfg['orders']['customer_selection']['segment_weights']
            pool_cache[pool_size] = (customers, [segment_weights[c['segment']] for c in customers])
        customers, weights = pool_cache[pool_size]
        rid = order['order_id']
        customer = weighted_values(customers, weights, 'orders', rid, 'customer_choice', seed)
        order['customer_id'] = customer['customer_id']
        order['order_date'] = _order_date(customer, cfg, rid, seed)
    return orders
