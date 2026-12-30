# Gezamenlijk SMALL-acceptatierapport

**Releasebesluit: NOT_READY**

## Samenvatting
- Records: {'customers': 300, 'products': 80, 'orders': 1000, 'order_items': 1872}
- Contract: PASS (0 gerapporteerde problemen)
- Statistische marginale/zonecontroles: FAIL; 48 resultaten
- Conditionele controles: PASS; 11 toetsen
- Twee onafhankelijke processen identiek: True
- Vergelijking vorige baseline: False
- Huidige SHA-256: `297e21bd04dc3384cdc53057dc26f391891af0cc3f18504c0169e666b05499b2`
- Vorige SHA-256: `37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2`
- Omzet: 646206.97 EUR; onafhankelijke berekening gelijk: True

## Afwijkingen
- FAIL order_channel: {"check": "order_channel", "category": "App", "n": 1000, "observed_count": 238, "expected_share": 0.2, "observed_share": 0.238, "difference_pp": 3.8, "tolerance_pp": 3.7947, "status": "FAIL"}

## Nog niet afgerond
- customer_selection_by_segment
- product_popularity
- order_calendar
- cross_profile_consistency
- independent_revenue_recalculation
- Profielvergelijking SMALL/STANDARD/LARGE is niet uitgevoerd.
- Geen Parquet of release-manifest gepubliceerd.

## Volledige toetsresultaten
- customer_country: PASS
- customer_country: PASS
- customer_country: PASS
- customer_segment: PASS
- customer_segment: PASS
- customer_segment: PASS
- customer_active: PASS
- customer_active: PASS
- product_category: PASS
- product_category: PASS
- product_category: PASS
- product_category: PASS
- product_category: PASS
- product_active: PASS
- product_active: PASS
- order_status: PASS
- order_status: PASS
- order_channel: PASS
- order_channel: PASS
- order_channel: FAIL
- order_channel: PASS
- item_quantity: PASS
- item_quantity: PASS
- item_quantity: PASS
- item_quantity: PASS
- item_quantity: PASS
- item_discount: PASS
- item_discount: PASS
- item_discount: PASS
- item_discount: PASS
- item_discount: PASS
- item_discount: PASS
- order_item_count_1_1000: PASS
- order_item_count_1_1000: PASS
- order_item_count_1_1000: PASS
- order_item_count_1_1000: PASS
- order_item_count_1_1000: PASS
- customer_selection_by_segment: NOT_IMPLEMENTED
- product_popularity: NOT_IMPLEMENTED
- order_calendar: NOT_IMPLEMENTED
- cross_profile_consistency: NOT_IMPLEMENTED
- independent_revenue_recalculation: NOT_IMPLEMENTED
- presence_completed_order: PASS
- presence_cancelled_order: PASS
- presence_zero_discount: PASS
- presence_positive_discount: PASS
- presence_repeat_customer: PASS
- presence_multi_item_order: PASS
- customer_segment_given_candidates:Consumer: PASS (afwijking 0.9092 pp, grens 4.2096 pp)
- customer_segment_given_candidates:Business: PASS (afwijking 0.7096 pp, grens 3.0 pp)
- customer_segment_given_candidates:Loyalty: PASS (afwijking 0.1996 pp, grens 3.752 pp)
- product_rank_1_pool_80: PASS (afwijking 0.2802 pp, grens 3.0 pp)
- product_rank_2_pool_80: PASS (afwijking 0.7811 pp, grens 3.0 pp)
- product_rank_3_pool_80: PASS (afwijking 0.0141 pp, grens 3.0 pp)
- product_rank_5_pool_80: PASS (afwijking 0.4034 pp, grens 3.0 pp)
- product_rank_10_pool_80: PASS (afwijking 0.2524 pp, grens 3.0 pp)
- order_year_conditioned:2023: PASS (afwijking 1.8706 pp, grens 3.0 pp)
- order_year_conditioned:2024: PASS (afwijking 0.894 pp, grens 3.7654 pp)
- order_year_conditioned:2025: PASS (afwijking 2.7646 pp, grens 3.8095 pp)
