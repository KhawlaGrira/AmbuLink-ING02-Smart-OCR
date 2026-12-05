# Additional synthetic evaluation

New synthetic forms reserved for a preselected profile. Paired images and fixed layout; not a production test.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| adaptive | 19/24 (79.17%) | 1.39% | 3.8984 |

## adaptive

| Subset | Exact match |
|---|---:|
| fra | 12/12 (100.0%) |
| ara | 7/12 (58.33%) |
| clean | 10/12 (83.33%) |
| stress | 9/12 (75.0%) |
| company_name | 7/8 (87.5%) |
| tax_id | 8/8 (100.0%) |
| address | 4/8 (50.0%) |

Accepted by checks: 0; review required: 8; accepted documents with errors: 0.

Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.
