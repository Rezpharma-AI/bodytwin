# Phase 3 validation: baseline models

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Temporal cutoff: 2023-09-01 11:49:28+00:00
Internal (5-fold by patient): 3835 rows, 138 patients.
Temporal: train 2955 rows (labels before cutoff), test 767 rows (visits from cutoff on), 112 test patients.

## Results

| Model | Internal AUC (sd) | Internal Brier | Temporal AUC | Temporal Brier | Temporal ECE | Temporal accuracy |
|---|---|---|---|---|---|---|
| persistence | 0.878 (0.034) | 0.115 | 0.888 | 0.111 | 0.111 | 0.889 |
| bp_only | 0.951 (0.022) | 0.081 | 0.960 | 0.074 | 0.017 | 0.902 |
| full | 0.953 (0.020) | 0.080 | 0.964 | 0.072 | 0.014 | 0.898 |

Calibration threshold (PROPOSED, pending sign-off): ECE <= 0.05. Full model temporal ECE 0.014 meets it.

## Calibration table, full model, temporal test

|   bin |   n |   predicted |   observed |
|------:|----:|------------:|-----------:|
|     0 |  77 |       0.001 |      0     |
|     1 |  77 |       0.008 |      0.013 |
|     2 |  76 |       0.041 |      0.039 |
|     3 |  77 |       0.11  |      0.091 |
|     4 |  76 |       0.264 |      0.25  |
|     5 |  77 |       0.488 |      0.442 |
|     6 |  77 |       0.812 |      0.857 |
|     7 |  76 |       0.947 |      0.947 |
|     8 |  77 |       0.996 |      1     |
|     9 |  77 |       1     |      1     |

## Calibration table, persistence, temporal test

|   bin |   n |   predicted |   observed |
|------:|----:|------------:|-----------:|
|     0 | 414 |           0 |      0.106 |
|     1 | 353 |           1 |      0.884 |

## Notes

- Survival model and mechanistic or pharmacokinetic modules are not included yet.
- The temporal test uses patients who also appear in training, because a time split cannot hold patients out. This is a weaker test than a site or population split.
- Synthea's control dynamics are simulated. These results check the pipeline, not clinical performance.

## Standardized coefficients, full model, fit on temporal train

|                  |   coef |
|:-----------------|-------:|
| dbp              | -1.876 |
| dbp_mean_hist    | -1.7   |
| sbp              | -1.213 |
| controlled       |  0.266 |
| egfr             |  0.247 |
| antihtn_count    |  0.2   |
| sbp_mean_hist    |  0.157 |
| visit_idx        |  0.134 |
| days_since_first | -0.116 |
| age              | -0.069 |
| bmi              | -0.057 |
