from ocr import select_candidate


def candidate(value, confidence, valid=True):
    return {'value': value, 'confidence': confidence, 'format_valid': valid}


def test_consensus_breaks_confidence_tie():
    attempts = [candidate('123', 95), candidate('456', 95),
                candidate('456', 60), candidate('456', 50)]
    assert select_candidate(attempts)['value'] == '456'


def test_confidence_has_priority_over_frequency():
    attempts = [candidate('123', 96)] + [candidate('456', 90)] * 3
    assert select_candidate(attempts)['value'] == '123'


def test_valid_format_has_priority():
    attempts = [candidate('X', 99, False)] * 3 + [candidate('123', 50)]
    assert select_candidate(attempts)['value'] == '123'


def test_empty_candidates():
    assert select_candidate([candidate(None, None, False)]) is None
