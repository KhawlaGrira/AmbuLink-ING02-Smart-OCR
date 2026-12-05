# Additional synthetic evaluation

Previously evaluated synthetic benchmark images, reused for comparison; not a fresh holdout.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| baseline | 18/24 (75.0%) | 10.86% | 0.7048 |
| processed | 19/24 (79.17%) | 1.71% | 0.5029 |
| optimized | 20/24 (83.33%) | 1.43% | 9.2518 |
| single_pass | 20/24 (83.33%) | 1.43% | 5.218 |
| adaptive | 20/24 (83.33%) | 1.43% | 3.4766 |

## baseline

| Subset | Exact match |
|---|---:|
| fra | 12/12 (100.0%) |
| ara | 6/12 (50.0%) |
| clean | 9/12 (75.0%) |
| stress | 9/12 (75.0%) |
| company_name | 6/8 (75.0%) |
| tax_id | 8/8 (100.0%) |
| address | 4/8 (50.0%) |

Accepted by checks: 0; review required: 8; accepted documents with errors: 0.

## processed

| Subset | Exact match |
|---|---:|
| fra | 12/12 (100.0%) |
| ara | 7/12 (58.33%) |
| clean | 9/12 (75.0%) |
| stress | 10/12 (83.33%) |
| company_name | 7/8 (87.5%) |
| tax_id | 8/8 (100.0%) |
| address | 4/8 (50.0%) |

Accepted by checks: 0; review required: 8; accepted documents with errors: 0.

## optimized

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

## single_pass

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

Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.
