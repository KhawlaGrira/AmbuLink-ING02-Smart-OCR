# AmbuLink ING-02 — Intelligent Bilingual OCR Onboarding

Final-year AI engineering internship assessment · 2026–2027  
French / Arabic · local CPU inference · structured JSON · auditable evaluation

**Purpose.** Extract a fictional company's name, tax identifier and address from two synthetic company-form images. Return structured JSON, measure extraction accuracy, and explain errors and engineering trade-offs. No real personal data, API key, GPU or LLM is needed.

> The recommended default is `adaptive`: it preserves the aggregate accuracy and CER of exhaustive OCR on the Windows development and comparison datasets while reducing latency. This is a fixed-template prototype, not a production-ready tax or identity verification service. `adaptive_best` is an optional experimental profile: it reduced benchmark CER but did not improve field-level accuracy and was slower than `adaptive`.

## Sample inputs

| French | Arabic |
|---|---|
| ![French fictional form](data/company_fr.png) | ![Arabic fictional form](data/company_ar.png) |

For the final Windows run, the primary forms were regenerated with the supplied generator after copying the original data, and the eight benchmark images were copied from the earlier Windows experiment. The archived [Linux reference results](docs/reference_linux/optimization_dev/summary.md) use separately generated images; font and model differences can affect OCR. The historical [Windows measurements](docs/evidence/WINDOWS_REPORTED.md) are retained for provenance; the final consolidated Windows measurements appear below.

## Architecture

```mermaid
flowchart TD
    A[Input PNG or JPEG and known language] --> B[Integrity and dimensions checks]
    B --> C[Fixed ROIs for name, tax ID, address]
    C --> D[Grayscale, Otsu, tight crop, bicubic 2x]
    D --> E[Single-process Tesseract LSTM: TXT and TSV]
    E --> F{Adaptive agreement and confidence}
    F -->|Early stop if eligible| G[Candidate ranking]
    F -->|Otherwise| H[Remaining OCR configurations]
    H --> G
    G --> I[Normalized JSON and raw candidate trace]
    I --> J[Quality checks and human review]
    I --> K[Offline metrics]
    L[Separate reference labels] --> K
```

### Design decisions

- **Known layout:** images are resized to 1200 × 800; three predefined regions isolate values. This does not detect arbitrary layouts or auto-detect languages.
- **Bilingual rendering:** Pillow RAQM handles Arabic shaping and right-to-left text. Latin digits remain left-to-right.
- **Recognition:** `fra` or `ara` for text; `eng` with digit whitelist for the seven-digit fictional identifier. Tax IDs are strings so leading zeros are retained. The format is simplified, not a real Tunisian fiscal-ID validation rule.
- **Normalization:** NFKC, removal of format-control characters, Unicode decimal digit conversion, whitespace normalization, Arabic-comma to Latin-comma equivalence. No guessed replacements for OCR mistakes.
- **Ranking:** non-empty candidates, valid format, confidence, then consensus tie-breaking. The score is not a calibrated probability; correlated variants are not independent votes.
- **Efficiency:** one Tesseract process generates both logical-order TXT and TSV. The adaptive mode can stop after two agreeing, high-confidence (≥90) configurations on eligible fields; Arabic addresses and tax IDs receive exhaustive search because of development failures. Early stopping is not an automatic approval.
- **Human review:** missing/invalid fields, low confidence, disagreements, or untested alternatives trigger review. All documents in the reported optimized Windows benchmark were routed to review. No evidence supports automatic acceptance reliability.
- **Ground truth isolation:** reference labels are used for evaluation, never to select OCR candidates.


## Repository layout

```text
AmbuLink-ING02-Smart-OCR/
├── data/                         # Synthetic French and Arabic company forms
├── docs/                         # Technical documentation and archived evidence
├── holdout_windows/              # Additional reserved evaluation
├── optimization_dev/             # Development dataset comparison
├── optimization_results/         # OCR performance benchmark
├── optimization_best_dev/        # Alternative Arabic model comparison
├── optimization_best_benchmark/  # Alternative model benchmark
├── outputs/                      # Extracted JSON and inference reports
├── tests/                        # Automated software tests
├── validation_results/
│   └── documents/                # Frozen synthetic benchmark dataset
├── benchmark.py                  # Benchmark generation and evaluation
├── engineering.py                # Input validation and quality control
├── generate_documents.py         # Bilingual synthetic document generation
├── holdout.py                    # Additional evaluation dataset
├── main.py                       # Primary OCR evaluation and metrics
├── ocr.py                        # Baseline and exhaustive OCR engine
├── ocr_next.py                   # Single-pass and adaptive OCR engine
├── optimize.py                   # Comparative performance evaluation
├── run_ocr.py                    # Independent inference CLI
├── pytest.ini                    # Test configuration
├── requirements.txt              # Python dependencies
├── .gitignore                    # Repository exclusion rules
└── README.md                     # Project documentation
```

## Installation (Windows CMD)

Use Python 3.12 and Tesseract 5 with `eng`, `fra`, `ara` installed. Tesseract is a separate executable, not installed by pip. See the [Tesseract Windows installer project](https://github.com/UB-Mannheim/tesseract/wiki). Python dependencies are pinned in `requirements.txt` (Pillow 12.3.0, pytesseract 0.3.13, OpenCV 4.13.0.92, NumPy 2.3.5, pytest 9.0.2).

Run commands from the repository root containing `ocr.py` and `requirements.txt`.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
chcp 65001
set PYTHONUTF8=1
set OMP_THREAD_LIMIT=1
tesseract --list-langs
python -c "from PIL import features; print(features.check('raqm'))"
python -m pytest -q
```

If the parent directory already has your virtual environment, use `..\.venv\Scripts\activate.bat` instead of creating another. For regeneration, RAQM must return `True`; compatible font paths are in `generate_documents.py`. No font files are redistributed. On Linux, install Tesseract, French/Arabic/English language data and compatible Arabic fonts through your distribution, then activate a Python virtual environment with `source .venv/bin/activate` and set `export OMP_THREAD_LIMIT=1`.

## Run a single document (no ground truth needed)

```cmd
python run_ocr.py data/company_fr.png --language fra --mode adaptive --output outputs/inference_fr.json
python run_ocr.py data/company_ar.png --language ara --mode adaptive --output outputs/inference_ar.json
```

Output contains `extracted` (three fields), source SHA-256, `quality`, candidate attempts, OCR calls, elapsed OCR time and software environment. The values in `extracted` are the requested JSON payload. The final Windows deliverables are `outputs/company_fr_final.json` and `outputs/company_ar_final.json`. The CLI checks image integrity, layout aspect ratio, dimensions and models. Example from the final Windows run (not silently corrected):

```json
{
  "company_name": "شركة الأفق للنقل",
  "tax_id": "7654321",
  "address": "شارع الياسمين» تونس"
}
```

## Reproduce evaluation

```cmd
python main.py
python optimize.py --dataset data --development --output optimization_dev --modes optimized single_pass adaptive
python optimize.py --output optimization_results --modes baseline processed optimized single_pass adaptive
```

`main.py` writes individual JSON files and `evaluation.json` plus `diagnostics.json`. `optimize.py` writes detailed predictions, `report.json` (including input hashes and metrics) and `summary.md`. Use a unique output directory to preserve previous results. The bundled benchmark is already generated. To regenerate it intentionally, use `python benchmark.py --output another_benchmark`; regenerating images can change the experiment. To regenerate the primary forms, run `python generate_documents.py` (overwrites `data/`; not recommended for like-for-like comparisons).

### Optional alternate Arabic model

The model-directory fix explicitly sets `tessedit_create_txt=1` and `tessedit_create_tsv=1`; it does not rely on an isolated directory containing the `txt` and `tsv` config files. The model binary is not bundled. If already downloaded, copy it to `models/tessdata_best/ara.traineddata`; otherwise:

```cmd
mkdir models\tessdata_best
curl.exe -L --fail --output models\tessdata_best\ara.traineddata https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/ara.traineddata
tesseract --tessdata-dir models\tessdata_best --list-langs
python optimize.py --dataset data --development --output optimization_best_dev --modes adaptive adaptive_best --best-dir models/tessdata_best
python optimize.py --output optimization_best_benchmark --modes adaptive adaptive_best --best-dir models/tessdata_best
```

Do not replace the installed Arabic model. `adaptive_best` uses the alternative for Arabic text, not for the numeric field. Adopt it only if measured improvements justify the latency and there are no unacceptable regressions. The corrected code was successfully exercised with the downloaded alternative model under Windows. The earlier missing-TSV failure is resolved.


### Fresh evaluation after choosing a profile

The recommended profile is `adaptive`, selected on the basis of the development and benchmark experiments.

To reproduce the additional synthetic evaluation, use a new, previously unused output directory:

```cmd
python holdout.py --mode adaptive --output holdout_new
```

Alternatively, if the experimental Arabic model was selected before observing the evaluation results:

```cmd
python holdout.py --mode adaptive_best --best-dir models/tessdata_best --output holdout_new
```

Run only one of these commands for a reserved evaluation. Use a different output directory for each subsequent run.

The generator intentionally refuses to overwrite existing holdout documents, preserving experimental evidence and reproducibility.

The original Windows evaluation is available in [holdout_windows/summary.md](holdout_windows/summary.md).

To compare another profile on the existing evaluation images:

```cmd
python optimize.py --dataset holdout_windows/documents --output holdout_exploratory --modes adaptive_best --best-dir models/tessdata_best
```

Such a comparison must be treated as exploratory rather than as an independent holdout evaluation.

The evaluation includes four additional synthetic company forms, each with clean and degraded variants, using the same fixed layout.

The cases were previously evaluated in the Linux reference environment. Therefore, the Windows evaluation should not be considered a universally blind test or evidence of production-level reliability.

## Evaluation metrics

- Normalized field exact match = correctly matched fields / all reference fields × 100.
- Character error rate (CER) = total Levenshtein edit distance / total normalized reference characters × 100. It measures substitutions, deletions and insertions, not the number of incorrect fields.
- Mean/median/max OCR latency measures processing, not all UI/setup overhead. Compare same images, hardware, models and thread limits.
- Report field/language/condition breakdown, review rate and accepted documents with errors. Zero false acceptances is not informative when no documents were accepted.

## Results — final consolidated Windows experiments

Environment: Windows 10, Python 3.12.10, Tesseract 5.5.3.20260724, pinned Python dependencies, `OMP_THREAD_LIMIT=1`. All 42 automated tests passed in 13.12 seconds. Measurements below are from the final Windows terminal log, 5 December 2026. The included historical Linux reports and earlier Windows summaries are separate experiments.

### Primary forms (development data)

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| baseline / processed | 4/6 (66.67%) | 2.30% | — |
| optimized | 5/6 (83.33%) | 1.15% | 10.8505 |
| single_pass | 5/6 (83.33%) | 1.15% | 5.2643 |
| adaptive | 5/6 (83.33%) | 1.15% | 2.6128 |

Adaptive reduced mean OCR latency by **75.92%** versus optimized in this run, with equal aggregate exact-match accuracy and CER. The French form was fully correct; the Arabic form had one punctuation substitution. Both documents required review. The six-field score is a development result, not an independent validation estimate.

### Additional benchmark (four distinct forms, eight paired images)

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| baseline | 18/24 (75.00%) | 10.86% | 0.7048 |
| processed | 19/24 (79.17%) | 1.71% | 0.5029 |
| optimized | 20/24 (83.33%) | 1.43% | 9.2518 |
| single_pass | 20/24 (83.33%) | 1.43% | 5.2180 |
| adaptive | 20/24 (83.33%) | 1.43% | 3.4766 |

Adaptive improved normalized field accuracy by 8.33 percentage points versus baseline, and reduced latency by **62.42% (2.66× speedup)** versus optimized, while retaining the same aggregate accuracy and CER. Processed remains faster but less accurate on this sample. Equal aggregate metrics do not establish identical individual predictions.

### Alternative Arabic model (separate paired comparison)

| Dataset | Mode | Exact match | CER | Mean OCR latency (s) |
|---|---|---:|---:|---:|
| Primary | adaptive | 5/6 (83.33%) | 1.15% | 3.2494 |
| Primary | adaptive_best | 5/6 (83.33%) | 1.15% | 4.1578 |
| Benchmark | adaptive | 20/24 (83.33%) | 1.43% | 3.3118 |
| Benchmark | adaptive_best | 20/24 (83.33%) | 1.14% | 4.0994 |

The alternative model reduces benchmark CER by 0.29 percentage points (about 20% relative, using rounded metrics), but increases latency by about 24% and does not improve exact field accuracy. It remains optional. **Adaptive is the recommended default**, selected for the balance between complete field extraction and computational cost, not because it is the fastest of all profiles.

### Additional holdout (preselected Adaptive profile)

| Metric | Benchmark | Holdout |
|---|---:|---:|
| Exact match | 20/24 (83.33%) | 19/24 (79.17%) |
| CER | 1.43% | 1.39% |
| Mean OCR latency (s) | 3.4766 | 3.8984 |
| French fields | 12/12 | 12/12 |
| Arabic fields | 8/12 | 7/12 |
| Clean images | 10/12 | 10/12 |
| Degraded images | 10/12 | 9/12 |
| Company names | 8/8 | 7/8 |
| Tax IDs | 8/8 | 8/8 |
| Addresses | 4/8 | 4/8 |
| Accepted by checks | 0/8 | 0/8 |
| Review required | 8/8 | 8/8 |

The holdout uses four additional fictional forms and their degraded variants, with the same fixed layout. Adaptive Best was not evaluated on this holdout. The cases were previously run in the Linux reference environment, so this is a reserved Windows evaluation rather than a universally blind test. The lack of accepted documents means automatic acceptance reliability cannot be inferred. No claim of production readiness is made.

### Local evidence files

After running the commands above, inspect `outputs/evaluation.json`, `outputs/company_fr_final.json`, `outputs/company_ar_final.json`, `optimization_dev/summary.md`, `optimization_results/summary.md`, `optimization_best_dev/summary.md`, `optimization_best_benchmark/summary.md` and `holdout_windows/summary.md`. Detailed predictions and input/model hashes are in the corresponding reports. Preserve these files when submitting the repository. Historical results are retained separately in [the original Windows log summary](docs/evidence/WINDOWS_REPORTED.md).

## Bundled Linux verification (separate regenerated dataset)

| Dataset | Mode | Fields | CER | Mean OCR latency (s) |
|---|---|---:|---:|---:|
| Primary | adaptive | 6/6 | 0.00% | 1.3767 |
| Primary | single_pass | 6/6 | 0.00% | 2.2835 |
| Additional benchmark | baseline | 20/24 | 1.14% | 0.2377 |
| Additional benchmark | processed | 20/24 | 1.14% | 0.2129 |
| Additional benchmark | adaptive | 20/24 | 1.14% | 1.1362 |
| Additional holdout | adaptive | 19/24 | 1.39% | 1.1194 |

[Primary report](docs/reference_linux/optimization_dev/report.json) · [Benchmark report](docs/reference_linux/optimization_results/report.json) · [Holdout report](docs/reference_linux/holdout_results/report.json) · [Test log](docs/evidence/linux_tests.txt).

The holdout had 12/12 French fields, 7/12 Arabic fields, 8/8 identifiers, 7/8 names and 4/8 addresses; all eight images required review. This is evidence of limitations, not a reason to alter the labels. The Linux primary result of 100% is only six normalized fields on regenerated images, not a Windows result or a general guarantee.

## Tests and reproducibility

Run `python -m pytest -q` from this directory. The consolidated suite covers normalization, format checks, edit distance, confidence selection, consensus, changed identifiers, invalid inputs, adaptive stopping, isolated tessdata, CLI safety and dataset separation. The first five test scenarios were reconstructed from the original guide; the other existing test files are retained from the patches. The consolidated suite passed 42/42 tests under Windows (13.12 seconds) and 42/42 under Linux (see the archived test log). Test success verifies the implemented checks; it is not equivalent to perfect OCR accuracy.

## Limitations & future work

- Arabic punctuation and some names still fail. Exact match is intentionally strict after defined normalization. Do not replace `»` with `،` merely because it matches the reference.
- The sample is small; clean/degraded images are paired and all forms share the same layout. No claim of production robustness or general document understanding.
- Human review remains essential. Confidence and stopping thresholds are heuristics, not calibrated uncertainty. A representative labeled corpus, risk/coverage analysis and layout detection are required before production.
- `adaptive_best` was evaluated on the Windows development and comparison datasets, not on the holdout. Optional model files are not committed; the model hash is recorded in the corresponding comparison report.
- Different fonts, OS versions and traineddata can affect accuracy and speed. Keep original images frozen and compare on the same data.

