# Model card: Bodytwin next-visit hypertension control

Version: phase2-1 dataset, Phases 2-5 reports (repository tag v1.0.0 and later).
Status: research and pipeline validation only. Not validated for clinical use.

## 1. Intended use

- Estimate whether a hypertensive patient's blood pressure will be controlled at their next visit (SBP < 130 and DBP < 80 mm[Hg]), using history up to the current visit.
- Forecast next-visit SBP and DBP with 90% intervals.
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

## 6. Ethical and safety considerations

- Predictions should never be shown to clinicians or patients without validation, a stated intended use, and human oversight (framework section 8.2).
- Synthetic data does not remove privacy obligations for any future real data (framework section 4.3).

## 7. Reproducibility

- Dataset build: `src/build_dataset.py`, which writes `model_manifest.json` with `cohort_sha256` and `dataset_sha256`. Check these hashes before comparing results.
- Input file hashes are not used for reproducibility, because `observations_harmonized.parquet` embeds an ingestion timestamp.
- Data under `data/` is gitignored and is not in the repository.
