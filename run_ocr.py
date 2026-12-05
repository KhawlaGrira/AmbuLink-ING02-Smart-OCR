"""Single-document inference CLI. Does not use expected values or ground truth."""
import argparse
import hashlib
import os
import sys
from pathlib import Path

import cv2
from PIL import Image
from engineering import MODES, LANGUAGES, environment, infer, write_json
from ocr_next import PROFILES, infer_next


def run(image, language, output, mode='adaptive', best_dir=None):
    image, output = Path(image), Path(output)
    if image.resolve() == output.resolve():
        raise ValueError('Output must not overwrite the input image')
    if output.suffix.lower() != '.json':
        raise ValueError('Output must be a JSON file')
    if mode in MODES:
        result = infer(image, language, mode)
    else:
        result = infer_next(image, language, mode, best_dir)
    result['environment'] = {**environment(), 'omp_thread_limit': os.environ.get('OMP_THREAD_LIMIT')}
    if mode == 'adaptive_best':
        result['best_arabic_model_sha256'] = hashlib.sha256((Path(best_dir) / 'ara.traineddata').read_bytes()).hexdigest()
    write_json(output, result)
    return result


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--language', required=True, choices=LANGUAGES)
    parser.add_argument('--mode', choices=MODES + PROFILES, default='adaptive')
    parser.add_argument('--best-dir', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    os.environ.setdefault('OMP_THREAD_LIMIT', '1')
    try:
        result = run(args.image, args.language, args.output, args.mode, args.best_dir)
    except (OSError, ValueError, RuntimeError, cv2.error, Image.DecompressionBombError) as exc:
        print(f'Inference failed: {exc}', file=sys.stderr)
        return 2
    print(f"{result['quality']['status']} | OCR: {result['latency_seconds']} s | {args.output}")
    return 0


if __name__ == '__main__':
    raise SystemExit(cli())
