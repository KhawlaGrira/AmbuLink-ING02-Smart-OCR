import re
from collections import Counter
import shutil
import unicodedata
from pathlib import Path
import cv2
import numpy as np
import pytesseract

FIELDS = ('company_name', 'tax_id', 'address')

if not shutil.which('tesseract'):
    exe = Path('C:/Program Files/Tesseract-OCR/tesseract.exe')
    if exe.exists():
        pytesseract.pytesseract.tesseract_cmd = str(exe)


def normalize(text):
    text = unicodedata.normalize('NFKC', text)
    chars = []
    for ch in text:
        if unicodedata.category(ch) == 'Cf':
            continue
        if ch.isdecimal():
            ch = str(unicodedata.decimal(ch))
        chars.append(ch)
    return ' '.join(''.join(chars).replace('،', ',').split())


def preprocess(crop):
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if cv2.countNonZero(255 - binary):
        x, y, w, h = cv2.boundingRect(255 - binary)
        binary = binary[y:y+h, x:x+w]
    return cv2.copyMakeBorder(binary, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)


def read_field(crop, language, numeric=False):
    lang = 'eng' if numeric else language
    attempts = []
    for psm in (7, 13):
        config = f'--oem 1 --psm {psm}'
        if numeric:
            config += ' -c tessedit_char_whitelist=0123456789'
        raw = pytesseract.image_to_string(crop, lang=lang, config=config).strip()
        attempts.append({'psm': psm, 'raw_text': raw})
        if normalize(raw):
            break
    return normalize(raw) or None, attempts


def extract_document(path, language, processed=True, optimized=False):
    image = cv2.imdecode(np.frombuffer(Path(path).read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f'Image illisible : {path}')
    image = cv2.resize(image, (1200, 800))
    result, details = {}, {}
    for i, field in enumerate(FIELDS):
        y = 205 + 180 * i
        crop = image[y-15:y+100, 65:1135]
        if optimized:
            result[field], details[field] = optimized_read_field(crop, language, numeric=(field == 'tax_id'))
            continue
        if processed:
            crop = preprocess(crop)
        else:
            crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        result[field], details[field] = read_field(crop, language, numeric=(field == 'tax_id'))
    return result, details


def validate(result):
    warnings = []
    for field in FIELDS:
        if not result.get(field):
            warnings.append(f'{field}: champ vide')
    if result.get('tax_id') and not re.fullmatch(r'[0-9]{7}', result['tax_id']):
        warnings.append('tax_id: format synthétique invalide')
    return warnings


def optimized_read_field(crop, language, numeric=False):
    """Select using format, engine confidence and consensus tie-breaking, not truth."""
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    if not cv2.countNonZero(mask):
        return None, []
    x, y, w, h = cv2.boundingRect(mask)
    tight = gray[y:y+h, x:x+w]

    def bordered(img):
        return cv2.copyMakeBorder(img, 20, 20, 20, 20,
                                  cv2.BORDER_CONSTANT, value=255)

    enlarged = cv2.resize(tight, None, fx=2, fy=2,
                          interpolation=cv2.INTER_CUBIC)
    variants = {
        'original': gray,
        'otsu': preprocess(crop),
        'gray_tight': bordered(tight),
        'gray_2x': bordered(enlarged),
    }
    lang = 'eng' if numeric else language
    attempts = []
    for variant, img in variants.items():
        for psm in ((7, 8, 13) if numeric else (7, 13)):
            config = f'--oem 1 --psm {psm}'
            if numeric:
                config += ' -c tessedit_char_whitelist=0123456789'
            raw = pytesseract.image_to_string(img, lang=lang, config=config).strip()
            value = normalize(raw) or None
            data = pytesseract.image_to_data(img, lang=lang, config=config,
                                            output_type=pytesseract.Output.DICT)
            weighted = [(float(c), len(t.strip()))
                        for c, t in zip(data['conf'], data['text'])
                        if float(c) >= 0 and t.strip()]
            confidence = (sum(c*n for c, n in weighted) / sum(n for _, n in weighted)
                          if weighted else None)
            valid = bool(value and (not numeric or re.fullmatch(r'[0-9]{7}', value)))
            attempts.append({'variant': variant, 'psm': psm, 'raw_text': raw,
                             'value': value, 'confidence': confidence,
                             'format_valid': valid, 'selected': False})
    winner = select_candidate(attempts)
    if winner is None:
        return None, attempts
    winner['selected'] = True
    return winner['value'], attempts


def select_candidate(attempts):
    """Rank by format, confidence, then candidate frequency (tie-break only)."""
    candidates = [a for a in attempts if a['value']]
    if not candidates:
        return None
    support = Counter((a['format_valid'], a['value']) for a in candidates)
    return max(candidates, key=lambda a: (
        a['format_valid'],
        a['confidence'] if a['confidence'] is not None else -1,
        support[(a['format_valid'], a['value'])],
    ))


def confidence_warnings(details, threshold=80):
    """Heuristic review flags; Tesseract confidence is not a probability."""
    warnings = []
    for field, attempts in details.items():
        winner = next((a for a in attempts if a.get('selected')), None)
        if winner is None:
            warnings.append(f'{field}: no OCR candidate selected')
            continue
        confidence = winner['confidence']
        if confidence is None or confidence < threshold:
            warnings.append(f'{field}: low or unavailable OCR confidence')
        alternatives = {a['value'] for a in attempts if a['format_valid']}
        if len(alternatives) > 1:
            warnings.append(f'{field}: OCR candidates disagree; manual review recommended')
    return warnings
