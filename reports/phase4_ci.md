# Phase 4: patient-level bootstrap 95% CIs (California)

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Resamples: 1000 (seed 42). Patients resampled with replacement, all visits kept together. Patients in data: 48.

| Model | Metric | Estimate | 95% CI |
|---|---|---|---|
| persistence | AUC | 0.916 | 0.860 to 0.951 |
| persistence | Brier | 0.080 | 0.045 to 0.128 |
| persistence | ECE | 0.080 | 0.045 to 0.128 |
| bp_only | AUC | 0.977 | 0.952 to 0.990 |
| bp_only | Brier | 0.056 | 0.034 to 0.084 |
| bp_only | ECE | 0.014 | 0.009 to 0.041 |
| full | AUC | 0.980 | 0.956 to 0.991 |
| full | Brier | 0.053 | 0.031 to 0.080 |
| full | ECE | 0.010 | 0.007 to 0.043 |

Paired AUC difference, full minus BP-only: +0.003 (95% CI -0.000 to +0.006).
If the interval includes zero, the extra features are not shown to help on this population.
