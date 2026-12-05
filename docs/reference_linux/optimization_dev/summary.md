# Additional synthetic evaluation

Development documents; not independent validation.

| Mode | Exact match | CER | Mean OCR latency (s) |
|---|---:|---:|---:|
| adaptive | 6/6 (100.0%) | 0.0% | 1.3767 |
| single_pass | 6/6 (100.0%) | 0.0% | 2.2835 |

## adaptive

| Subset | Exact match |
|---|---:|
| fra | 3/3 (100.0%) |
| ara | 3/3 (100.0%) |
| clean | 6/6 (100.0%) |
| company_name | 2/2 (100.0%) |
| tax_id | 2/2 (100.0%) |
| address | 2/2 (100.0%) |

Accepted by checks: 0; review required: 2; accepted documents with errors: 0.

## single_pass

| Subset | Exact match |
|---|---:|
| fra | 3/3 (100.0%) |
| ara | 3/3 (100.0%) |
| clean | 6/6 (100.0%) |
| company_name | 2/2 (100.0%) |
| tax_id | 2/2 (100.0%) |
| address | 2/2 (100.0%) |

Accepted by checks: 0; review required: 2; accepted documents with errors: 0.

Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.
