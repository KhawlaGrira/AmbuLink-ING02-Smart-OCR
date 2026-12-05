# Additional synthetic evaluation

Previously evaluated synthetic benchmark images, reused for comparison; not a fresh holdout.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| adaptive | 20/24 (83.33%) | 1.43% | 3.3118 |
| adaptive_best | 20/24 (83.33%) | 1.14% | 4.0994 |

## adaptive

| Subset | Exact match |
|---|---:|
| fra | 12/12 (100.0%) |
| ara | 8/12 (66.67%) |
| clean | 10/12 (83.33%) |
| stress | 10/12 (83.33%) |
| company_name | 8/8 (100.0%) |
| tax_id | 8/8 (100.0%) |
| address | 4/8 (50.0%) |

Accepted by checks: 0; review required: 8; accepted documents with errors: 0.

## adaptive_best

| Subset | Exact match |
|---|---:|
| fra | 12/12 (100.0%) |
| ara | 8/12 (66.67%) |
| clean | 10/12 (83.33%) |
| stress | 10/12 (83.33%) |
| company_name | 8/8 (100.0%) |
| tax_id | 8/8 (100.0%) |
| address | 4/8 (50.0%) |

Accepted by checks: 0; review required: 8; accepted documents with errors: 0.

Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.
