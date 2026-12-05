# Additional synthetic evaluation

Development documents; not independent validation.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| optimized | 5/6 (83.33%) | 1.15% | 10.8505 |
| single_pass | 5/6 (83.33%) | 1.15% | 5.2643 |
| adaptive | 5/6 (83.33%) | 1.15% | 2.6128 |

## optimized

| Subset | Exact match |
|---|---:|
| fra | 3/3 (100.0%) |
| ara | 2/3 (66.67%) |
| clean | 5/6 (83.33%) |
| company_name | 2/2 (100.0%) |
| tax_id | 2/2 (100.0%) |
| address | 1/2 (50.0%) |

Accepted by checks: 0; review required: 2; accepted documents with errors: 0.

## single_pass

| Subset | Exact match |
|---|---:|
| fra | 3/3 (100.0%) |
| ara | 2/3 (66.67%) |
| clean | 5/6 (83.33%) |
| company_name | 2/2 (100.0%) |
| tax_id | 2/2 (100.0%) |
| address | 1/2 (50.0%) |

Accepted by checks: 0; review required: 2; accepted documents with errors: 0.

## adaptive

| Subset | Exact match |
|---|---:|
| fra | 3/3 (100.0%) |
| ara | 2/3 (66.67%) |
| clean | 5/6 (83.33%) |
| company_name | 2/2 (100.0%) |
| tax_id | 2/2 (100.0%) |
| address | 1/2 (50.0%) |

Accepted by checks: 0; review required: 2; accepted documents with errors: 0.

Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.
