"""Uitvoerbare testspecificatie voor de nog te bouwen retail_quota_v2-module.
Run vanuit dataset/tests met dataset/generators op PYTHONPATH, bijvoorbeeld via pytest.
Deze tests worden tot implementatie overgeslagen, niet als geslaagd gerapporteerd.
"""
import pytest
quota = pytest.importorskip('retail_quota_v2', reason='v2-generator nog niet geimplementeerd')

@pytest.mark.parametrize('size,weights,expected', [
    (1000, [55,20,20,5], [550,200,200,50]),
    (7, [1,1,1], [3,2,2]),
    (5, [0,1], [0,5]),
])
def test_largest_remainder(size,weights,expected):
    assert quota.largest_remainder(size,weights)==expected

def test_full_block_channels():
    ids=[f'O{i:08d}' for i in range(1,1001)]
    result=quota.assign_block(ids, ['Webshop','Store','App','Partner'], [55,20,20,5],
                              entity='orders',field='channel',block_index=0,seed=20261229)
    assert {c:list(result.values()).count(c) for c in ['Webshop','Store','App','Partner']} == dict(zip(['Webshop','Store','App','Partner'],[550,200,200,50]))
    assert result==quota.assign_block(list(reversed(ids)), ['Webshop','Store','App','Partner'],[55,20,20,5],entity='orders',field='channel',block_index=0,seed=20261229)

def test_prefix_uses_full_block_mapping():
    ids=[f'O{i:08d}' for i in range(1,1001)]
    full=quota.assign_block(ids,['Webshop','Store','App','Partner'],[55,20,20,5],entity='orders',field='channel',block_index=0,seed=20261229)
    partial=quota.assign_prefix(ids[:100],full_block_ids=ids,categories=['Webshop','Store','App','Partner'],weights=[55,20,20,5],entity='orders',field='channel',block_index=0,seed=20261229)
    assert partial=={i:full[i] for i in ids[:100]}

@pytest.mark.parametrize('weights', [[0,0],[-1,2],[]])
def test_invalid_weights(weights):
    with pytest.raises(ValueError): quota.largest_remainder(10,weights)
