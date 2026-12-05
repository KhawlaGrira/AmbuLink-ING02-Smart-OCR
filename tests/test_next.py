import cv2
import numpy as np
import pytest
import pytesseract
from ocr_next import can_stop, recognize_field, recognize_once, infer_next


def candidate(value='1234567', confidence=95, variant='original', psm=7, valid=True):
    return dict(value=value,confidence=confidence,variant=variant,psm=psm,format_valid=valid)


def test_agreement():
    assert can_stop([candidate(),candidate(variant='gray_2x',psm=8)])


@pytest.mark.parametrize('alternative',[candidate(value='7654321',variant='gray_2x'),candidate(confidence=89,variant='gray_2x'),candidate(valid=False,variant='gray_2x'),candidate()])
def test_no_early_stop(alternative):
    assert not can_stop([candidate(),alternative])


def crop():
    img=np.full((100,350,3),255,np.uint8)
    cv2.putText(img,'0123456',(10,65),cv2.FONT_HERSHEY_SIMPLEX,1.4,(0,0,0),2)
    return img


def test_early_stop_preserves_leading_zero(monkeypatch):
    monkeypatch.setattr('ocr_next.recognize_once',lambda *args:('0123456',95))
    value,attempts=recognize_field(crop(),'fra','tax_id','adaptive')
    assert value=='0123456' and len(attempts)==2
    assert sum(a['selected'] for a in attempts)==1


def test_arabic_tax_id_full_search(monkeypatch):
    monkeypatch.setattr('ocr_next.recognize_once',lambda *args:('0123456',95))
    assert len(recognize_field(crop(),'ara','tax_id','adaptive')[1])==12


def test_disagreement_escalates(monkeypatch):
    monkeypatch.setattr('ocr_next.recognize_once',lambda img,lang,psm,*args:('0123456' if psm==7 else '1123456',95))
    assert len(recognize_field(crop(),'fra','tax_id','adaptive')[1])==12


def test_empty():
    assert recognize_field(np.full((100,350,3),255,np.uint8),'fra','company_name','adaptive')==(None,[])


def test_single_process_text_parity():
    gray=cv2.cvtColor(crop(),cv2.COLOR_BGR2GRAY)
    raw,confidence=recognize_once(gray,'eng',7,True)
    old=pytesseract.image_to_string(gray,lang='eng',config='--oem 1 --psm 7 -c tessedit_char_whitelist=0123456789').strip()
    assert raw==old=='0123456'
    assert confidence is not None


def test_best_requires_model(tmp_path):
    with pytest.raises(ValueError,match='ara.traineddata'):
        infer_next(tmp_path/'none.png','ara','adaptive_best',tmp_path)
