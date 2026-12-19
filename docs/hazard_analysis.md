# Hazard analysis: Bodytwin prediction and forecasting

Based on framework section 8.2 (hazards: false negatives, false positives, wrong patient matching, stale data, and misinterpretation of uncertainty).

Scope: the Synthea pipeline and its reports. No clinical deployment. Each hazard applies to any future use with real patients.

| # | Hazard | Possible harm | Control in place | Evidence | Status |
|---|---|---|---|---|---|
| H1 | False negative: a patient predicted to be controlled who is not | Missed escalation of treatment | Calibration checks; temporal and external tests | Phase 3 temporal ECE 0.014; Phase 4 ECE 0.010 | Partial. Sensitivity is not reported separately. |
| H2 | False positive: a patient predicted to be uncontrolled who is controlled | Alert fatigue, unnecessary treatment | Calibration checks; decision-curve analysis planned | No decision-curve analysis yet | Open |
| H3 | Wrong patient matching across records | Predictions attached to the wrong patient | Patient reference from the FHIR entry full URL (Phase 0 and `extract_clinical.py`) | Orphan component rows: 0 (data quality report) | Met for the simulated data. Real record linkage is not tested. |
| H4 | Stale data used for a prediction | Prediction based on outdated values | Latest-before-visit features with timestamps; leakage checks | Phase 2: all 15 checks pass (0 failed) | Met for the simulated data. No freshness limit is enforced in code. |
| H5 | Unit errors in lab values | Wrong values used as features | UCUM harmonization; unmapped rows sent to a review queue | Data quality: 99.9991% of numeric rows have a UCUM unit; 3 rows missing (threshold 100%) | Open. Gate not met. |
| H6 | Medication misattribution (for example Entresto counted as an antihypertensive) | Wrong antihypertensive count, confounded predictions | Keyword rule with an explicit, tested exclusion | `tests/test_antihypertensive.py`; decision dated 2026-12-18 | Partial. Keyword matching is only a stand-in for ATC or RxNorm codes. |
| H7 | Population shift between sites | Predictions less accurate at a new site | External validation; feature-shift table reported | Phase 4: CA antihypertensive count 36.9 vs 88.3 in MA | Partial. Shift is measured but not corrected. |
| H8 | Uncertainty misread as certainty | Overconfident decisions | Calibrated 90% intervals with reported coverage | Phase 5 coverage 0.862 to 0.913 | Partial. Interval display is not designed for clinicians. |
| H9 | Performance unequal across groups | Harm falls unevenly on some patients | None yet | No subgroup analysis | Open |
| H10 | Synthetic results read as clinical evidence | Overclaiming in publications or demos | Disclaimers in the README, dashboard, and reports | Dashboard shows a synthetic-data warning on every page | Met for the dashboard. Check each new report. |
| H11 | Diabetes: a patient predicted controlled whose HbA1c rises to 7% or more | Missed intensification | Calibration gate (observed/expected with Poisson intervals) | Temporal O/E 0.73 (0.50 to 1.02); 33 test events | Open. Calibration not established. |
| H12 | Diabetes: follow-up length and medication history differ between training and later patients | Predictions less accurate for long-followed patients | Drift check (`t2d_drift.py`); full_no_time comparison | Visit index SMD +0.66; days since first +1.65; medication count +0.62 | Partial. Measured, not corrected. |
| H13 | Diabetes: medication misattribution (keyword rule matches drug names) | Wrong treatment-intensity feature | Keyword rule with tests (`tests/test_antidiabetic.py`) | Rule covers the common glucose-lowering drugs by name | Open. Needs RxNorm or ATC A10 codes. |
| H14 | Low event rate hides a calibration problem | False reassurance from ECE, which is small at a low event rate | Observed/expected ratio is the gate; ECE is reference only | 10,000-patient run showed O/E 1.43 with 24 events; the 15,000-patient run gave 0.86 | Partial. Needs more events before a calibration decision. |

## Open items before any use beyond simulation

1. Close H2, H5, and H9.
2. Close H11 and H13, and make the diabetes branch reproducible from `main` (H11 to H14 depend on it).
3. Add a sensitivity and specificity table at the proposed threshold (H1).
4. Define an intended-use statement and clinician review for any displayed output (H8).
5. Add a safe-failure rule: no prediction when required inputs are missing (framework section 7, step 3).
