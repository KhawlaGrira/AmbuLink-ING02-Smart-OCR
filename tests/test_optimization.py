import cv2
import numpy as np
import pytest
from main import edit_distance, evaluate
from ocr import optimized_read_field, confidence_warnings


@pytest.mark.parametrize('reference,prediction,errors', [
    ('7654321', '1654321', 1), ('abc', '', 3), ('abc', 'abxc', 1),
    ('abc', 'ac', 1), ('abc', 'abc', 0),
])
def test_edit_distance(reference, prediction, errors):
    assert edit_distance(reference, prediction) == errors


def test_blank_crop():
    crop = np.full((100, 200, 3), 255, dtype=np.uint8)
    assert optimized_read_field(crop, 'ara') == (None, [])


def test_selection_and_review(monkeypatch):
    import ocr
    crop = np.full((100, 200, 3), 255, dtype=np.uint8)
    cv2.putText(crop, '1234567', (5, 60), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 0, 0), 2)
    def fake_string(img, lang, config):
        return '2345678' if '--psm 8' in config else '1234567'
    def fake_data(img, lang, config, output_type):
        return {'text': [fake_string(img, lang, config)],
                'conf': [90 if '--psm 8' in config else 70]}
    monkeypatch.setattr(ocr.pytesseract, 'image_to_string', fake_string)
    monkeypatch.setattr(ocr.pytesseract, 'image_to_data', fake_data)
    value, attempts = optimized_read_field(crop, 'ara', numeric=True)
    assert value == '2345678'
    assert sum(a['selected'] for a in attempts) == 1
    assert confidence_warnings({'tax_id': attempts})


def test_cer_evaluation():
    truth = {'doc': {'company_name': 'AB', 'tax_id': '1234567', 'address': 'CD'}}
    pred = {'doc': {'company_name': 'AB', 'tax_id': '1234568', 'address': 'CD'}}
    result = evaluate(pred, truth)
    assert result['correct_fields'] == 2
    assert result['character_errors'] == 1
    assert result['reference_characters'] == 11
    assert result['cer_percent'] == 9.09
