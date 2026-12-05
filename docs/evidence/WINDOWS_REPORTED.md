
# Historical Windows Development Measurements

> **Historical experimental evidence — December 2026**
>
> This document preserves measurements collected during the
> incremental development and optimization of the AmbuLink
> ING-02 OCR pipeline.
>
> These results predate the final consolidated implementation
> and are retained for experimental traceability.
>
> For the latest verified Windows results, including the
> 42 automated tests, the alternative Arabic model evaluation,
> and the additional holdout, please refer to the
> [main project README](../../README.md).

The experiments below were conducted during earlier development
iterations. Their accuracy and latency measurements should be
interpreted within their original experimental configurations.

The archived Linux results in `../reference_linux/` represent
separate experiments performed on regenerated synthetic documents
and must not be confused with Windows measurements.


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


## Historical Tests and Model Experiment

During the incremental development of the OCR pipeline,
the automated test suite progressed through 5, 13, 17,
25 and 36 successful tests.

The initial alternative Arabic model experiment encountered
an output-generation issue because the isolated tessdata
directory did not contain the required output-format
configuration files.

This issue was subsequently resolved through explicit
Tesseract TXT and TSV output flags.

## Final Consolidated Validation

The consolidated implementation was successfully evaluated
under Windows on December 5, 2026.

| Metric | Final result |
|---|---:|
| Automated tests | 42/42 passed |
| Test execution time | 13.12 s |
| Primary forms exact match | 83.33% (5/6) |
| Primary forms CER | 1.15% |
| Adaptive benchmark exact match | 83.33% (20/24) |
| Adaptive benchmark CER | 1.43% |
| Adaptive benchmark mean latency | 3.4766 s |
| Latency reduction vs. exhaustive OCR | 62.42% |
| Adaptive Best benchmark exact match | 83.33% (20/24) |
| Adaptive Best benchmark CER | 1.14% |
| Adaptive holdout exact match | 79.17% (19/24) |
| Adaptive holdout CER | 1.39% |

The `adaptive` profile was selected as the recommended default
because it provides a balanced trade-off between field-level
accuracy and computational efficiency.

The alternative Arabic model remains an optional experimental
profile. It reduced benchmark CER but did not improve exact
field-level accuracy.

All evaluated benchmark and holdout documents required human
review. Automatic acceptance reliability has therefore not
been established.

### Final Experimental Reports

- [Main project documentation](../../README.md)
- [Development comparison](../../optimization_dev/summary.md)
- [OCR benchmark](../../optimization_results/summary.md)
- [Alternative Arabic model evaluation](../../optimization_best_benchmark/summary.md)
- [Additional Windows holdout](../../holdout_windows/summary.md)

The historical measurements above are preserved for transparency
and must not be interpreted as the latest consolidated results.
