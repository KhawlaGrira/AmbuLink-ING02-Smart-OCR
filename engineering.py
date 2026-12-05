"""Standalone inference with quality checks. Never reads ground truth."""
import argparse
import hashlib
import json
import platform
import re
import sys
import time
from pathlib import Path

import cv2
import PIL
import pytesseract
from PIL import Image
from ocr import FIELDS, extract_document, validate, confidence_warnings

MODES = ('baseline', 'processed', 'optimized')
LANGUAGES = ('fra', 'ara')


def inspect_input(path, language):
    path = Path(path)
    if language not in LANGUAGES:
        raise ValueError('Supported languages: fra, ara')
    if not path.is_file():
        raise ValueError(f'Input image not found: {path}')
    with Image.open(path) as image:
        width, height = image.size
        if image.format not in {'PNG', 'JPEG'}:
            raise ValueError('Only PNG and JPEG supported')
        if width * height > 20_000_000 or width < 600 or height < 400:
            raise ValueError('Unsupported image dimensions')
        if abs(width / height / 1.5 - 1) > 0.05:
            raise ValueError('Expected approximately 3:2 aspect ratio for fixed template')
        image.verify()
    return {'width': width, 'height': height, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def environment():
    return {'python': platform.python_version(), 'platform': platform.platform(),
            'opencv': cv2.__version__, 'pillow': PIL.__version__,
            'pytesseract': pytesseract.__version__, 'tesseract': str(pytesseract.get_tesseract_version()),
            'languages': sorted(pytesseract.get_languages(config=''))}


def check_languages(language):
    missing = {language, 'eng'} - set(pytesseract.get_languages(config=''))
    if missing:
        raise ValueError('Missing Tesseract models: ' + ', '.join(sorted(missing)))


def quality_decision(values, attempts, mode):
    warnings = validate(values)
    if mode == 'optimized':
        warnings += confidence_warnings(attempts)
    else:
        warnings.append('Confidence and consensus not evaluated in this mode')
    fields = {}
    for field in FIELDS:
        winner = next((a for a in attempts.get(field, []) if a.get('selected')), None)
        value = values.get(field)
        if mode == 'optimized' and winner is None:
            warnings.append(f'{field}: selected candidate unavailable')
        fields[field] = {'value': value, 'confidence': winner.get('confidence') if winner else None,
                         'format_valid': bool(value) and (field != 'tax_id' or bool(re.fullmatch(r'[0-9]{7}', value))),
                         'candidate_count': len(attempts.get(field, []))}
    return {'status': 'review_required' if warnings else 'accepted_by_checks', 'warnings': list(dict.fromkeys(warnings)), 'fields': fields}


def infer(path, language, mode='optimized', *, verify_models=True):
    if mode not in MODES:
        raise ValueError(f'Unsupported mode: {mode}')
    path = Path(path)
    metadata = inspect_input(path, language)
    if verify_models:
        check_languages(language)
    started = time.perf_counter()
    values, attempts = extract_document(path, language, processed=mode == 'processed', optimized=mode == 'optimized')
    return {'schema_version': '1.0', 'source': {'file': path.name, 'language': language, **metadata},
            'mode': mode, 'extracted': values, 'quality': quality_decision(values, attempts, mode),
            'latency_seconds': round(time.perf_counter() - started, 4), 'attempts': attempts}


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--language', required=True, choices=LANGUAGES)
    parser.add_argument('--mode', choices=MODES, default='optimized')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.image.resolve() == args.output.resolve():
            raise ValueError('Output must not overwrite the input image')
        result = infer(args.image, args.language, args.mode)
        result['environment'] = environment()
        write_json(args.output, result)
        print(f"{result['quality']['status']} | OCR: {result['latency_seconds']} s | {args.output}")
    except (OSError, ValueError, RuntimeError, cv2.error, Image.DecompressionBombError) as exc:
        print(f'Inference failed: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(cli())
