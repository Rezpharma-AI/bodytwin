# Phase 3 external validation (California (6,000 living target, seed 2028))

Training: Run B model_dataset.parquet, 95148 rows, 3997 patients, base rate 0.445, sha256 05c9e98a998f79d7...
External: 31774 rows, 1433 patients, base rate 0.422, sha256 a79cd9768c842fb9... (each matches its own manifest). No patient appears in both.
Models and persistence rates are fixed from Run B. Nothing is refit or recalibrated on the external cohort.
Synthetic data only. This is a separate simulated population, not a real site, so it tests transfer across simulated populations. No pass criteria are proposed here.

## External: California (6,000 living target, seed 2028)

Rows 31774. Patients 1433. Base rate of label = 1: 0.422. Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals.

### Overall

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.904 (0.893 to 0.916) | 0.068 (0.061 to 0.076) | 0.968 (0.961 to 0.974) | 0.006 (0.004 to 0.012) |
| bp_only | 0.899 (0.886 to 0.911) | 0.073 (0.065 to 0.081) | 0.963 (0.956 to 0.969) | 0.010 (0.006 to 0.017) |
| persistence | 0.902 (0.891 to 0.914) | 0.088 (0.079 to 0.097) | 0.899 (0.887 to 0.912) | 0.005 (0.002 to 0.017) |

Persistence is a two-valued probability here, so its AUC has ties and its ECE is a calibration of two points.

### Paired differences (same resampled rows)

Accuracy and AUC: positive favours the first model. Brier and ECE: negative favours the first model.

| First minus second | Accuracy | Brier | AUC | ECE | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - persistence | 0.002 (-0.000 to 0.005) | -0.020 (-0.022 to -0.017) | 0.069 (0.061 to 0.076) | 0.001 (-0.010 to 0.007) | brier, auc |
| full - bp_only | 0.005 (0.002 to 0.008) | -0.005 (-0.006 to -0.003) | 0.005 (0.003 to 0.006) | -0.004 (-0.007 to 0.002) | acc, brier, auc |
| bp_only - persistence | -0.003 (-0.007 to 0.001) | -0.015 (-0.018 to -0.012) | 0.064 (0.057 to 0.070) | 0.005 (-0.007 to 0.011) | brier, auc |

### By current control status

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 13308 | 855 | full | 0.888 (0.871 to 0.905) | 0.077 (0.066 to 0.089) | 0.874 (0.852 to 0.893) |
| controlled | 13308 | 855 | bp_only | 0.884 (0.866 to 0.902) | 0.082 (0.070 to 0.094) | 0.855 (0.830 to 0.878) |
| controlled | 13308 | 855 | persistence | 0.886 (0.869 to 0.904) | 0.101 (0.087 to 0.114) | 0.500 (0.500 to 0.500) |
| uncontrolled | 18466 | 1188 | full | 0.916 (0.903 to 0.927) | 0.062 (0.055 to 0.070) | 0.881 (0.866 to 0.895) |
| uncontrolled | 18466 | 1188 | bp_only | 0.909 (0.896 to 0.921) | 0.067 (0.060 to 0.076) | 0.859 (0.843 to 0.874) |
| uncontrolled | 18466 | 1188 | persistence | 0.913 (0.901 to 0.924) | 0.079 (0.070 to 0.089) | 0.500 (0.500 to 0.500) |

### Transition rows

Rows where the next status differs from the current one: 3119 of 31774 (9.8%), 626 patients. Stable rows are the rest. Observed P(control at k+1 | controlled at k) = 0.886; P(control at k+1 | uncontrolled at k) = 0.087. Both sit on the persistence side of 0.5, so thresholded persistence repeats the current status and scores 0 on transition rows by construction.

| Model | Accuracy on transition rows | Accuracy on stable rows |
|---|---|---|
| full | 0.181 (0.160 to 0.203) | 0.983 (0.979 to 0.986) |
| bp_only | 0.217 (0.196 to 0.240) | 0.973 (0.968 to 0.978) |
| persistence | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) |

### Calibration, full model (deciles of predicted probability)

| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |
|---|---|---|---|---|---|
| 1 | 3178 | 361 | 0.000 | 0.002 | 0.001 |
| 2 | 3177 | 499 | 0.004 | 0.007 | 0.003 |
| 3 | 3177 | 536 | 0.016 | 0.016 | 0.000 |
| 4 | 3178 | 515 | 0.051 | 0.040 | 0.011 |
| 5 | 3177 | 541 | 0.133 | 0.136 | 0.003 |
| 6 | 3177 | 528 | 0.375 | 0.379 | 0.003 |
| 7 | 3178 | 475 | 0.751 | 0.730 | 0.021 |
| 8 | 3177 | 387 | 0.932 | 0.928 | 0.004 |
| 9 | 3177 | 254 | 0.990 | 0.981 | 0.009 |
| 10 | 3178 | 125 | 0.999 | 0.998 | 0.002 |
| all | 31774 | 1433 | | | ECE 0.0056 |

## Caveats

- A separate simulated population is a weaker test than a real external site.
- Intervals resample external patients only. They do not include variability from fitting the models on Run B.
- ECE intervals are biased upward when the true gap is near zero. Prefer Brier.
- Differences in base rate, age mix or module versions between the cohorts will move calibration. Report the two base rates alongside any calibration claim.
- Many comparisons are reported without multiplicity adjustment.

