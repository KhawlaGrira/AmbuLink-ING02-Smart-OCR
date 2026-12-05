# OCR efficiency experiments

Add `ocr_next.py`, `optimize.py` and `tests/test_next.py` to the existing project. Do not replace `ocr.py`, `engineering.py`, `main.py` or the original images. No additional Python dependency is required. The existing engine remains the regression reference.

## Windows CMD

Run from the directory containing `main.py`, with the existing virtual environment active:

```cmd
set OMP_THREAD_LIMIT=1
python -m pytest -q
python optimize.py --dataset data --development --output optimization_dev --modes optimized single_pass adaptive
python optimize.py --output optimization_results --modes optimized single_pass adaptive
```

The benchmark reuses `validation_results/documents` and its original manifest and ground truth, rather than regenerating files. Each report contains hashes of the input images. The new profiles never use the ground truth for prediction. `single_pass` preserves all 28 configurations, producing text and TSV in one Tesseract process instead of two. `adaptive` uses two initial configurations and escalates on disagreement, low confidence or invalid format; Arabic tax IDs and addresses always use full search. Early stopping is not a calibrated acceptance criterion; those documents are routed to review.

## Optional alternative Arabic model

The official `tessdata_best` Arabic model is a separate experiment, not a guaranteed improvement. Keep your current Tesseract model installed. From CMD:

```cmd
mkdir models\tessdata_best
curl.exe -L --fail --output models\tessdata_best\ara.traineddata https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/ara.traineddata
python optimize.py --dataset data --development --output optimization_best_dev --modes adaptive adaptive_best --best-dir models/tessdata_best
python optimize.py --output optimization_best_benchmark --modes adaptive adaptive_best --best-dir models/tessdata_best
```

Do not continue if the download fails. The model is only used for Arabic text; English numeric and French models are unchanged. The model hash is recorded in the report. The official model was not downloadable in the Linux environment used to prepare this patch, so this profile has not been validated with that file. Do not commit the downloaded model; document the source and checksum instead.

## Reference Linux measurements

Same previously generated eight benchmark images, same Tesseract 5.5.0 and OMP_THREAD_LIMIT=1. Earlier optimized reference: 20/24, CER 1.14%, mean 4.8029 s. Single-pass: 20/24, CER 1.14%, mean 2.3388 s. Adaptive: 20/24, CER 1.14%, mean 1.1933 s. All extracted values and all raw candidates/confidences matched the previous exhaustive engine for single-pass on these images. Mean calls per image: old optimized 56, single-pass 28, adaptive 15.5. On two locally regenerated development images, both new profiles obtained 6/6; these are not the original Windows images. The 20 available previous tests and 11 new cases passed locally (31 total); the five original Windows-only tests were not available locally. Expected combined Windows count: 36.

## Selection rule

Compare strict exact match, CER, field-level results (particularly tax IDs and Arabic addresses), and measured latency. Prefer a faster mode only if extraction does not regress; compare review outcomes and maintain a conservative policy. The reused benchmark is no longer an independent holdout for selecting the next profile; reserve fresh synthetic examples for subsequent evaluation. Do not edit expected values or replace incorrectly recognized punctuation with hardcoded corrections. Do not claim production reliability from these results.
