import json
import pytest
from holdout import generate, CASES
from benchmark import CASES as DEVELOPMENT_CASES


def test_holdout_unique_and_disjoint(tmp_path):
    assert {tuple(row[2]) for row in CASES}.isdisjoint({tuple(row[2]) for row in DEVELOPMENT_CASES})
    root = tmp_path / 'holdout'
    generate(root)
    truth = json.loads((root / 'ground_truth.json').read_text(encoding='utf-8'))
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    assert len(truth) == len(manifest) == 8
    assert set(truth) == set(manifest)
    assert all((root / entry['file']).is_file() for entry in manifest.values())
    for name, _, _ in CASES:
        assert truth[f'{name}_clean'] == truth[f'{name}_stress']


def test_holdout_refuses_regeneration(tmp_path):
    with pytest.raises(ValueError, match='already exists'):
        generate(tmp_path)
