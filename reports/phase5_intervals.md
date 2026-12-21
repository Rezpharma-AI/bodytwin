# Phase 5: bootstrap intervals for the BP forecast (exploratory)

Source: forecast_bp.py logic. Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals. Intervals do not include fitting variability. Exploratory: no practical-significance threshold was fixed beforehand.

Difference rows: negative MAE difference means ridge is better. Relative reduction is (persistence MAE - ridge MAE) / persistence MAE.

## next_sbp

| Evaluation | Rows (patients) | MAE persistence | MAE history mean | MAE ridge | Ridge - persistence | Ridge - history mean | Relative reduction vs persistence | Ridge coverage |
|---|---|---|---|---|---|---|---|---|
| internal (grouped 5-fold, pooled) | 95148 (3997) | 5.88 (5.83 to 5.93) | 5.50 (5.41 to 5.60) | 5.02 (4.97 to 5.08) | -0.859 (-0.889 to -0.827) | -0.479 (-0.538 to -0.420) | 0.146 (0.141 to 0.151) | 0.898 (0.895 to 0.901) |
| temporal | 19030 (3157) | 5.84 (5.74 to 5.94) | 5.62 (5.42 to 5.85) | 4.97 (4.86 to 5.08) | -0.867 (-0.955 to -0.779) | -0.656 (-0.811 to -0.517) | 0.149 (0.134 to 0.163) | 0.895 (0.889 to 0.902) |
| external (California) | 31774 (1433) | 5.94 (5.85 to 6.04) | 5.61 (5.45 to 5.79) | 5.11 (5.01 to 5.21) | -0.831 (-0.877 to -0.780) | -0.500 (-0.604 to -0.408) | 0.140 (0.131 to 0.148) | 0.892 (0.887 to 0.898) |

## next_dbp

| Evaluation | Rows (patients) | MAE persistence | MAE history mean | MAE ridge | Ridge - persistence | Ridge - history mean | Relative reduction vs persistence | Ridge coverage |
|---|---|---|---|---|---|---|---|---|
| internal (grouped 5-fold, pooled) | 95148 (3997) | 3.80 (3.76 to 3.84) | 3.79 (3.71 to 3.87) | 3.38 (3.34 to 3.42) | -0.416 (-0.434 to -0.396) | -0.412 (-0.464 to -0.359) | 0.109 (0.104 to 0.114) | 0.897 (0.894 to 0.900) |
| temporal | 19030 (3157) | 3.77 (3.70 to 3.85) | 3.98 (3.82 to 4.15) | 3.36 (3.29 to 3.43) | -0.417 (-0.460 to -0.375) | -0.625 (-0.761 to -0.502) | 0.110 (0.100 to 0.121) | 0.899 (0.893 to 0.905) |
| external (California) | 31774 (1433) | 3.84 (3.77 to 3.91) | 3.92 (3.79 to 4.08) | 3.46 (3.39 to 3.54) | -0.381 (-0.419 to -0.335) | -0.464 (-0.565 to -0.377) | 0.099 (0.087 to 0.109) | 0.892 (0.886 to 0.897) |

