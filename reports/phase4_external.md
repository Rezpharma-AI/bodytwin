# Phase 4 external validation: California cohort

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Models fit on all Massachusetts rows, then applied to California without refitting.
Massachusetts: 3835 rows, 138 patients, control base rate 47.3%.
California: 917 rows, 48 patients, control base rate 38.6%.

## Performance on California

| Model | AUC | Brier | ECE | Accuracy |
|---|---|---|---|---|
| persistence | 0.916 | 0.080 | 0.080 | 0.920 |
| bp_only | 0.977 | 0.056 | 0.014 | 0.925 |
| full | 0.980 | 0.053 | 0.010 | 0.926 |

Calibration threshold (PROPOSED, pending sign-off): ECE <= 0.05. Full model external ECE 0.010 meets it.

## Calibration, full model, California

|   bin |   n |   predicted |   observed |
|------:|----:|------------:|-----------:|
|     0 |  92 |       0     |      0     |
|     1 |  92 |       0     |      0     |
|     2 |  91 |       0.002 |      0     |
|     3 |  92 |       0.009 |      0.011 |
|     4 |  91 |       0.044 |      0.044 |
|     5 |  92 |       0.254 |      0.239 |
|     6 |  92 |       0.735 |      0.663 |
|     7 |  91 |       0.935 |      0.934 |
|     8 |  92 |       0.975 |      0.978 |
|     9 |  92 |       0.997 |      0.989 |

## Feature shift (Massachusetts vs California)

|                  |   MA mean |   CA mean |   MA missing % |   CA missing % |
|:-----------------|----------:|----------:|---------------:|---------------:|
| sbp              |    117.94 |    121.56 |           0    |           0    |
| dbp              |     78.76 |     85.62 |           0    |           0    |
| controlled       |      0.47 |      0.39 |           0    |           0    |
| visit_idx        |     34.35 |     19.44 |           0    |           0    |
| sbp_mean_hist    |    118.89 |    121.43 |           0    |           0    |
| dbp_mean_hist    |     79.62 |     85.75 |           0    |           0    |
| days_since_first |   1716.79 |   1780.94 |           0    |           0    |
| age              |     64.21 |     54.08 |           0    |           0    |
| bmi              |     28.68 |     29.03 |           0    |           0    |
| egfr             |     65.93 |     83.65 |           3.42 |           4.36 |
| antihtn_count    |     88.31 |     36.89 |           0    |           0    |

## Notes

- California is a separate simulated population, not a real site. It tests whether the model transfers across simulated populations, which is weaker than an external clinical site.
- The imputer uses Massachusetts medians (frozen). Missing rates in the feature shift table show where that matters.
