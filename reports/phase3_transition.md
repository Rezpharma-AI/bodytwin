# Phase 3: transition targets (loss and gain of control), exploratory

Training: Run B model_dataset.parquet, 95148 rows, 3997 patients, sha256 05c9e98a998f79d7... (matches manifest).
Synthetic data only. Written before any practical-significance threshold was defined, so treat every comparison as exploratory. No pass criteria are proposed.

How to read this:
- Persistence cannot score on these targets. 'No change' predicts the current status, so its accuracy is 1 - event rate and its Brier score equals the event rate.
- With a rare event, accuracy at 0.5 mostly reflects the base rate. Use AUC, AP and top-decile lift to judge ranking.
- 'margin' is the single distance to the control threshold, max(SBP - 130, DBP - 80). A logistic model on SBP - 130 and DBP - 80 separately is identical to 'bp_only', because shifting features by constants only moves the intercept; 'margin' is a genuinely different, simpler baseline.
- 'bp_hist' adds running means of SBP and DBP. In Synthea these estimate a patient's own BP level, which is a property of the simulator, not clinical signal.

## Loss of control (controlled at k, event = uncontrolled at k+1)

### Run B, grouped 5-fold by patient (pooled out-of-fold)

Rows 42195. Patients 2419. Events 4826 (11.4%). Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals. AP no-skill value = event rate = 0.114.

| Model | AUC | AP | Brier (lower is better) | Top-decile lift | Accuracy at 0.5 |
|---|---|---|---|---|---|
| base_rate | 0.481 (0.454 to 0.509) | 0.110 (0.098 to 0.123) | 0.101 (0.093 to 0.110) | n/a | 0.886 (0.875 to 0.896) |
| margin | 0.858 (0.844 to 0.870) | 0.375 (0.348 to 0.400) | 0.081 (0.074 to 0.088) | 3.74 (3.44 to 4.06) | 0.886 (0.875 to 0.896) |
| bp_only | 0.860 (0.846 to 0.872) | 0.411 (0.383 to 0.439) | 0.080 (0.074 to 0.087) | 3.93 (3.63 to 4.24) | 0.888 (0.877 to 0.898) |
| bp_hist | 0.879 (0.867 to 0.890) | 0.475 (0.448 to 0.499) | 0.075 (0.069 to 0.082) | 4.52 (4.21 to 4.86) | 0.896 (0.885 to 0.905) |
| full | 0.881 (0.869 to 0.891) | 0.473 (0.448 to 0.497) | 0.075 (0.069 to 0.082) | 4.52 (4.19 to 4.87) | 0.894 (0.884 to 0.904) |
| no change (hard) | n/a | n/a | 0.114 (0.104 to 0.125) | n/a | 0.886 (0.875 to 0.896) |

Paired differences on the same resampled rows. AUC, AP and lift: positive favours the first model. Brier: negative favours the first model.

| First minus second | AUC | AP | Brier | Top-decile lift | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - margin | 0.023 (0.018 to 0.029) | 0.098 (0.080 to 0.118) | -0.006 (-0.007 to -0.005) | 0.77 (0.58 to 0.99) | auc, ap, brier, lift |
| full - bp_only | 0.021 (0.017 to 0.026) | 0.062 (0.046 to 0.079) | -0.005 (-0.006 to -0.004) | 0.59 (0.41 to 0.77) | auc, ap, brier, lift |
| full - bp_hist | 0.002 (-0.000 to 0.004) | -0.002 (-0.007 to 0.004) | -0.000 (-0.001 to 0.000) | -0.00 (-0.09 to 0.07) | none |
| bp_hist - bp_only | 0.019 (0.016 to 0.024) | 0.064 (0.047 to 0.079) | -0.005 (-0.006 to -0.004) | 0.59 (0.44 to 0.77) | auc, ap, brier, lift |
| bp_only - margin | 0.002 (-0.002 to 0.006) | 0.036 (0.022 to 0.052) | -0.001 (-0.002 to 0.000) | 0.19 (0.03 to 0.35) | ap, lift |
| margin - base_rate | 0.376 (0.345 to 0.407) | 0.265 (0.240 to 0.289) | -0.020 (-0.023 to -0.017) | n/a | auc, ap, brier |

### External: California 6k (fitted on Run B, nothing refit)

Rows 13308. Patients 855. Events 1515 (11.4%). Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals. AP no-skill value = event rate = 0.114.

| Model | AUC | AP | Brier (lower is better) | Top-decile lift | Accuracy at 0.5 |
|---|---|---|---|---|---|
| base_rate | 0.500 (0.500 to 0.500) | 0.114 (0.099 to 0.133) | 0.101 (0.089 to 0.115) | n/a | 0.886 (0.867 to 0.901) |
| margin | 0.863 (0.838 to 0.882) | 0.386 (0.348 to 0.424) | 0.080 (0.070 to 0.092) | 3.95 (3.46 to 4.51) | 0.886 (0.867 to 0.901) |
| bp_only | 0.856 (0.829 to 0.876) | 0.404 (0.364 to 0.448) | 0.081 (0.071 to 0.094) | 3.89 (3.30 to 4.42) | 0.889 (0.871 to 0.904) |
| bp_hist | 0.873 (0.849 to 0.892) | 0.454 (0.415 to 0.494) | 0.077 (0.068 to 0.089) | 4.37 (3.83 to 4.89) | 0.893 (0.874 to 0.907) |
| full | 0.873 (0.850 to 0.893) | 0.449 (0.411 to 0.487) | 0.077 (0.068 to 0.089) | 4.30 (3.73 to 4.87) | 0.891 (0.872 to 0.906) |
| no change (hard) | n/a | n/a | 0.114 (0.099 to 0.133) | n/a | 0.886 (0.867 to 0.901) |

Paired differences on the same resampled rows. AUC, AP and lift: positive favours the first model. Brier: negative favours the first model.

| First minus second | AUC | AP | Brier | Top-decile lift | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - margin | 0.010 (0.001 to 0.019) | 0.063 (0.037 to 0.093) | -0.003 (-0.005 to -0.001) | 0.34 (0.05 to 0.62) | auc, ap, brier, lift |
| full - bp_only | 0.018 (0.011 to 0.025) | 0.045 (0.020 to 0.072) | -0.004 (-0.005 to -0.002) | 0.40 (0.17 to 0.68) | auc, ap, brier, lift |
| full - bp_hist | 0.000 (-0.002 to 0.002) | -0.005 (-0.011 to 0.002) | 0.000 (-0.000 to 0.001) | -0.07 (-0.24 to 0.10) | none |
| bp_hist - bp_only | 0.017 (0.011 to 0.024) | 0.050 (0.024 to 0.075) | -0.004 (-0.006 to -0.002) | 0.48 (0.27 to 0.71) | auc, ap, brier, lift |
| bp_only - margin | -0.007 (-0.015 to 0.000) | 0.018 (-0.005 to 0.040) | 0.001 (-0.001 to 0.002) | -0.06 (-0.34 to 0.16) | none |
| margin - base_rate | 0.363 (0.338 to 0.382) | 0.272 (0.236 to 0.307) | -0.021 (-0.025 to -0.017) | n/a | auc, ap, brier |

## Gain of control (uncontrolled at k, event = controlled at k+1)

### Run B, grouped 5-fold by patient (pooled out-of-fold)

Rows 52953. Patients 3313. Events 5018 (9.5%). Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals. AP no-skill value = event rate = 0.095.

| Model | AUC | AP | Brier (lower is better) | Top-decile lift | Accuracy at 0.5 |
|---|---|---|---|---|---|
| base_rate | 0.489 (0.465 to 0.513) | 0.092 (0.084 to 0.102) | 0.086 (0.080 to 0.092) | n/a | 0.905 (0.897 to 0.912) |
| margin | 0.853 (0.844 to 0.864) | 0.337 (0.315 to 0.360) | 0.071 (0.066 to 0.076) | 4.12 (3.83 to 4.40) | 0.905 (0.897 to 0.912) |
| bp_only | 0.862 (0.852 to 0.872) | 0.370 (0.344 to 0.398) | 0.070 (0.065 to 0.075) | 4.00 (3.74 to 4.36) | 0.906 (0.898 to 0.913) |
| bp_hist | 0.884 (0.876 to 0.893) | 0.453 (0.423 to 0.484) | 0.065 (0.060 to 0.070) | 4.77 (4.48 to 5.13) | 0.912 (0.904 to 0.919) |
| full | 0.885 (0.876 to 0.894) | 0.455 (0.427 to 0.485) | 0.065 (0.060 to 0.070) | 4.77 (4.45 to 5.12) | 0.913 (0.905 to 0.920) |
| no change (hard) | n/a | n/a | 0.095 (0.088 to 0.103) | n/a | 0.905 (0.897 to 0.912) |

Paired differences on the same resampled rows. AUC, AP and lift: positive favours the first model. Brier: negative favours the first model.

| First minus second | AUC | AP | Brier | Top-decile lift | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - margin | 0.031 (0.025 to 0.038) | 0.118 (0.096 to 0.141) | -0.006 (-0.007 to -0.004) | 0.66 (0.43 to 0.89) | auc, ap, brier, lift |
| full - bp_only | 0.023 (0.018 to 0.027) | 0.084 (0.070 to 0.098) | -0.005 (-0.006 to -0.004) | 0.77 (0.57 to 0.90) | auc, ap, brier, lift |
| full - bp_hist | 0.000 (-0.001 to 0.002) | 0.002 (-0.003 to 0.007) | -0.000 (-0.000 to 0.000) | 0.01 (-0.09 to 0.08) | none |
| bp_hist - bp_only | 0.022 (0.018 to 0.027) | 0.082 (0.069 to 0.096) | -0.005 (-0.006 to -0.004) | 0.76 (0.58 to 0.91) | auc, ap, brier, lift |
| bp_only - margin | 0.009 (0.003 to 0.014) | 0.034 (0.015 to 0.054) | -0.000 (-0.002 to 0.001) | -0.11 (-0.29 to 0.13) | auc, ap |
| margin - base_rate | 0.364 (0.338 to 0.391) | 0.244 (0.225 to 0.267) | -0.015 (-0.017 to -0.013) | n/a | auc, ap, brier |

### External: California 6k (fitted on Run B, nothing refit)

Rows 18466. Patients 1188. Events 1604 (8.7%). Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals. AP no-skill value = event rate = 0.087.

| Model | AUC | AP | Brier (lower is better) | Top-decile lift | Accuracy at 0.5 |
|---|---|---|---|---|---|
| base_rate | 0.500 (0.500 to 0.500) | 0.087 (0.076 to 0.099) | 0.079 (0.070 to 0.089) | n/a | 0.913 (0.901 to 0.924) |
| margin | 0.844 (0.826 to 0.860) | 0.299 (0.263 to 0.336) | 0.067 (0.059 to 0.075) | 4.08 (3.61 to 4.55) | 0.913 (0.901 to 0.924) |
| bp_only | 0.859 (0.842 to 0.874) | 0.367 (0.326 to 0.409) | 0.065 (0.058 to 0.074) | 4.23 (3.79 to 4.78) | 0.915 (0.903 to 0.926) |
| bp_hist | 0.882 (0.866 to 0.896) | 0.424 (0.381 to 0.469) | 0.061 (0.054 to 0.070) | 5.04 (4.48 to 5.55) | 0.916 (0.904 to 0.927) |
| full | 0.883 (0.868 to 0.897) | 0.424 (0.383 to 0.467) | 0.061 (0.054 to 0.070) | 5.03 (4.44 to 5.58) | 0.916 (0.904 to 0.927) |
| no change (hard) | n/a | n/a | 0.087 (0.076 to 0.099) | n/a | 0.913 (0.901 to 0.924) |

Paired differences on the same resampled rows. AUC, AP and lift: positive favours the first model. Brier: negative favours the first model.

| First minus second | AUC | AP | Brier | Top-decile lift | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - margin | 0.040 (0.029 to 0.050) | 0.126 (0.093 to 0.157) | -0.006 (-0.008 to -0.004) | 0.95 (0.57 to 1.31) | auc, ap, brier, lift |
| full - bp_only | 0.025 (0.018 to 0.032) | 0.058 (0.036 to 0.078) | -0.004 (-0.005 to -0.002) | 0.80 (0.46 to 1.02) | auc, ap, brier, lift |
| full - bp_hist | 0.002 (0.000 to 0.003) | 0.001 (-0.005 to 0.007) | 0.000 (-0.000 to 0.000) | -0.01 (-0.14 to 0.13) | auc |
| bp_hist - bp_only | 0.023 (0.016 to 0.030) | 0.057 (0.037 to 0.078) | -0.004 (-0.005 to -0.002) | 0.80 (0.48 to 1.03) | auc, ap, brier, lift |
| bp_only - margin | 0.015 (0.006 to 0.024) | 0.068 (0.038 to 0.100) | -0.002 (-0.004 to -0.000) | 0.15 (-0.17 to 0.54) | auc, ap, brier |
| margin - base_rate | 0.344 (0.326 to 0.360) | 0.212 (0.181 to 0.245) | -0.012 (-0.015 to -0.009) | n/a | auc, ap, brier |

## Caveats

- Intervals resample patients, not rows, and do not include variability from fitting. Fold standard deviations are not confidence intervals.
- Many comparisons are reported without multiplicity adjustment.
- Exploratory: no practical-significance threshold existed when this was run.
- Every feature here comes from the simulator's module logic. A gain from BP history shows the simulator has patient-level BP baselines, not that history predicts clinical deterioration.

