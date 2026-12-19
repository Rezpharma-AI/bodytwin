# Type 2 diabetes: feature drift, training vs temporal test

Cutoff: 2024-06-01 14:43:36+00:00. Standardized mean difference (SMD) = (test mean - train mean) / train SD. Flag: |SMD| > 0.1.

| Feature | Train mean | Test mean | SMD | Train missing | Test missing |
|---|---|---|---|---|---|
| hba1c | 4.144 | 4.104 | -0.031 | 0.0% | 0.0% |
| hba1c_prev | 4.116 | 4.127 | +0.009 | 2.9% | 0.1% |
| hba1c_mean_hist | 4.229 | 4.314 | +0.067 | 0.0% | 0.0% |
| visit_idx | 61.796 | 105.778 | +0.661 | 0.0% | 0.0% |
| days_since_first | 1525.099 | 3019.313 | +1.648 | 0.0% | 0.0% |
| age | 69.417 | 72.626 | +0.204 | 0.0% | 0.0% |
| bmi | 28.576 | 28.732 | +0.058 | 0.0% | 0.0% |
| egfr | 67.368 | 65.157 | -0.056 | 2.8% | 0.5% |
| sbp | 113.614 | 112.284 | -0.081 | 0.0% | 0.0% |
| dbp | 76.741 | 75.903 | -0.063 | 0.0% | 0.0% |
| antidiab_count | 85.496 | 148.453 | +0.616 | 0.0% | 0.0% |

Flagged features: visit_idx, days_since_first, age, antidiab_count.

Flagged features are the first place to look when the full model's temporal calibration differs from the HbA1c-only model's.
