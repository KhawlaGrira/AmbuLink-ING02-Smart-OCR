import json
from pathlib import Path
from ocr import extract_document, normalize, validate, FIELDS, confidence_warnings

DATA = Path('data')
OUTPUTS = Path('outputs')
LANGUAGES = {'company_fr': 'fra', 'company_ar': 'ara'}


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j-1] + (char_a != char_b)))
        previous = current
    return previous[-1]


def evaluate(predictions, truth):
    rows = []
    total_edits = total_chars = 0
    for doc, expected in truth.items():
        for field in FIELDS:
            value = predictions[doc].get(field)
            correct = value is not None and normalize(value) == normalize(expected[field])
            reference = normalize(expected[field])
            hypothesis = normalize(value or '')
            edits = edit_distance(reference, hypothesis)
            total_edits += edits
            total_chars += len(reference)
            rows.append({'document': doc, 'field': field, 'expected': expected[field], 'extracted': value, 'correct': correct, 'character_errors': edits})
    correct_count = sum(row['correct'] for row in rows)
    return {'correct_fields': correct_count, 'total_fields': len(rows), 'accuracy_percent': round(100 * correct_count / len(rows), 2), 'cer_percent': round(100 * total_edits / total_chars, 2) if total_chars else None, 'character_errors': total_edits, 'reference_characters': total_chars, 'details': rows}


if __name__ == '__main__':
    OUTPUTS.mkdir(exist_ok=True)
    predictions, diagnostics = {}, {}
    for mode in ('baseline', 'processed', 'optimized'):
        predictions[mode], diagnostics[mode] = {}, {}
        for doc, lang in LANGUAGES.items():
            values, attempts = extract_document(DATA / f'{doc}.png', lang, processed=(mode == 'processed'), optimized=(mode == 'optimized'))
            predictions[mode][doc] = values
            warnings = validate(values)
            if mode == 'optimized':
                warnings += confidence_warnings(attempts)
            diagnostics[mode][doc] = {'attempts': attempts, 'warnings': warnings}
            save_json(OUTPUTS / f'{doc}_{mode}.json', values)
    # La vérité terrain n'intervient qu'après l'extraction.
    truth = json.loads((DATA / 'ground_truth.json').read_text(encoding='utf-8'))
    scores = {mode: evaluate(pred, truth) for mode, pred in predictions.items()}
    save_json(OUTPUTS / 'evaluation.json', scores)
    save_json(OUTPUTS / 'diagnostics.json', diagnostics)
    for mode, score in scores.items():
        print(f"{mode}: {score['correct_fields']}/{score['total_fields']} = {score['accuracy_percent']} % | CER: {score['cer_percent']} %")
