# Type 2 diabetes: next-visit HbA1c >= 7 %

Target: HbA1c >= 7 % at the next visit, among visits with HbA1c < 7 % now. The 7 % threshold is PROPOSED, pending clinical sign-off.

Rows: 44480, patients: 1162, events: 253 (rate 0.0057).
Temporal cutoff: 2024-06-01 14:43:36+00:00. Training rows: 34746, test rows: 8896, test events: 33.

## Internal (5-fold grouped by patient)

| Model | AUC | Brier | ECE |
|---|---|---|---|
| hba1c_only | 0.929 | 0.0056 | 0.0021 |
| full | 0.968 | 0.0053 | 0.0010 |
| full_no_time | 0.967 | 0.0053 | 0.0011 |

## Temporal test

| Model | AUC (95 % CI) | Brier | ECE | Observed events | Expected events |
|---|---|---|---|---|---|
| hba1c_only | 0.949 (0.933 to 0.962) | 0.0037 | 0.0014 | 33 | 45.3 |
| full | 0.978 (0.967 to 0.986) | 0.0033 | 0.0006 | 33 | 38.5 |
| full_no_time | 0.977 (0.966 to 0.986) | 0.0034 | 0.0008 | 33 | 28.1 |

## Calibration (observed vs expected, temporal test)

- hba1c_only: observed 33, expected 45.3, O/E 0.73 (95 % 0.50 to 1.02): not shown to be miscalibrated.
- full: observed 33, expected 38.5, O/E 0.86 (95 % 0.59 to 1.20): not shown to be miscalibrated.
- full_no_time: observed 33, expected 28.1, O/E 1.17 (95 % 0.81 to 1.65): not shown to be miscalibrated.

Primary model: hba1c_only. The full model has higher AUC, but its calibration is reviewed before it is used. full_no_time tests whether follow-up length (visit_idx, days_since_first) explains any gap. ECE is for reference only.

## Notes

- Synthea's HbA1c dynamics are simulated. These results check the pipeline, not clinical skill.
- Events are rare, so the intervals are wide. The O/E interval is the calibration gate.
- Persistence is not reported: all rows are controlled at visit k.
- External validation is not yet run for this condition.
