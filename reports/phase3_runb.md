# Phase 3 validation, Run B (next-visit hypertension control)

Dataset: model_dataset.parquet, 95148 rows, 3997 patients, sha256 05c9e98a998f79d7... (matches manifest).
Synthetic data only. Results describe Synthea module logic, not clinical physiology. No pass criteria are proposed here.

## A. Grouped 5-fold by patient (pooled out-of-fold predictions)

Rows 95148. Patients 3997. Base rate of label = 1: 0.445. Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals.

### Overall

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.903 (0.896 to 0.909) | 0.070 (0.066 to 0.075) | 0.967 (0.963 to 0.971) | 0.005 (0.004 to 0.009) |
| bp_only | 0.894 (0.887 to 0.901) | 0.076 (0.072 to 0.081) | 0.962 (0.957 to 0.966) | 0.003 (0.002 to 0.008) |
| persistence | 0.897 (0.889 to 0.903) | 0.093 (0.087 to 0.099) | 0.891 (0.882 to 0.900) | 0.007 (0.006 to 0.017) |

Persistence is a two-valued probability here, so its AUC has ties and its ECE is a calibration of two points.

### Paired differences (same resampled rows)

Accuracy and AUC: positive favours the first model. Brier and ECE: negative favours the first model.

| First minus second | Accuracy | Brier | AUC | ECE | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - persistence | 0.006 (0.004 to 0.008) | -0.023 (-0.024 to -0.021) | 0.076 (0.070 to 0.083) | -0.002 (-0.011 to 0.001) | acc, brier, auc |
| full - bp_only | 0.009 (0.006 to 0.011) | -0.006 (-0.007 to -0.005) | 0.006 (0.005 to 0.006) | 0.002 (-0.003 to 0.005) | acc, brier, auc |
| bp_only - persistence | -0.002 (-0.005 to 0.000) | -0.016 (-0.018 to -0.014) | 0.070 (0.065 to 0.077) | -0.004 (-0.012 to -0.000) | brier, auc, ece |

### By current control status

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 42195 | 2419 | full | 0.893 (0.883 to 0.902) | 0.076 (0.070 to 0.082) | 0.881 (0.869 to 0.891) |
| controlled | 42195 | 2419 | bp_only | 0.885 (0.875 to 0.895) | 0.082 (0.075 to 0.088) | 0.860 (0.847 to 0.873) |
| controlled | 42195 | 2419 | persistence | 0.886 (0.875 to 0.895) | 0.101 (0.094 to 0.109) | 0.479 (0.449 to 0.510) |
| uncontrolled | 52953 | 3313 | full | 0.911 (0.904 to 0.917) | 0.065 (0.061 to 0.070) | 0.884 (0.874 to 0.894) |
| uncontrolled | 52953 | 3313 | bp_only | 0.902 (0.894 to 0.909) | 0.072 (0.068 to 0.077) | 0.862 (0.851 to 0.872) |
| uncontrolled | 52953 | 3313 | persistence | 0.905 (0.898 to 0.912) | 0.086 (0.080 to 0.092) | 0.481 (0.454 to 0.507) |

### Transition rows

Rows where the next status differs from the current one: 9844 of 95148 (10.3%), 1781 patients. Stable rows are the rest. Observed P(control at k+1 | controlled at k) = 0.886; P(control at k+1 | uncontrolled at k) = 0.095. Both sit on the persistence side of 0.5, so thresholded persistence repeats the current status and scores 0 on transition rows by construction.

| Model | Accuracy on transition rows | Accuracy on stable rows |
|---|---|---|
| full | 0.197 (0.182 to 0.210) | 0.984 (0.982 to 0.986) |
| bp_only | 0.236 (0.223 to 0.251) | 0.970 (0.967 to 0.973) |
| persistence | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) |

### Calibration, full model (deciles of predicted probability)

| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |
|---|---|---|---|---|---|
| 1 | 9515 | 1064 | 0.001 | 0.001 | 0.001 |
| 2 | 9515 | 1367 | 0.004 | 0.006 | 0.002 |
| 3 | 9515 | 1508 | 0.019 | 0.017 | 0.002 |
| 4 | 9514 | 1527 | 0.066 | 0.059 | 0.007 |
| 5 | 9515 | 1463 | 0.182 | 0.195 | 0.014 |
| 6 | 9515 | 1498 | 0.471 | 0.457 | 0.014 |
| 7 | 9514 | 1300 | 0.794 | 0.790 | 0.004 |
| 8 | 9515 | 1001 | 0.936 | 0.944 | 0.008 |
| 9 | 9515 | 735 | 0.985 | 0.986 | 0.001 |
| 10 | 9515 | 447 | 0.999 | 0.998 | 0.001 |
| all | 95148 | 3997 | | | ECE 0.0052 |

Temporal split cutoff (UTC): 2024-02-22 03:44:15+00:00. Train: label_time before cutoff, 72936 rows, 3997 patients. Test: as_of at or after cutoff, 19030 rows, 3157 patients. 3157 test patients also appear in training: a time split cannot hold patients out.

## B. Temporal split

Rows 19030. Patients 3157. Base rate of label = 1: 0.479. Bootstrap: 1000 patient-level resamples, seed 42, percentile 95% intervals.

### Overall

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.899 (0.885 to 0.911) | 0.072 (0.064 to 0.080) | 0.967 (0.960 to 0.973) | 0.011 (0.008 to 0.019) |
| bp_only | 0.887 (0.873 to 0.901) | 0.079 (0.071 to 0.088) | 0.960 (0.952 to 0.967) | 0.004 (0.004 to 0.013) |
| persistence | 0.893 (0.878 to 0.905) | 0.096 (0.086 to 0.107) | 0.893 (0.877 to 0.905) | 0.008 (0.003 to 0.020) |

Persistence is a two-valued probability here, so its AUC has ties and its ECE is a calibration of two points.

### Paired differences (same resampled rows)

Accuracy and AUC: positive favours the first model. Brier and ECE: negative favours the first model.

| First minus second | Accuracy | Brier | AUC | ECE | Interval excludes 0 on |
|---|---|---|---|---|---|
| full - persistence | 0.006 (0.003 to 0.010) | -0.024 (-0.028 to -0.021) | 0.074 (0.067 to 0.083) | 0.003 (-0.007 to 0.012) | acc, brier, auc |
| full - bp_only | 0.012 (0.007 to 0.016) | -0.007 (-0.009 to -0.006) | 0.007 (0.005 to 0.009) | 0.008 (-0.002 to 0.011) | acc, brier, auc |
| bp_only - persistence | -0.005 (-0.010 to -0.001) | -0.017 (-0.020 to -0.013) | 0.068 (0.061 to 0.075) | -0.005 (-0.012 to 0.007) | acc, brier, auc |

### By current control status

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 9070 | 1535 | full | 0.894 (0.875 to 0.910) | 0.073 (0.063 to 0.085) | 0.889 (0.869 to 0.907) |
| controlled | 9070 | 1535 | bp_only | 0.886 (0.867 to 0.904) | 0.079 (0.069 to 0.091) | 0.865 (0.845 to 0.884) |
| controlled | 9070 | 1535 | persistence | 0.890 (0.870 to 0.907) | 0.098 (0.085 to 0.114) | 0.500 (0.500 to 0.500) |
| uncontrolled | 9960 | 2197 | full | 0.904 (0.891 to 0.916) | 0.070 (0.063 to 0.079) | 0.884 (0.864 to 0.899) |
| uncontrolled | 9960 | 2197 | bp_only | 0.888 (0.874 to 0.902) | 0.079 (0.071 to 0.088) | 0.857 (0.838 to 0.874) |
| uncontrolled | 9960 | 2197 | persistence | 0.895 (0.882 to 0.908) | 0.094 (0.084 to 0.104) | 0.500 (0.500 to 0.500) |

### Transition rows

Rows where the next status differs from the current one: 2040 of 19030 (10.7%), 705 patients. Stable rows are the rest. Observed P(control at k+1 | controlled at k) = 0.890; P(control at k+1 | uncontrolled at k) = 0.105. Both sit on the persistence side of 0.5, so thresholded persistence repeats the current status and scores 0 on transition rows by construction.

| Model | Accuracy on transition rows | Accuracy on stable rows |
|---|---|---|
| full | 0.199 (0.171 to 0.228) | 0.983 (0.979 to 0.987) |
| bp_only | 0.207 (0.184 to 0.231) | 0.969 (0.964 to 0.974) |
| persistence | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) |

### Calibration, full model (deciles of predicted probability)

| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |
|---|---|---|---|---|---|
| 1 | 1903 | 542 | 0.001 | 0.003 | 0.002 |
| 2 | 1903 | 608 | 0.008 | 0.006 | 0.002 |
| 3 | 1903 | 673 | 0.034 | 0.032 | 0.002 |
| 4 | 1903 | 649 | 0.114 | 0.079 | 0.035 |
| 5 | 1903 | 591 | 0.291 | 0.289 | 0.002 |
| 6 | 1903 | 606 | 0.622 | 0.581 | 0.041 |
| 7 | 1903 | 523 | 0.864 | 0.845 | 0.019 |
| 8 | 1903 | 429 | 0.960 | 0.968 | 0.008 |
| 9 | 1903 | 318 | 0.990 | 0.989 | 0.001 |
| 10 | 1903 | 262 | 0.999 | 0.999 | 0.001 |
| all | 19030 | 3157 | | | ECE 0.0113 |

Reliability diagram: reports/phase3_runb_reliability.png

## Caveats

- Intervals resample patients, not rows. They reflect sampling of patients in this one simulated cohort, not uncertainty about real populations.
- Pooled out-of-fold predictions come from five different fitted models. The bootstrap does not refit models, so it does not capture training-set variability.
- ECE intervals are biased upward when the true calibration gap is near zero (each bin gap is an absolute value of a noisy difference), so a point estimate can sit at or below the lower bound. Compare ECE with caution; Brier is more stable.
- Persistence uses training-set rates, so it is a fair probabilistic baseline but still a two-point score.
- The temporal split reuses training patients. External validation (California at Run B scale) is not yet done.
- Several comparisons are reported without multiplicity adjustment. Read the paired differences, not the individual intervals, to compare models.

