import json
import pytest
from run_ocr import run


def test_output_does_not_overwrite_input(tmp_path):
    image = tmp_path / 'image.png'
    image.write_bytes(b'keep')
    with pytest.raises(ValueError, match='overwrite'):
        run(image, 'fra', image)
    assert image.read_bytes() == b'keep'


def test_adaptive_cli_without_ground_truth(monkeypatch, tmp_path):
    monkeypatch.setattr('run_ocr.infer_next', lambda *a: {'extracted': {'tax_id': '0123456'}, 'quality': {'status': 'review_required'}})
    monkeypatch.setattr('run_ocr.environment', lambda: {'tesseract': 'mock'})
    output = tmp_path / 'result.json'
    run(tmp_path / 'image.png', 'fra', output)
    assert json.loads(output.read_text())['extracted']['tax_id'] == '0123456'
