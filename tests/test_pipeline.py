"""Reconstructed original five test scenarios from the development guide."""
from PIL import features
from generate_documents import DOCUMENTS, create_document
from ocr import normalize, validate, extract_document
from main import evaluate


def test_normalization():
    assert normalize('  ١٢٣\u200f   abc،  ') == '123 abc,'


def test_valid_fields():
    assert validate({'company_name': 'Example', 'tax_id': '0123456', 'address': 'Example street'}) == []


def test_invalid_fields():
    assert len(validate({'company_name': '', 'tax_id': '123', 'address': None})) == 3


def test_evaluation_counts_errors():
    truth = {'a': {'company_name': 'Example', 'tax_id': '1234567', 'address': 'Street'}}
    pred = {'a': {**truth['a'], 'tax_id': '0234567'}}
    assert evaluate(pred, truth)['correct_fields'] == 2


def test_ocr_reads_changed_tax_id(tmp_path):
    assert features.check('raqm'), 'Document generator requires RAQM'
    doc = DOCUMENTS['company_fr']
    image = tmp_path / 'changed.png'
    create_document({**doc, 'values': [doc['values'][0], '4826190', doc['values'][2]]}, image)
    values, _ = extract_document(image, 'fra', processed=True)
    assert values['tax_id'] == '4826190'
