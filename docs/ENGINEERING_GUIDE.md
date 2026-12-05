# Engineering upgrade — integration guide

This is an additive extension for the current consensus-based OCR pipeline. Copy `engineering.py`, `benchmark.py` and `tests/test_engineering.py` into the existing repository. Keep `ocr.py`, `main.py`, `generate_documents.py`, original images, outputs and all existing tests. No additional Python dependencies are required.

## Windows CMD (active virtual environment, project directory)

```cmd
python -m pytest -q
python main.py
python engineering.py data/company_fr.png --language fra --output outputs/inference_fr.json
python engineering.py data/company_ar.png --language ara --output outputs/inference_ar.json
set OMP_THREAD_LIMIT=1
python benchmark.py
```

If the previous 17 tests remain unchanged, 25 tests should be collected. The inference command takes an image and language without requiring ground truth. It emits raw candidates, selected values, input fingerprint, confidence, warnings and a conservative quality decision. `accepted_by_checks` means checks passed, not that a document is legally valid or the OCR is necessarily correct. The template and language are known; layout detection and administrative verification are out of scope.

## Additional evaluation

`validation_results/` contains 4 new fictional forms and their 4 paired degraded images, manifest, ground truth, per-mode predictions, report.json and summary.md. This is a small same-layout validation set, not a representative production test. Do not tune using this set and then present it as unseen data. Baseline and processed modes lack a confidence gate, so their review rates are not directly comparable to optimized mode. The latency is the OCR extraction duration, not total user-perceived end-to-end latency. Tesseract confidence is not a calibrated probability.

Keep the original two required forms as the primary assessment. Report the additional benchmark separately. Record the actual Windows results rather than copying the Linux reference. No values or predictions should be edited to increase accuracy.

To compare faster and slower inference modes on the original forms, add `--mode baseline`, `--mode processed`, or `--mode optimized` to the inference command. Baseline/processed always require review in this interface, because confidence and consensus are not computed.

## Known limitations

- Fixed layout; an image matching the aspect ratio can still have an unsupported layout.
- Language must be specified; no automatic detection.
- Seven-digit synthetic tax IDs are not full Tunisian tax identifiers.
- The optimized pipeline performs many Tesseract calls; it does not guarantee better accuracy or lower latency. Its extra value is auditability and candidate disagreement detection.
- Arabic punctuation errors remain. Never silently replace incorrect punctuation to inflate exact match accuracy.
- OpenCV path handling inherits the existing implementation; paths with non-ASCII characters may fail on some Windows installations.
- No real company data is used.
