"""V2 adapter: retains v1 generation and replaces quota-controlled attributes.
Requires retail_entities_v1, retail_transactions_v1, retail_quota_v2 on import path.
"""
from decimal import Decimal
from retail_determinism_v1 import uniform_index
from retail_quota_v2 import assign_block
from retail_entities_v1 import generate_customers as _customers, generate_products as _products
from retail_transactions_v1 import generate_orders as _orders, generate_all_order_items as _items

BLOCK_SIZES = {'customers': 300, 'products': 80, 'orders': 1000}
FIELDS = {'customers': ('country', 'segment'), 'products': ('category',), 'orders': ('status', 'channel')}
KEYS = {'customers': ('customer_id', 'C', 8), 'products': ('product_id', 'P', 6), 'orders': ('order_id', 'O', 10)}


def _apply(records, cfg, entity, seed):
    """Compute full canonical block mapping, including for partial prefixes."""
    if not records:
        return records
    size = BLOCK_SIZES[entity]
    key, prefix, width = KEYS[entity]
    for field in FIELDS[entity]:
        weights_map = cfg[entity][{'country':'countries', 'segment':'segments', 'category':'categories', 'status':'statuses', 'channel':'channels'}[field]]
        categories, weights = list(weights_map), list(weights_map.values())
        mapping = {}
        blocks = {(int(r[key][1:])-1)//size for r in records}
        for block in blocks:
            full_ids = [f'{prefix}{i:0{width}d}' for i in range(block*size+1,(block+1)*size+1)]
            mapping.update(assign_block(full_ids, categories, weights, entity=entity, field=field, block_index=block, seed=seed))
        for record in records:
            record[field] = mapping[record[key]]
    return records


def generate_customers_v2(count, cfg, seed=20261229):
    return _apply(_customers(count,cfg,seed),cfg,'customers',seed)


def generate_products_v2(count, cfg, seed=20261229):
    products = _apply(_products(count,cfg,seed),cfg,'products',seed)
    for product in products:
        category = product['category']
        lo,hi = (Decimal(str(x)) for x in cfg['products']['price_bands_eur'][category])
        low,high = int(lo*100),int(hi*100)
        if low < 0 or high < low:
            raise ValueError('Invalid product price band')
        rid = product['product_id']
        cents = low + uniform_index(high-low+1,seed,'products',rid,'unit_price_eur')
        product['unit_price_eur'] = (Decimal(cents)/100).quantize(Decimal('0.01'))
        product['product_name'] = f"{category} product {int(rid[1:]):06d}"
    return products


def generate_orders_v2(count, cfg, seed=20261229):
    return _apply(_orders(count,cfg,seed),cfg,'orders',seed)


def generate_order_items_v2(count, cfg, seed=20261229):
    items = _items(count,cfg,seed)
    # Snapshot v2 product catalog prices; v1 item prices are no longer authoritative.
    product_ids = {int(item['product_id'][1:]) for item in items}
    catalog = {p['product_id']:p for p in generate_products_v2(max(product_ids,default=0),cfg,seed)}
    for item in items:
        item['unit_price_eur'] = catalog[item['product_id']]['unit_price_eur']
    return items
