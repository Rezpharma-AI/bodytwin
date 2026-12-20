# Phase 0 to 3 closure (synthetic data)

## Run lineage - read first

Two Silver builds exist. They are not interchangeable.

- **Run A**: Synthea Massachusetts, seed 42. 679 patients, 541,229 Silver rows.
  Source of every result in phase0_hypertension_control.md, phase3_validation.md,
  phase4_ci.md, phase4_external.md, phase5_forecast.md. Superseded.
- **Run B**: Synthea Massachusetts, seed 2027. 17,239 patients, 13,037,314 Silver
  rows. Source of reports/data_quality.md (commit a786c40), the Phase 2 cohort,
  prediction dataset and leakage checks (reports/phase2_checks.md), and the
  Phase 3 validation (reports/phase3_runb.md).

### Run B provenance (recovered from synth15k/output/metadata)

| Field | Value |
|---|---|
| Run ID | f19f2099-3433-456b-a947-9f77abd3b15e |
| Seed | 2027 |
| State | Massachusetts |
| Requested population | 15,000 living patients |
| Patients generated | 17,239 total (living and deceased) |
| Synthea version | 50de149 |
| Java | 17.0.21.1 |
| Reference date | 2026-12-19 |
| Config | synth15k/synthea.properties |
| Threads | 8 (thread_pool_size -1, auto) |
| Run time | 2,432 seconds |
| Modules | all (*) |

Two runs occurred on 2026-12-19 (09:04:35Z and 10:31:37Z), both seed 2027,
Massachusetts, 15,000 requested. The first produced 17,238 patients and was
discarded. The second produced 17,239 and is the sole source of Bronze
(file count matches exactly).

Reproducible from: seed 2027, state Massachusetts, population 15000,
config synth15k/synthea.properties, Synthea 50de149, Java 17.0.21.1.

Run B is 25.4x the patients and 24.1x the rows of Run A. Phases 0 to 2 are
complete on Run B. Phase 3 is complete on Run B for grouped cross-validation and
the temporal split. **Not yet re-run on Run B:** external validation (California
at Run B scale) and the Phase 5 forecast. Results for those in this document are
Run A and are superseded pending re-run.

Status: Phase 0 waived in part. Phase 1 met on Run B except the UCUM criterion,
which is not met as written. Phase 2 complete on Run B (17 of 17 checks pass).
Phase 3 complete on Run B except external validation. Thresholds are proposed and
pending sign-off. No pass criteria exist for Phase 3. Nothing here is clinically
signed off.

Waiver scope: the pipeline is built and tested on Synthea output only. No patient
data, no clinician review, no clinical deployment. Nothing here supports clinical
use.

## Phase 0: Scoping

| Exit criterion (framework Section 9) | Status | Evidence |
|---|---|---|
| Signed clinical question | Waived | No clinician has signed off. Question: next-visit hypertension control. |
| Defined outcome | Met (definition only) | Controlled at visit k+1: SBP < 130 and DBP < 80 mm[Hg] (2017 ACC/AHA target, from the AAFP summary). Definition fixed; not validated on this cohort. |
| Data access agreement | Not applicable | Synthetic data only. |

Cohort: Run A 138 of 679 patients (20%). Run B 3,997 of 17,239 patients (23.2%).

Model artefact note: v0.2.0 (commit 8bd58d1) refits the **diabetes** model on
Run B. It is not evidence for the hypertension outcome above. scikit-learn is
pinned to 1.9.0 (0d4cc27) to match the version that pickled the models.

## Phase 1: Data foundation (Run B)

| Exit criterion | Status | Evidence |
|---|---|---|
| Data quality report | Met | reports/data_quality.md, Run B, commit a786c40 |
| Mapping coverage above agreed threshold | Met, with documented exception | LOINC coverage 99.9985% of 12,615,820 measured rows. Exception: 190 rows across 3 SNOMED-only display names, flagged unmapped_loinc;missing_ucum_unit and routed to review. |

### Volume and time

- Rows: 13,037,314 (parents 8,946,303; components 4,091,011; panel containers 421,494)
- Patients: 17,239 (15,000 living target; 2,239 deceased)
- Distinct LOINC codes: 302
- Effective time (UTC): 1916-07-23 06:00:11 to 2026-12-19 14:35:36
- Patients without a birth date: 0

### Proposed thresholds, pending sign-off

- LOINC coverage, measured rows: at least 99%. Result 99.9985%. Met.
- Numeric rows with UCUM unit: 100%, excluding documented exceptions. Result
  99.9976%, with 190 exception rows. **Not met as written** - the report prints
  "no". Requires explicit sign-off of the exception, or a revised threshold.
- Rows with encounter reference: 100%. Result 100.0000%. Met.
- Orphan component rows: 0. Result 0. Met.
- Rows dated before birth (local date): 0. Result 0. Met.

### Unmapped rows for review

190 rows, 3 distinct display names:

| display | rows |
|---|---|
| Position of body and posture (observable entity) | 64 |
| Cobb angle (observable entity) | 63 |
| Risser sign (finding) | 63 |

### QC flags

ok 12,611,752 | panel_container 421,494 | duplicate 3,878 |
unmapped_loinc;missing_ucum_unit 190. These sum to 13,037,314.

### Duplicates

- Repeat measurements (patient, time, code, value, coded value): 3,878 rows,
  kept and flagged duplicate, not deleted.
- Duplicate groups: 3,878. Within one encounter: 3,739.
  **Spanning encounters: 139.** Checked in Phase 2 (see check 15 below).

### Plausibility, and a bound change between runs

Run B: 169 of 494,550 BP readings outside project bounds (0.0342%). This is
population-wide, not cohort-level. Bounds: 8480-6 (50.0, 260.0);
8462-4 (30.0, 160.0). The bounds are project assumptions, not guideline values.

Run A used a 50 mm[Hg] diastolic floor and flagged 54 readings below it in 7
patients for physiology review. **Run B's diastolic floor is 30.** That change is
undocumented and unsigned. In the Run B hypertension cohort, readings with
DBP < 50 are kept and reported for review (2,055 readings in 158 patients).
No proposed threshold covers plausibility. One is needed.

## Data handling decisions

- Panel parents are kept as containers (panel_container). Components are separate
  rows linked by parent_id. Containers are excluded from measured-row denominators
  (13,037,314 - 421,494 = 12,615,820).
- Repeat measurements are kept and flagged duplicate. 3,739 of 3,878 groups sit
  within one encounter; 139 do not.
- Timestamps are compared by local calendar date for birth checks and converted
  to UTC for ordering.
- eGFR: only the indexed unit (mL/min/{1.73_m2}) is used in features. Run A
  excluded 1,870 unindexed rows. Run B count not measured.
- Glucose appears under two LOINC codes (blood, serum). They are not merged.
  Re-verify against the 302 codes in Run B.
- Antihypertensive attribution is centralized in `is_antihypertensive`
  (`extract_clinical.py`). Sacubitril/valsartan (Entresto, an ARNI, indicated for
  HFrEF) is excluded. `build_dataset.py` and `leakage_checks.py` both use it.
- Unit harmonization (framework Section 4.4) is implemented in
  `harmonize_units.py`, producing `observations_harmonized.parquet`, which
  `build_dataset.py` reads.
- **Timezone artifact**: Synthea used the host JVM's default timezone (Tehran,
  +03:30/+04:30) instead of US Eastern (-05:00/-04:00). Raw FHIR bundles carry
  Tehran offsets. The wall-clock dates are internally consistent for each
  patient's lifespan because Synthea's internal date logic and its export
  formatting both use the same JVM timezone. UTC conversion shifts instants by
  ~8 hours relative to a US Eastern rendering, but preserves ordering and
  relative intervals. Age, days-since-first-visit, and encounter grouping are
  unaffected.
- **Historical dates and deceased patients**: The 1916 minimum effective time is
  not an anomaly. exporter.years_of_history=10 retains the last 10 years of
  *each patient's* simulated life, measured from the end of that patient's
  record. A patient who died around 1926 has observations exported from 1916
  onward. This also explains the patient count: 15,000 was the living-patient
  target; the generator continued until that many survived, keeping the 2,239
  deceased patients as well.
- **Physiology engine disabled**: physiology.generators.enabled=false and
  physiology.state.enabled=false. BP values come from module-defined
  distributions, not a continuous physiological model. This strengthens the
  caveat that predictability findings are properties of the module logic, not
  of hypertension physiology.

## Phase 2: Preprocessing (Run B - complete)

### Cohort build

- Hypertensive patients (SNOMED 59621000): **3,997** (23.2% of 17,239)
- BP readings in cohort: 201,218
- Implausible readings (excluded): 85
- No encounter (excluded): 0
- DBP < 50 (kept, review): 2,055 readings in 158 patients
- Visits with paired SBP+DBP: 99,145
- Visit-level control rate: 44.2%
- Latest-visit control rate: 40.9% (n=3,997)
- Antihypertensive requests (all patients, before the Entresto exclusion is
  applied downstream): 205,514 across 5,511 patients.

### Prediction dataset

- Prediction rows (visit k with a visit k+1): **95,148**
- Patients: 3,997
- Base rate, control at k+1: 44.5%
- Visits missing BMI / eGFR before k: 74 / 3,787

### Leakage checks (17/17 PASS)

Source: reports/phase2_checks.md, produced by `src/leakage_checks.py`. Each check
recomputes its value from the Silver tables, independent of the build code.

| Check | Result | Detail |
|---|---|---|
| bmi_time <= as_of | PASS | 0 violations |
| egfr_time <= as_of | PASS | 0 violations |
| last_antihtn_time <= as_of | PASS | 0 violations |
| label_time > as_of | PASS | 0 violations |
| label_time is the next visit | PASS | 0 mismatches |
| label equals next visit's control status | PASS | 0 mismatches |
| current-visit SBP/DBP/status match visit table | PASS | 0 mismatches, 0 unmatched rows |
| history means use visits up to as_of only | PASS | 0 mismatches |
| medication count uses requests authored up to as_of | PASS | 0 mismatches |
| last medication time present iff count > 0 | PASS | 0 inconsistent rows |
| one row per patient and as_of | PASS | 0 duplicate (patient, as_of) rows |
| visit_idx >= 1 and days_since_first >= 0 | PASS | 0 violations |
| labels are binary | PASS | 0 non-binary labels |
| no missing sbp, dbp or label | PASS | 0 missing values |
| no cross-encounter duplicate visits | PASS | 0 identical readings in different encounters at one instant |
| age computed as of visit k | PASS | 0 mismatches |
| dataset hash matches manifest | PASS | hash matches |

**Overall: PASS (0 failed)**

The 139 cross-encounter duplicate groups flagged in the data quality report do
not materialize as duplicate visits in the model dataset (check 15, 0 found).
This is one leakage check among 17, not a proof that all leakage risk is closed.

### Model run on the validated dataset

`predict_next_visit.py` now reads `model_dataset.parquet`, the dataset the 17
checks validate (commit f95d447). Before this change it built its own dataset
from `observations.parquet` and the old antihypertensive pattern. Results were
identical to the earlier standalone build at the printed precision.

Grouped 5-fold by patient, mean (sd) across folds. 95,148 rows, 3,997 patients.

| Model | AUC | Accuracy |
|---|---|---|
| Logistic regression (full) | 0.967 (0.003) | 0.903 (0.007) |
| Persistence (hard 0/1) | 0.895 (0.006) | 0.897 (0.006) |

Ablation (grouped 5-fold):

| Feature set | AUC | Accuracy |
|---|---|---|
| current BP only | 0.962 (0.003) | 0.894 |
| + controlled, visit index | 0.963 (0.003) | 0.898 |
| + BP history | 0.967 (0.003) | 0.902 |
| + medications | 0.967 (0.003) | 0.902 |
| + BMI, eGFR, age (full) | 0.967 (0.003) | 0.903 |

Largest standardized coefficients (fit on all rows): dbp_mean_hist -2.391,
dbp -1.399, sbp -0.987, controlled +0.449, sbp_mean_hist +0.329. BMI, eGFR, age,
medication count, days since first visit and visit index are all below 0.11 in
absolute value.

The ablation shows where the lift comes from: BP history adds about +0.004 AUC
over current BP and the controlled flag. Medications, BMI, eGFR and age add about
0. The paired test in Phase 3 below supersedes the earlier "not yet tested" status
for the full vs BP-only and full vs persistence comparisons.

Imputer medians are fit per training fold: verified by code inspection
(`SimpleImputer` sits inside the pipeline fitted on the training rows only). Not
covered by an automated check. `phase3_runb.py` uses the same structure.

## Phase 3: Validation (Run B - complete except external validation)

Source: reports/phase3_runb.md, produced by `src/phase3_runb.py` (1,000
patient-level bootstrap resamples, seed 42, percentile 95% intervals). The script
refuses to run if `model_dataset.parquet` does not match `model_manifest.json`;
the hash matched. Dataset: 95,148 rows, 3,997 patients.

**No pass criteria are defined for Phase 3.** The results below are descriptive.
Whether any difference is large enough to matter has not been decided and needs a
proposed practical-significance threshold before sign-off.

Models compared on identical rows:

- **full**: logistic regression, 11 features.
- **bp_only**: logistic regression, current SBP and DBP.
- **persistence**: P(control at k+1 | status at k), estimated on training rows
  only. A two-valued probability, so AUC has ties and ECE is a calibration of two
  points. Thresholded at 0.5 it repeats the current status.

### A. Grouped 5-fold by patient (pooled out-of-fold predictions)

Base rate of label = 1: 0.445.

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.903 (0.896 to 0.909) | 0.070 (0.066 to 0.075) | 0.967 (0.963 to 0.971) | 0.005 (0.004 to 0.009) |
| bp_only | 0.894 (0.887 to 0.901) | 0.076 (0.072 to 0.081) | 0.962 (0.957 to 0.966) | 0.003 (0.002 to 0.008) |
| persistence | 0.897 (0.889 to 0.903) | 0.093 (0.087 to 0.099) | 0.891 (0.882 to 0.900) | 0.007 (0.006 to 0.017) |

Paired differences on the same resampled rows. Accuracy and AUC: positive favours
the first model. Brier and ECE: negative favours the first model.

| First minus second | Accuracy | Brier | AUC | ECE |
|---|---|---|---|---|
| full - persistence | 0.006 (0.004 to 0.008) | -0.023 (-0.024 to -0.021) | 0.076 (0.070 to 0.083) | -0.002 (-0.011 to 0.001) |
| full - bp_only | 0.009 (0.006 to 0.011) | -0.006 (-0.007 to -0.005) | 0.006 (0.005 to 0.006) | 0.002 (-0.003 to 0.005) |
| bp_only - persistence | -0.002 (-0.005 to 0.000) | -0.016 (-0.018 to -0.014) | 0.070 (0.065 to 0.077) | -0.004 (-0.012 to -0.000) |

The persistence AUC here (0.891) is computed on pooled out-of-fold predictions. The
Phase 2 figure (0.895) is a mean of per-fold AUCs on hard predictions. The
difference is an aggregation difference, not a change in the model.

### B. Temporal split

Cutoff 2024-02-22 03:44:15 UTC (80th percentile of as_of). Train: rows with
label_time before the cutoff, 72,936 rows, 3,997 patients. Test: as_of at or after
the cutoff, 19,030 rows, 3,157 patients, base rate 0.479. **All 3,157 test
patients also appear in training**: a time split cannot hold patients out.

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.899 (0.885 to 0.911) | 0.072 (0.064 to 0.080) | 0.967 (0.960 to 0.973) | 0.011 (0.008 to 0.019) |
| bp_only | 0.887 (0.873 to 0.901) | 0.079 (0.071 to 0.088) | 0.960 (0.952 to 0.967) | 0.004 (0.004 to 0.013) |
| persistence | 0.893 (0.878 to 0.905) | 0.096 (0.086 to 0.107) | 0.893 (0.877 to 0.905) | 0.008 (0.003 to 0.020) |

| First minus second | Accuracy | Brier | AUC | ECE |
|---|---|---|---|---|
| full - persistence | 0.006 (0.003 to 0.010) | -0.024 (-0.028 to -0.021) | 0.074 (0.067 to 0.083) | 0.003 (-0.007 to 0.012) |
| full - bp_only | 0.012 (0.007 to 0.016) | -0.007 (-0.009 to -0.006) | 0.007 (0.005 to 0.009) | 0.008 (-0.002 to 0.011) |
| bp_only - persistence | -0.005 (-0.010 to -0.001) | -0.017 (-0.020 to -0.013) | 0.068 (0.061 to 0.075) | -0.005 (-0.012 to 0.007) |

### Within current control status (grouped 5-fold)

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 42,195 | 2,419 | full | 0.893 (0.883 to 0.902) | 0.076 (0.070 to 0.082) | 0.881 (0.869 to 0.891) |
| controlled | 42,195 | 2,419 | bp_only | 0.885 (0.875 to 0.895) | 0.082 (0.075 to 0.088) | 0.860 (0.847 to 0.873) |
| controlled | 42,195 | 2,419 | persistence | 0.886 (0.875 to 0.895) | 0.101 (0.094 to 0.109) | 0.479 (0.449 to 0.510) |
| uncontrolled | 52,953 | 3,313 | full | 0.911 (0.904 to 0.917) | 0.065 (0.061 to 0.070) | 0.884 (0.874 to 0.894) |
| uncontrolled | 52,953 | 3,313 | bp_only | 0.902 (0.894 to 0.909) | 0.072 (0.068 to 0.077) | 0.862 (0.851 to 0.872) |
| uncontrolled | 52,953 | 3,313 | persistence | 0.905 (0.898 to 0.912) | 0.086 (0.080 to 0.092) | 0.481 (0.454 to 0.507) |

Persistence is constant within a status, so its within-status AUC is about 0.5 by
construction. The 0.48 values are a pooling artifact: each fold uses slightly
different training rates. The temporal split shows exactly 0.500.

### Transition rows

Rows where the next status differs from the current one. Observed
P(control at k+1 | controlled at k) = 0.886 and P(control at k+1 | uncontrolled at
k) = 0.095, so thresholded persistence repeats the current status and scores 0 on
transition rows by construction.

| Evaluation | Transition rows | Patients | Model | Accuracy on transition rows | Accuracy on stable rows |
|---|---|---|---|---|---|
| Grouped 5-fold | 9,844 of 95,148 (10.3%) | 1,781 | full | 0.197 (0.182 to 0.210) | 0.984 (0.982 to 0.986) |
| Grouped 5-fold | | | bp_only | 0.236 (0.223 to 0.251) | 0.970 (0.967 to 0.973) |
| Grouped 5-fold | | | persistence | 0.000 | 1.000 |
| Temporal | 2,040 of 19,030 (10.7%) | 705 | full | 0.199 (0.171 to 0.228) | 0.983 (0.979 to 0.987) |
| Temporal | | | bp_only | 0.207 (0.184 to 0.231) | 0.969 (0.964 to 0.974) |
| Temporal | | | persistence | 0.000 | 1.000 |

### Calibration, full model

Grouped 5-fold: ECE 0.0052. Every decile gap is at most 0.014 (largest at deciles
5 and 6). Distinct patients per decile range from 447 to 1,527.

Temporal split: ECE 0.0113. Distinct patients per decile range from 262 to 673.

| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |
|---|---|---|---|---|---|
| 1 | 1,903 | 542 | 0.001 | 0.003 | 0.002 |
| 2 | 1,903 | 608 | 0.008 | 0.006 | 0.002 |
| 3 | 1,903 | 673 | 0.034 | 0.032 | 0.002 |
| 4 | 1,903 | 649 | 0.114 | 0.079 | 0.035 |
| 5 | 1,903 | 591 | 0.291 | 0.289 | 0.002 |
| 6 | 1,903 | 606 | 0.622 | 0.581 | 0.041 |
| 7 | 1,903 | 523 | 0.864 | 0.845 | 0.019 |
| 8 | 1,903 | 429 | 0.960 | 0.968 | 0.008 |
| 9 | 1,903 | 318 | 0.990 | 0.989 | 0.001 |
| 10 | 1,903 | 262 | 0.999 | 0.999 | 0.001 |
| all | 19,030 | 3,157 | | | ECE 0.0113 |

Reliability diagram: reports/phase3_runb_reliability.png. Run A temporal ECE was
0.014, so the Run B value is comparable.

### What the Run B evidence supports

1. **Full vs persistence.** The full model is more accurate by a small margin
   (+0.006, interval 0.004 to 0.008; temporal +0.006, 0.003 to 0.010). Brier and
   AUC differences are larger, but persistence is a two-valued score, so those
   gaps overstate the practical advantage. Accuracy is the fairer comparison.
2. **Full vs BP-only.** The full model is better on accuracy (+0.009), Brier
   (-0.006) and AUC (+0.006), all with intervals excluding 0, and the temporal split
   agrees (+0.012, -0.007, +0.007). On Run A this interval included zero. The Run B
   difference is measurable because of the sample size (95,148 rows) but small. The
   ablation attributes it to BP history, not to medications, BMI, eGFR or age.
3. **BP-only vs persistence.** BP-only is not more accurate than persistence
   (-0.002, interval -0.005 to 0.000; temporal -0.005, -0.010 to -0.001). It is
   better on Brier and AUC only.
4. **Transitions.** Only about 10% of rows are transitions, and the models identify
   about 20% of them at the 0.5 threshold (full 0.197, BP-only 0.236). The full
   model's overall accuracy lead comes from stable rows. Neither model is shown to
   usefully predict a change in control status. BP-only is higher on transitions
   and lower on stable rows, which is a threshold trade-off, not a real difference
   in ability.
5. **Ranking within status.** Given current status, the full model ranks who will
   change status with AUC about 0.88 (BP-only about 0.86). This is largely
   regression to the mean from BP values and history, not a clinical signal.
6. **Calibration.** Good on grouped CV (ECE 0.005) and acceptable on the temporal
   split (ECE 0.011), with mild over-prediction in temporal deciles 4 and 6 (gaps
   0.035 and 0.041). Full and BP-only ECE are not distinguishable (paired
   differences include 0).
7. All of this describes Synthea module logic (physiology engine disabled), not
   hypertension physiology.

### Caveats specific to Phase 3

- Intervals resample patients, not rows, and describe sampling of patients in this
  one simulated cohort. They do not describe uncertainty about real populations.
- Out-of-fold predictions come from five fitted models and the bootstrap does not
  refit models, so the intervals omit training-set variability and are narrower
  than the full uncertainty.
- ECE intervals are biased upward when the true gap is near zero, so a point
  estimate can sit at or below its lower bound. Brier is more stable for
  comparisons.
- Many comparisons are reported without multiplicity adjustment. Read the paired
  differences, not overlap of individual intervals.
- The temporal split reuses training patients (all 3,157 test patients).
- No practical-significance threshold or pass criterion is defined. Statistical
  exclusion of zero is not evidence that a difference matters.

## Superseded results (Run A - do not quote as current)

| Item | Run A value |
|---|---|
| Cohort | 138 of 679; 8,022 BP readings; 3,973 paired visits; 3,835 prediction rows |
| Control rates | visit-level 46.9%; latest-visit 45.7% (n=138); k+1 base rate 47.3% |
| AUC, 5-fold by patient | full 0.953 (sd 0.019); bp_only 0.951 (0.022); persistence 0.878 (0.034) |
| Phase 2 checks | 15 of 15 PASS, 3,835 rows, 138 patients |
| Temporal split | train 2,955 rows; test 767 rows; 112 test patients; full ECE 0.014 |
| External, California | 917 rows, 48 patients, base rate 38.6%; full AUC 0.980, Brier 0.053, ECE 0.010 |
| CI, California | 1,000 patient-level resamples, seed 42, 48 patients. full ECE 0.010 (0.007-0.043); bp_only 0.014 (0.009-0.041); persistence 0.080 (0.045-0.128). Paired AUC full minus bp_only +0.003 (-0.000 to +0.006), includes zero. |
| Phase 5 criteria | MAE below persistence; coverage in (0.85, 0.95). Proposed, pending sign-off. Results not reviewed in this closure. |

### Run A conclusions and their Run B status

1. Full beats persistence on AUC (Run A CI 0.956-0.991 vs 0.860-0.951). Run B
   agrees on direction (paired AUC +0.076) with the caveat that persistence is a
   two-valued score. Accuracy gain is small (+0.006).
2. Run A: full not shown to beat BP-only (paired AUC +0.003, -0.000 to +0.006).
   **Does not carry to Run B.** On Run B the difference is measurable but small
   (paired AUC +0.006, 0.005 to 0.006). The Run A result reflected low power
   (138 patients), not absence of an effect.
3. Run A: calibration met the proposed ECE <= 0.05 on California (upper bound
   0.043). Run B grouped-CV and temporal ECE are far below 0.05. California at Run
   B scale is not yet run, so external calibration is still a Run A statement.
4. Run A: persistence Brier = ECE = 0.080 because it was a hard 0/1 predictor.
   Run B persistence uses training-set probabilities, so Brier and ECE differ
   (Brier 0.093, ECE 0.007 on grouped CV).
5. California is a separate simulated population, not a real site. It tests
   transfer across simulated populations, which is weaker than an external
   clinical site.

## Open items (block sign-off, not engineering)

1. Glucose: confirm still exactly two LOINC codes among the 302 on Run B.
   eGFR: confirm still two units. Neither re-verified.
2. Unindexed eGFR row count on Run B. `build_dataset.py` filters to the indexed
   unit (mL/min/{1.73_m2}); the number of excluded unindexed rows is not measured.
   Note that 3,787 of 95,148 prediction rows have no eGFR before visit k.
3. Diastolic plausibility floor 50 -> 30: justify and sign off, or restore. Run A
   flagged 54 readings below 50 in 7 patients; Run B keeps 2,055 in 158 (code:
   `PLAUSIBLE` in `hypertension_control.py`, review threshold `LOW_DBP_REVIEW` 50).
4. UCUM criterion: sign off the 190 exception rows or revise the threshold.
5. Practical-significance threshold and pass criteria for Phase 3: define the
   smallest gain in accuracy or Brier over persistence and over BP-only that
   would count as useful. Currently none exists.
6. A California counterpart at Run B scale, for external validation (tracked in
   Next below).

Resolved and removed from this list: hypertension cohort size on Run B
(measured: 3,997 of 17,239, 23.2%); paired and bootstrap comparison on Run B
(Phase 3).

## Known limitations carried forward

- Synthea is a simulator. BP dynamics and control rates are not validated against
  real populations. The physiology engine was disabled; BP comes from module
  distributions.
- Treatment effects are not identifiable: no cohort patient has visits between
  diagnosis and first antihypertensive request, so there is no untreated
  hypertensive period. Of 198 patients with a request, 47 had their first request
  before diagnosis (Run A figures). An earlier before/after comparison reflected
  pre-diagnosis visits and must not be reported as a treatment effect.
- Genotype data are not available. Synthea does not generate variants.
- No clinical outcomes are labelled for acute deterioration.
- 190 unmapped rows remain outside the LOINC map.
- 139 duplicate groups span encounters (but do not form duplicate visits in the
  model dataset).
- Timestamps carry Tehran offsets (+03:30/+04:30) due to the host JVM timezone.
  Internally consistent; not a US Eastern rendering.
- The model's lift over simple baselines is small, and its ability to predict
  changes in control status is weak (about 20% of transitions at the 0.5
  threshold). See Phase 3.

## Next

- External validation: California cohort at Run B scale (needs a Synthea run and
  parse), evaluated with the same script and patient-level bootstrap.
- Re-run the Phase 5 forecast on Run B. Until then, Phase 5 describes Run A.
- Decide whether a transition-focused target is more useful than next-visit
  status: change in SBP or DBP, loss of control among controlled patients, or
  time to control. Current results show next-visit status is mostly persistence
  plus regression to the mean.
- Propose pass criteria with a practical-significance threshold.
- Resolve open items 1 to 4.

## Corrections to earlier documents

- The previous closure draft described Run A while citing Run B's data quality
  report. Its LOINC figure (99.9994%), UCUM figure (99.9991%), 3 unmapped rows
  and 99 duplicates were all Run A values.
- It stated all duplicates occur within one encounter. True for Run A, false for
  Run B: 139 groups span encounters.
- It stated the UCUM criterion was met. Run B reports "no".
- It stated the California cohort (224 patients) was staged but not parsed.
  California was parsed: phase4_external.md reports 917 rows, 48 patients.
- phase0_hypertension_control.md Section 8 lists "California cohort" and
  "External validation" as not done. Both were completed in phase4_external.md.
- Run B provenance was initially unrecorded. Recovered from
  synth15k/output/metadata: seed 2027, Massachusetts, Synthea 50de149.
- The 1916 minimum effective time was initially unexplained. Resolved:
  years_of_history=10 applied per-patient; deceased patients yield old dates.
- The folder label "15k" vs count 17,239 was initially flagged as inconsistent.
  Resolved: 15,000 is the living-patient target; 2,239 deceased are retained.
- An earlier draft of this document said "The leakage risk is closed with
  evidence". Narrowed to the specific finding: no duplicate visits materialize
  in the model dataset.
- Until commit f95d447, the Run B model results were produced by a script that
  built its own dataset (unharmonized observations, Entresto still counted),
  not the dataset the 17 checks validate. Re-run on the validated dataset; the
  printed results did not change.
- The previous draft said the gaps over persistence and over BP-only were
  "not yet tested" and described the extra features as adding at most 0.005 AUC.
  Tested in Phase 3: the full model beats BP-only by a small, measurable margin
  (paired AUC +0.006), attributed to BP history. The Run A statement that the full
  model is not shown to beat BP-only does not carry to Run B.
