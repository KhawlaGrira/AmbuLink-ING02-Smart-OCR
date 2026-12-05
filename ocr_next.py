"""Experimental OCR profiles, preserving the original engine and evaluation."""
import csv
import io
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from PIL import Image
from ocr import FIELDS, normalize, preprocess, select_candidate
from engineering import inspect_input, check_languages, quality_decision

PROFILES = ('single_pass', 'adaptive', 'adaptive_best')


def recognize_once(image, lang, psm, numeric=False, tessdata=None):
    """Logical-order TXT and word-confidence TSV from one engine process."""
    with tempfile.TemporaryDirectory(prefix='ambulink_') as tmp:
        source, output = Path(tmp) / 'input.png', Path(tmp) / 'result'
        Image.fromarray(image).save(source)
        cmd = [pytesseract.pytesseract.tesseract_cmd, str(source), str(output),
               '-l', lang, '--oem', '1', '--psm', str(psm)]
        if tessdata is not None:
            cmd += ['--tessdata-dir', str(Path(tessdata).resolve())]
        if numeric:
            cmd += ['-c', 'tessedit_char_whitelist=0123456789']
        # Explicit output flags avoid relying on configs/txt and configs/tsv
        # in an isolated tessdata directory containing only a trained model.
        cmd += ['-c', 'tessedit_create_txt=1', '-c', 'tessedit_create_tsv=1']
        proc = subprocess.run(cmd, capture_output=True, timeout=60,
                              env={**os.environ, 'OMP_THREAD_LIMIT': os.environ.get('OMP_THREAD_LIMIT', '1')},
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        stderr = proc.stderr.decode('utf-8', errors='replace').strip()
        if proc.returncode:
            raise RuntimeError(f'Tesseract failed (exit {proc.returncode}): {stderr}')
        txt_path, tsv_path = output.with_suffix('.txt'), output.with_suffix('.tsv')
        missing = [p.name for p in (txt_path, tsv_path) if not p.is_file()]
        if missing:
            raise RuntimeError(f'Tesseract did not generate {missing}; language={lang}, '
                               f'tessdata={tessdata}, psm={psm}; stderr={stderr}')
        raw = txt_path.read_text(encoding='utf-8').strip()
        tsv = tsv_path.read_text(encoding='utf-8')
    weights = []
    for row in csv.DictReader(io.StringIO(tsv), delimiter='\t', quoting=csv.QUOTE_NONE):
        text = (row.get('text') or '').strip()
        try:
            score = int(float(row['conf']))
        except (ValueError, TypeError, KeyError):
            continue
        if score >= 0 and text:
            weights.append((score, len(text)))
    confidence = sum(c*n for c,n in weights)/sum(n for _,n in weights) if weights else None
    return raw, confidence


def variants(crop):
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    if not cv2.countNonZero(mask):
        return {}
    x,y,w,h = cv2.boundingRect(mask)
    tight = gray[y:y+h,x:x+w]
    def border(img):
        return cv2.copyMakeBorder(img,20,20,20,20,cv2.BORDER_CONSTANT,value=255)
    return {'original':gray, 'otsu':preprocess(crop), 'gray_tight':border(tight),
            'gray_2x':border(cv2.resize(tight,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))}


def can_stop(attempts, threshold=90):
    return (len(attempts) == 2 and all(a['format_valid'] and a['confidence'] is not None
            and a['confidence'] >= threshold for a in attempts)
            and attempts[0]['value'] == attempts[1]['value']
            and (attempts[0]['variant'],attempts[0]['psm']) != (attempts[1]['variant'],attempts[1]['psm']))


def recognize_field(crop, language, field, profile, best_dir=None):
    imgs = variants(crop)
    if not imgs:
        return None, []
    numeric = field == 'tax_id'
    lang = 'eng' if numeric else language
    model = best_dir if profile == 'adaptive_best' and lang == 'ara' else None
    full = [(v,p) for v in imgs for p in ((7,8,13) if numeric else (7,13))]
    # Escalate fields associated with development errors.
    quick = profile != 'single_pass' and not (language == 'ara' and field in ('tax_id','address'))
    first = [('original',7), ('gray_2x',8 if numeric else 7)] if quick else []
    order = first + [pair for pair in full if pair not in first]
    attempts = []
    for variant,psm in order:
        raw, confidence = recognize_once(imgs[variant],lang,psm,numeric,model)
        value = normalize(raw) or None
        attempts.append({'variant':variant,'psm':psm,'raw_text':raw,'value':value,
                         'confidence':confidence,'format_valid':bool(value and (not numeric or re.fullmatch(r'[0-9]{7}',value))),
                         'selected':False,'model':'best_ara' if model else lang})
        if quick and len(attempts)==2 and can_stop(attempts):
            break
    attempts.sort(key=lambda a:full.index((a['variant'],a['psm'])))
    winner = select_candidate(attempts)
    if winner is None:
        return None, attempts
    winner['selected'] = True
    return winner['value'], attempts


def infer_next(path, language, profile='adaptive', best_dir=None, verify_models=True):
    if profile not in PROFILES:
        raise ValueError('Unknown profile')
    if profile == 'adaptive_best' and (best_dir is None or not (Path(best_dir)/'ara.traineddata').is_file()):
        raise ValueError('adaptive_best requires --best-dir containing ara.traineddata')
    path = Path(path)
    metadata = inspect_input(path,language)
    if verify_models:
        check_languages(language)
    started = time.perf_counter()
    image = cv2.imdecode(np.frombuffer(path.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Unreadable image')
    image = cv2.resize(image,(1200,800))
    values, attempts = {}, {}
    for i,field in enumerate(FIELDS):
        y=205+180*i
        values[field], attempts[field] = recognize_field(image[y-15:y+100,65:1135],language,field,profile,best_dir)
    quality = quality_decision(values,attempts,'optimized')
    early = [field for field in FIELDS if 0 < len(attempts[field]) < (12 if field=='tax_id' else 8)]
    if early:
        quality['warnings'].append('Adaptive early stop: untested alternatives; review recommended')
        quality['status']='review_required'
    return {'schema_version':'1.1','source':{'file':path.name,'language':language,**metadata},
            'mode':profile,'extracted':values,'quality':quality,'attempts':attempts,
            'ocr_calls':sum(map(len,attempts.values())), 'early_stopped_fields':early,
            'latency_seconds':round(time.perf_counter()-started,4)}
