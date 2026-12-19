# Model card: Bodytwin next-visit control (hypertension, primary; Type 2 diabetes, secondary)

Version: phase2-1 dataset, Phases 2-5 reports (repository tag v1.0.0 and later).
Status: research and pipeline validation only. Not validated for clinical use.

## 1. Intended use

- Estimate whether a hypertensive patient's blood pressure will be controlled at their next visit (SBP < 130 and DBP < 80 mm[Hg]), using history up to the current visit.
- Forecast next-visit SBP and DBP with 90% intervals.
- Estimate whether a Type 2 diabetic patient's HbA1c will be at or above 7.0% at their next visit, among visits controlled now (section 8). The 7.0% threshold is proposed and pending clinical sign-off.
- Intended users: the project team, for checking the pipeline and planning the next validation step.

Out of scope: diagnosis, treatment decisions, triage, or any use on real patients. The framework in `Body_Digital_Twin_Framework_v2` (sections 1 and 8) requires clinical validation, regulatory review, and clinician oversight before any such use.

## 2. Models

| Model | Task | Notes |
|---|---|---|
| Persistence | Next visit = current visit | Baseline, no fitted parameters |
| Logistic regression, BP only | Next-visit control | Current SBP and DBP |
| Logistic regression, full | Next-visit control | Adds BP history, visit index, days since first visit, age, latest BMI, latest eGFR, antihypertensive count |
| History mean | Next-visit SBP and DBP | Baseline, no fitted parameters |
| Ridge | Next-visit SBP and DBP | Fit on the calibration split |

## 3. Training and evaluation data

- Development cohort: Synthea FHIR R4, Massachusetts run (seed 42). 679 patients in total, 138 with the essential hypertension diagnosis (SNOMED 59621000). 3,835 visit-level rows for the control task.
- The hypertension results in sections 4 and 5 come from this 679-patient run. They have not been rerun on the 15,000-patient cohort used for section 8.
- External cohort: Synthea California run. 224 patients are staged; 48 hypertensive patients and 917 rows were used in Phase 4.
- All data is simulated. No real patient data is used.

## 4. Performance (from the reports)

Internal, 5-fold grouped by patient (Phase 3):

| Model | AUC (sd) | Brier | ECE |
|---|---|---|---|
| Persistence | 0.878 (0.034) | 0.115 | n/a |
| BP only | 0.951 (0.022) | 0.081 | n/a |
| Full | 0.953 (0.020) | 0.080 | n/a |

Temporal, cutoff 2023-09-01 (Phase 3): full model AUC 0.964, Brier 0.072, ECE 0.014.

External, California, models not refitted (Phase 4): full model AUC 0.980 (95% CI 0.956 to 0.991), Brier 0.053, ECE 0.010 (95% CI 0.007 to 0.043). Paired AUC difference of full minus BP only: +0.003 (95% CI -0.000 to +0.006), so the extra features are not shown to help on this population.

Forecasting (Phase 5), California external: ridge SBP MAE 5.36 vs persistence 5.95; 90% interval coverage 0.862. Ridge DBP MAE 3.43 vs persistence 3.90; coverage 0.869.

Thresholds (ECE <= 0.05, coverage 0.85-0.95, MAE below persistence) are proposed and pending clinical sign-off.

## 5. Known limitations

- **Simulated dynamics.** Synthea's blood pressure and control dynamics are not validated against real populations. Results check the pipeline, not clinical performance.
- **Weak temporal test.** The temporal test includes patients who also appear in training, because a time split cannot hold patients out.
- **Population shift.** The California cohort differs from Massachusetts: mean age 54.1 vs 64.2, mean visit index 19.4 vs 34.4, mean antihypertensive count 36.9 vs 88.3 (Phase 4 feature-shift table). The imputer uses frozen Massachusetts medians.
- **Medication attribution is keyword-based** and is an approximation. Sacubitril/valsartan (Entresto) is excluded (decision 2026-12-18, pending sign-off). Phase 0 still describes Entresto as included and needs regenerating.
- **No survival model or mechanistic module** is included yet.
- **No fairness analysis.** Performance by age, sex, race or ethnicity, language, and socioeconomic proxies has not been reported (framework section 5.5).
- **No decision-curve analysis** has been reported, so clinical utility is not established.
- **Data-quality gate not met:** numeric rows with a UCUM unit are at 99.9991% against a 100% proposed threshold (3 rows, none of them among the model's inputs).
- **Hypertension has not been rerun at 15,000 patients.** Its results describe the 679-patient run only.

## 6. Ethical and safety considerations

- Predictions should never be shown to clinicians or patients without validation, a stated intended use, and human oversight (framework section 8.2).
- Synthetic data does not remove privacy obligations for any future real data (framework section 4.3).

## 7. Reproducibility

- Dataset build: `src/build_dataset.py`, which writes `model_manifest.json` with `cohort_sha256` and `dataset_sha256`. Check these hashes before comparing results.
- Input file hashes are not used for reproducibility, because `observations_harmonized.parquet` embeds an ingestion timestamp.
- Data under `data/` is gitignored and is not in the repository.
- The Type 2 diabetes pipeline (`src/t2d_*.py`) is not yet on `main`. It is on the working branch the team pushes from `body-twin_15k` (see section 8, Code status).

## 8. Type 2 diabetes: next-visit loss of control (secondary target)

Status: research and pipeline validation only. Target and threshold are proposed and pending clinical sign-off.

**Target.** HbA1c >= 7.0% at the next visit, among visits with HbA1c < 7.0% at the current visit. Diabetes cohort: SNOMED 44054006 (Type 2 diabetes mellitus).

**Data.** Synthea FHIR R4, Massachusetts run, 15,000 requested patients (seed 2027). The run produced 17,239 patients, including 2,239 deceased, and 1,245 have Type 2 diabetes. 1,162 of them have at least one usable visit pair. After point-in-time filtering there are 44,480 visit rows (16,476 more than the 10,000-patient run), with 253 events (rate 0.0057). Implausible HbA1c values: 0. Before publication, confirm that the unit review queue has no HbA1c rows (LOINC 4548-4).

**Models.** `hba1c_only` (primary), `full` (all features except the follow-up features), and `full_no_time` (`full` without `visit_idx` and `days_since_first`). Logistic regression with median imputation and standardization.

**Temporal test** (cutoff 2024-06-01, 8,896 test rows, 33 events):

| Model | AUC (95% CI) | Brier | ECE | Observed events | Expected events | O/E (95% CI) |
|---|---|---|---|---|---|---|
| hba1c_only | 0.949 (0.933 to 0.962) | 0.0037 | 0.0014 | 33 | 45.3 | 0.73 (0.50 to 1.02) |
| full | 0.978 (0.967 to 0.986) | 0.0033 | 0.0006 | 33 | 38.5 | 0.86 (0.59 to 1.20) |
| full_no_time | 0.977 (0.966 to 0.986) | 0.0034 | 0.0008 | 33 | 28.1 | 1.17 (0.81 to 1.65) |

**Calibration.** The gate is the observed-to-expected ratio with an exact Poisson interval. All three intervals include 1, so calibration is not shown to be off for any model. With 33 test events the intervals are wide, and this result cannot confirm calibration either. ECE is reported for reference only; at this event rate it is small for any model.

**Comparison with the 10,000-patient run.** That run had 24 test events. Its full-model O/E was 1.43 (95% CI 0.91 to 2.12), which suggested under-prediction. The 15,000-patient run does not reproduce it: the full-model O/E is 0.86. That earlier gap was most likely noise from too few events, and it should not be cited as a finding.

**Feature drift.** Between training and the temporal test, `visit_idx` (SMD +0.66), `days_since_first` (+1.65), `antidiab_count` (+0.62), and `age` (+0.20) shift upward. Later patients have more visits and more medication history. This follows from a time-based split, not from a data error, but it means the test set has longer follow-up than training.

**Limitations.**
- Synthea's HbA1c dynamics are simulated. These results check the pipeline, not clinical skill.
- 33 test events is still too few for a calibration decision. External validation is not yet run.
- The medication rule is keyword-based and applies to glucose-lowering drugs by name. It needs RxNorm or ATC A10 codes before any real-data use.
- Only indexed eGFR is used. Unindexed eGFR rows are rejected in harmonization, so eGFR is sparse as a feature.

**Code status.** The diabetes code and the 15,000-patient reports are on the team's machines, and the team will push them to a branch. The reports are generated by `t2d_visits.py`, `t2d_dataset.py`, `t2d_baseline.py` and `t2d_drift.py`. Until the branch is merged, the results in this section cannot be reproduced from `main`.

