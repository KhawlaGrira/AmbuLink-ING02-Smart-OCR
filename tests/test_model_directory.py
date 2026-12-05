"""Regression: isolated tessdata folders do not contain output config files."""
import re
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pytest
import pytesseract
from ocr_next import recognize_once


def test_isolated_tessdata_produces_txt_and_tsv(tmp_path):
    cmd = pytesseract.pytesseract.tesseract_cmd
    proc = subprocess.run([cmd, '--list-langs'], capture_output=True, check=True)
    listing = (proc.stdout + proc.stderr).decode('utf-8', errors='replace')
    match = re.search(r'in "([^"]+)"', listing)
    if not match:
        pytest.skip('Cannot locate installed tessdata directory from --list-langs')
    source = Path(match.group(1)) / 'eng.traineddata'
    if not source.is_file():
        pytest.skip('Installed English model not found')
    isolated = tmp_path / 'model only'
    isolated.mkdir()
    shutil.copyfile(source, isolated / 'eng.traineddata')
    image = np.full((100, 350), 255, np.uint8)
    cv2.putText(image, '0123456', (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 1.4, 0, 2)
    raw, confidence = recognize_once(image, 'eng', 7, True, isolated)
    assert raw == '0123456'
    assert confidence is not None


def test_missing_output_reports_engine_error(monkeypatch):
    def no_output(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0, b'', b'missing config')
    monkeypatch.setattr('ocr_next.subprocess.run', no_output)
    with pytest.raises(RuntimeError, match='did not generate.*missing config'):
        recognize_once(np.full((10, 10), 255, np.uint8), 'eng', 7)
