# Additional synthetic evaluation

Four new fictional forms, each with a clean and paired degraded image. Same fixed layout as development data.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| baseline | 20/24 (83.33%) | 1.14% | 0.2377 |
| processed | 20/24 (83.33%) | 1.14% | 0.2129 |

## baseline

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

## processed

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
