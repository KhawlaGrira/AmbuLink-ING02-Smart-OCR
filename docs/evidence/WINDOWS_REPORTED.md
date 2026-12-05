# Windows development measurements (reported terminal logs)

These values were transcribed from the user's actual Windows terminal output, not produced by the consolidated archive. The original Windows PNG/JPEG files and complete prediction reports were not supplied as files; the attached screenshots are not the original image bytes. Preserve your local originals and rerun to obtain matching evidence. The Linux files in `../reference_linux/` are separate and must never be represented as Windows results.

Environment: Windows 10, Python 3.12.10, Tesseract 5.5.3.20260724, Pillow 12.3.0, pytesseract 0.3.13, OpenCV 4.13.0, NumPy 2.3.5, pytest 9.0.2. Later comparisons used `OMP_THREAD_LIMIT=1`.

## Two development forms

| Mode | Fields | Accuracy | CER | Mean latency (s) in latest complete comparison |
|---|---:|---:|---:|---:|
| baseline | 4/6 | 66.67% | 2.30% | not measured in that comparison |
| processed | 4/6 | 66.67% | 2.30% | not measured in that comparison |
| optimized V1 | 4/6 | 66.67% | 2.30% | not measured |
| optimized V2 | 5/6 | 83.33% | 1.15% | 11.1495 |
| single_pass | 5/6 | 83.33% | 1.15% | 7.9386 |
| adaptive | 5/6 | 83.33% | 1.15% | 2.9559 |

Confirmed after consensus tie-break: Arabic tax ID `7654321`, previously `1654321`. The Arabic address remains `شارع الياسمين» تونس` instead of `شارع الياسمين، تونس`. French 3/3; Arabic 2/3. 1 character error out of 87 normalized reference characters. Both development documents were routed to manual review in the final comparison.

## Four additional forms, clean + degraded pairs (8 images)

First benchmark:

| Mode | Fields | Accuracy | CER | Mean OCR latency (s) |
|---|---:|---:|---:|---:|
| baseline | 18/24 | 75.00% | 10.86% | 0.7823 |
| processed | 19/24 | 79.17% | 1.71% | 0.7260 |
| optimized | 20/24 | 83.33% | 1.43% | 11.3082 |

Later comparison on the same images (separate timing run):

| Mode | Fields | Accuracy | CER | Mean OCR latency (s) |
|---|---:|---:|---:|---:|
| optimized | 20/24 | 83.33% | 1.43% | 10.9922 |
| single_pass | 20/24 | 83.33% | 1.43% | 6.6378 |
| adaptive | 20/24 | 83.33% | 1.43% | 3.6016 |

Adaptive latency reduction vs optimized in the same comparison: 67.24% (3.05x speedup). Development reduction: 73.49% (3.77x speedup).

Original optimized benchmark breakdown: French 12/12, Arabic 8/12, clean 10/12, degraded 10/12, company names 8/8, tax IDs 8/8, addresses 4/8. All eight images routed to review; no automatic acceptance. No claim of calibrated safety or production reliability.

## Tests and model experiment

Windows tests: 5, 13, 17, 25 and finally 36/36 passed in successive versions; last confirmed 36 passed in 3.64 s. The alternate model `ara.traineddata` downloaded (12,603,724 bytes), Tesseract listed `ara`, but adaptive_best crashed because the isolated model directory lacked output-format configs. The subsequent explicit TXT/TSV output-flag fix is in the consolidated code. The alternative model's accuracy and final Windows test results have not yet been reported. Do not invent them.
