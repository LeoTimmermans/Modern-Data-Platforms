"""Deterministic quota assignment for canonical retail blocks (mdp-quota-v2).

Full-block quotas use exact integer arithmetic and SHA-256 rank ordering.
Partial profiles must pass the complete canonical block to assign_prefix.
"""
from __future__ import annotations

import hashlib
from collections import Counter
from typing import Sequence

ALGORITHM = 'mdp-quota-v2'


def largest_remainder(size: int, weights: Sequence[int]) -> list[int]:
    """Allocate `size` positions by Hamilton's largest remainder method.

    Ties use the configured category order (lower index wins).
    """
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError('size must be a nonnegative integer')
    if not weights or any(isinstance(w, bool) or not isinstance(w, int) or w < 0 for w in weights):
        raise ValueError('weights must be nonempty nonnegative integers')
    total = sum(weights)
    if total <= 0:
        raise ValueError('weight sum must be positive')
    numerators = [size * w for w in weights]
    counts = [v // total for v in numerators]
    remaining = size - sum(counts)
    rank = sorted(range(len(weights)), key=lambda i: (-(numerators[i] % total), i))
    for i in rank[:remaining]:
        counts[i] += 1
    return counts


def _encoded_rank(seed: int, entity: str, field: str, block_index: int, record_id: str) -> bytes:
    fields = [ALGORITHM, str(seed), entity, field, str(block_index), record_id]
    encoded = bytearray()
    for field_value in fields:
        raw = field_value.encode('utf-8')
        encoded.extend(len(raw).to_bytes(4, 'big'))
        encoded.extend(raw)
    return hashlib.sha256(encoded).digest()


def assign_block(
    ids: Sequence[str], categories: Sequence[str], weights: Sequence[int], *,
    entity: str, field: str, block_index: int, seed: int,
) -> dict[str, str]:
    """Assign exact quotas within a *complete* canonical block.

    Caller must provide all canonical IDs in the block. Their expected count
    and membership are verified by the caller's profile/block validator.
    """
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError('seed must be an integer')
    if not isinstance(block_index, int) or isinstance(block_index, bool) or block_index < 0:
        raise ValueError('block_index must be nonnegative')
    if not isinstance(entity, str) or not entity or not isinstance(field, str) or not field:
        raise ValueError('entity and field must be nonempty strings')
    if not categories or len(categories) != len(weights) or any(not isinstance(c, str) or not c for c in categories):
        raise ValueError('categories and weights must be nonempty and aligned')
    if len(set(categories)) != len(categories):
        raise ValueError('categories must be unique')
    if any(not isinstance(rid, str) or not rid for rid in ids) or len(set(ids)) != len(ids):
        raise ValueError('record IDs must be nonempty unique strings')
    counts = largest_remainder(len(ids), weights)
    ordered = sorted(ids, key=lambda rid: (_encoded_rank(seed, entity, field, block_index, rid), rid.encode('utf-8')))
    assigned = {}
    offset = 0
    for category, count in zip(categories, counts):
        for rid in ordered[offset:offset + count]:
            assigned[rid] = category
        offset += count
    assert offset == len(ids)
    return assigned


def assign_prefix(
    ids: Sequence[str], *, full_block_ids: Sequence[str],
    categories: Sequence[str], weights: Sequence[int], entity: str,
    field: str, block_index: int, seed: int,
) -> dict[str, str]:
    """Select an immutable subset from the *full-block* mapping.

    Do not recalculate quotas for the subset.
    """
    full = assign_block(full_block_ids, categories, weights, entity=entity,
                        field=field, block_index=block_index, seed=seed)
    if len(set(ids)) != len(ids) or any(rid not in full for rid in ids):
        raise ValueError('subset IDs must be unique members of full block')
    return {rid: full[rid] for rid in ids}


def validate_exact_counts(mapping: dict[str, str], categories: Sequence[str], weights: Sequence[int]) -> bool:
    """Validate full-block category counts against exact quotas."""
    expected = dict(zip(categories, largest_remainder(len(mapping), weights)))
    return Counter(mapping.values()) == Counter(expected)
