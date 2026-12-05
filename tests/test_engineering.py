from PIL import Image
import pytest
from engineering import inspect_input, infer, quality_decision
from benchmark import summarize


def test_missing_image(tmp_path):
    with pytest.raises(ValueError, match='not found'):
        inspect_input(tmp_path / 'missing.png', 'fra')


def test_invalid_language(tmp_path):
    with pytest.raises(ValueError, match='Supported languages'):
        inspect_input(tmp_path / 'missing.png', 'eng')


@pytest.mark.parametrize('size, message', [((800, 800), 'aspect ratio'), ((300, 200), 'dimensions')])
def test_invalid_geometry(tmp_path, size, message):
    path = tmp_path / 'form.png'
    Image.new('RGB', size, 'white').save(path)
    with pytest.raises(ValueError, match=message):
        inspect_input(path, 'fra')


def test_corrupt_image(tmp_path):
    path = tmp_path / 'corrupt.png'
    path.write_bytes(b'not an image')
    with pytest.raises(OSError):
        inspect_input(path, 'fra')


def test_inference_without_ground_truth(tmp_path, monkeypatch):
    path = tmp_path / 'form.png'
    Image.new('RGB', (1200, 800), 'white').save(path)
    values = {'company_name': 'Example', 'tax_id': '0123456', 'address': 'Example street'}
    attempts = {k: [{'value': v, 'selected': True, 'confidence': 95, 'format_valid': True}] for k,v in values.items()}
    monkeypatch.setattr('engineering.extract_document', lambda *a, **kw: (values, attempts))
    result = infer(path, 'fra', verify_models=False)
    assert result['extracted'] == values
    assert result['quality']['status'] == 'accepted_by_checks'
    assert len(result['source']['sha256']) == 64


def test_invalid_field_requires_review():
    result = quality_decision({'company_name': 'Example', 'tax_id': '12', 'address': None}, {}, 'optimized')
    assert result['status'] == 'review_required'
    assert not result['fields']['tax_id']['format_valid']


def test_benchmark_detects_false_accept():
    truth = {'a': {'company_name':'A', 'tax_id':'1234567', 'address':'B'}}
    results = {'a': {'extracted': {**truth['a'], 'tax_id':'1234568'}, 'quality':{'status':'accepted_by_checks'}, 'latency_seconds':1.0}}
    manifest = {'a': {'language':'fra', 'condition':'clean'}}
    report = summarize(results, truth, manifest)
    assert report['review']['accepted_with_errors'] == 1
    assert report['overall']['correct_fields'] == 2
    assert report['by_field']['tax_id']['accuracy_percent'] == 0
