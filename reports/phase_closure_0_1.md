# Phase 0 to 5 closure (synthetic data)

## Run lineage - read first

Three Synthea cohorts and two Silver builds matter here. They are not interchangeable.

- **Run A**: Synthea Massachusetts, seed 42. 679 patients, 541,229 Silver rows.
  Source of every result in phase0_hypertension_control.md, phase3_validation.md,
  phase4_ci.md, phase4_external.md, phase5_forecast.md. Superseded.
- **Run B**: Synthea Massachusetts, seed 2027. 17,239 patients, 13,037,314 Silver
  rows. Source of reports/data_quality.md (commit a786c40), the Phase 2 cohort,
  prediction dataset and leakage checks (reports/phase2_checks.md), and the
  Phase 3 validation (reports/phase3_runb.md). Training cohort for all models.
- **California cohort**: Synthea California, seed 2028, 6,747 patients. External
  test cohort for Phase 3 (reports/phase3_external.md). About 39% of Run B's
  patient count. Never used for fitting.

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
| Command | `java -jar ..\synthea-with-dependencies.jar -p 15000 -s 2027 Massachusetts`, run from `synth15k` |

Two runs occurred on 2026-12-19 (09:04:35Z and 10:31:37Z), both seed 2027,
Massachusetts, 15,000 requested. The first produced 17,238 patients and was
discarded. The second produced 17,239 and is the sole source of Bronze
(file count matches exactly).

Reproducible from: seed 2027, state Massachusetts, population 15000,
config synth15k/synthea.properties, Synthea 50de149, Java 17.0.21.1. Note that
provider assignment depends on a time-based clinician seed, so regeneration
will not be identical patient for patient.

### California cohort provenance (from output/metadata)

| Field | Value |
|---|---|
| Run ID | b898dba1-e018-48f5-b65f-a9b94011fc5f |
| Seed | 2028 |
| clinicianSeed | 1797791703088 |
| State | California |
| Requested population | 6,000 living patients |
| Patients generated | 6,747 total (6,000 living, 747 deceased) |
| Synthea version | 50de149 |
| Reference date | 2026-12-20 |
| Run time | 811 seconds |
| Modules | all (*) |
| Command | `java -jar ..\synthea-with-dependencies.jar -p 6000 -s 2028 California`, run from `synthca6k` with a copy of synth15k/synthea.properties in that folder |

Why 6,000 and not 15,000: a first attempt at 15,000 stopped with a disk-full error
at patient 12,985 after writing 39.2 GB. The partial output was deleted and not
used. A full run needed roughly 52 GB. 6,000 fit in the free space.

**Settings check:** the California metadata carries fewer fields than Run B's, so
equality of settings cannot be read from metadata. A Compare-Object of
synth15k/synthea.properties against Synthea's default properties returned no
differences, so no generation-affecting setting was changed in either run. The
comparison used the source-tree resource, not the copy embedded in the jar. Both
runs used the same jar, command shape and machine.

Bronze: the output folder held 6,749 files, being 6,747 patient bundles plus
hospitalInformation and practitionerInformation. The two non-patient files were
moved out so Bronze holds 6,747 patient files, matching Run B (17,239 files for
17,239 patients).

### Status

Run B is 25.4x the patients and 24.1x the rows of Run A. Phases 0 to 2 are
complete on Run B. Phase 3 is complete on Run B: grouped cross-validation,
temporal split, and external validation on the California cohort. The transition
analysis (Phase 3b) and the Phase 5 BP forecast have been re-run on Run B with
California as external test; both are exploratory (see below). phase4_ci.md and
phase4_external.md are Run A and are replaced by phase3_runb.md and
phase3_external.md.

Status: Phase 0 waived in part. Phase 1 met on Run B except the UCUM criterion,
which is not met as written. Phase 2 complete on Run B and on the California
cohort (17 of 17 checks pass on each). Phase 3 complete on Run B and California;
Phase 3b (transitions) and Phase 5 (forecast) run on both but exploratory.
Thresholds are proposed and pending sign-off. No pass criteria exist for
Phase 3. Nothing here is clinically signed off.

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
California 1,433 of 6,747 patients (21.2%).

Model artefact note: v0.2.0 (commit 8bd58d1) refits the **diabetes** model on
Run B. It is not evidence for the hypertension outcome above. scikit-learn is
pinned to 1.9.0 (0d4cc27) to match the version that pickled the models.

## Phase 1: Data foundation (Run B)

| Exit criterion | Status | Evidence |
|---|---|---|
| Data quality report | Met | reports/data_quality.md, Run B, commit a786c40 |
| Mapping coverage above agreed threshold | Met, with documented exception | LOINC coverage 99.9985% of 12,615,820 measured rows. Exception: 190 rows across 3 SNOMED-only display names, flagged unmapped_loinc;missing_ucum_unit and routed to review. |

The data quality report (data_quality.py) has **not** been run on the California
cohort. Phase 1 criteria are assessed for Run B only.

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
  excluded 1,870 unindexed rows. On Run B, harmonize_units rejected 56,018 of
  239,927 eGFR rows; that is a population-wide count, not a cohort exclusion.
  The cohort-level and California counts are not measured.
- Glucose appears under four LOINC codes: 2339-0 (blood, mass/volume), 2345-7
  (serum or plasma, mass/volume), 25428-4 (urine, presence, test strip) and
  5792-7 (urine, mass/volume, test strip). Run B row counts: 153,816, 97,475,
  112,682 and 112,572 (total 476,545). Display names were read from the data. They are not merged, and no model feature uses glucose.
- Antihypertensive attribution is centralized in `is_antihypertensive`
  (`extract_clinical.py`). Sacubitril/valsartan (Entresto, an ARNI, indicated for
  HFrEF) is excluded. `build_dataset.py` and `leakage_checks.py` both use it.
  The California medication list contains no sacubitril/valsartan.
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
  unaffected. The California cohort was generated on the same machine.
- **Historical dates and deceased patients**: The 1916 minimum effective time is
  not an anomaly. exporter.years_of_history=10 retains the last 10 years of
  *each patient's* simulated life, measured from the end of that patient's
  record. A patient who died around 1926 has observations exported from 1916
  onward. This also explains the patient count: 15,000 was the living-patient
  target; the generator continued until that many survived, keeping the 2,239
  deceased patients as well. California: 6,000 living target, 747 deceased.
- **Physiology engine disabled**: physiology.generators.enabled=false and
  physiology.state.enabled=false (as set in synth15k/synthea.properties). BP
  values come from module-defined distributions, not a continuous physiological
  model. This strengthens the caveat that predictability findings are properties
  of the module logic, not of hypertension physiology. Whether this setting was
  applied to the California run is not verified (see California provenance).

## Phase 2: Preprocessing (Run B and California)

### Cohort build

| | Run B | California |
|---|---|---|
| Patients | 17,239 | 6,747 |
| Hypertensive patients (SNOMED 59621000) | 3,997 (23.2%) | 1,433 (21.2%) |
| BP readings in cohort | 201,218 | 67,240 |
| Implausible readings (excluded) | 85 | 8 |
| No encounter (excluded) | 0 | 0 |
| DBP < 50 (kept, review) | 2,055 readings in 158 patients | 953 readings in 66 patients |
| Visits with paired SBP+DBP | 99,145 | 33,207 |
| Visit-level control rate | 44.2% | 41.9% |
| Latest-visit control rate | 40.9% (n=3,997) | 41.7% (n=1,433) |
| Medication requests | 868,244 | 293,079 |
| Antihypertensive requests (before Entresto exclusion downstream) | 205,514 across 5,511 patients | 68,494 across 1,934 patients |

### Prediction dataset

| | Run B | California |
|---|---|---|
| Prediction rows (visit k with a visit k+1) | **95,148** | **31,774** |
| Patients | 3,997 | 1,433 |
| Base rate, control at k+1 | 44.5% | 42.2% |
| Visits missing BMI / eGFR before k | 74 / 3,787 | not recorded here |

### Leakage checks (17/17 PASS on both cohorts)

Source: reports/phase2_checks.md, produced by `src/leakage_checks.py`. Each check
recomputes its value from the Silver tables, independent of the build code. The
table below is Run B. California printed the same 17 checks, all PASS with zero
violations, over 31,774 rows and 1,433 patients.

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

The 139 cross-encounter duplicate groups flagged in the Run B data quality report
do not materialize as duplicate visits in the model dataset (check 15, 0 found).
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
0. The paired tests in Phase 3 below supersede the earlier "not yet tested"
status for the full vs BP-only and full vs persistence comparisons.

Imputer medians are fit per training fold: verified by code inspection
(`SimpleImputer` sits inside the pipeline fitted on the training rows only). Not
covered by an automated check. `phase3_runb.py` and `phase3_external.py` use the
same structure; the external script fits on all of Run B and refits nothing on
California.

## Phase 3: Validation (complete)

Sources: reports/phase3_runb.md (`src/phase3_runb.py`) and
reports/phase3_external.md (`src/phase3_external.py`). Both use 1,000
patient-level bootstrap resamples, seed 42, percentile 95% intervals. Both scripts
refuse to run if a dataset does not match its manifest; the hashes matched.
`phase3_external.py` also refuses if training and test datasets are identical or
share any patient; neither happened.

**No pass criteria are defined for Phase 3.** The results below are descriptive.
Whether any difference is large enough to matter has not been decided and needs a
proposed practical-significance threshold before sign-off.

Models compared on identical rows:

- **full**: logistic regression, 11 features.
- **bp_only**: logistic regression, current SBP and DBP.
- **persistence**: P(control at k+1 | status at k), estimated on training rows
  only. A two-valued probability, so AUC has ties and ECE is a calibration of two
  points. Thresholded at 0.5 it repeats the current status.

### A. Run B: grouped 5-fold by patient (pooled out-of-fold predictions)

95,148 rows, 3,997 patients. Base rate of label = 1: 0.445.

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

### B. Run B: temporal split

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

### C. External validation: California cohort

Models fitted on all of Run B (95,148 rows). Scored on the California cohort:
31,774 rows, 1,433 patients, base rate 0.422 (Run B 0.445). No patient appears in
both cohorts. Nothing was refit or recalibrated on California. Persistence rates
come from Run B.

| Model | Accuracy | Brier (lower is better) | AUC | ECE |
|---|---|---|---|---|
| full | 0.904 (0.893 to 0.916) | 0.068 (0.061 to 0.076) | 0.968 (0.961 to 0.974) | 0.006 (0.004 to 0.012) |
| bp_only | 0.899 (0.886 to 0.911) | 0.073 (0.065 to 0.081) | 0.963 (0.956 to 0.969) | 0.010 (0.006 to 0.017) |
| persistence | 0.902 (0.891 to 0.914) | 0.088 (0.079 to 0.097) | 0.899 (0.887 to 0.912) | 0.005 (0.002 to 0.017) |

| First minus second | Accuracy | Brier | AUC | ECE |
|---|---|---|---|---|
| full - persistence | 0.002 (-0.000 to 0.005) | -0.020 (-0.022 to -0.017) | 0.069 (0.061 to 0.076) | 0.001 (-0.010 to 0.007) |
| full - bp_only | 0.005 (0.002 to 0.008) | -0.005 (-0.006 to -0.003) | 0.005 (0.003 to 0.006) | -0.004 (-0.007 to 0.002) |
| bp_only - persistence | -0.003 (-0.007 to 0.001) | -0.015 (-0.018 to -0.012) | 0.064 (0.057 to 0.070) | 0.005 (-0.007 to 0.011) |

### Within current control status (accuracy, Brier, AUC)

Run B, grouped 5-fold:

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 42,195 | 2,419 | full | 0.893 (0.883 to 0.902) | 0.076 (0.070 to 0.082) | 0.881 (0.869 to 0.891) |
| controlled | 42,195 | 2,419 | bp_only | 0.885 (0.875 to 0.895) | 0.082 (0.075 to 0.088) | 0.860 (0.847 to 0.873) |
| controlled | 42,195 | 2,419 | persistence | 0.886 (0.875 to 0.895) | 0.101 (0.094 to 0.109) | 0.479 (0.449 to 0.510) |
| uncontrolled | 52,953 | 3,313 | full | 0.911 (0.904 to 0.917) | 0.065 (0.061 to 0.070) | 0.884 (0.874 to 0.894) |
| uncontrolled | 52,953 | 3,313 | bp_only | 0.902 (0.894 to 0.909) | 0.072 (0.068 to 0.077) | 0.862 (0.851 to 0.872) |
| uncontrolled | 52,953 | 3,313 | persistence | 0.905 (0.898 to 0.912) | 0.086 (0.080 to 0.092) | 0.481 (0.454 to 0.507) |

California, external:

| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |
|---|---|---|---|---|---|---|
| controlled | 13,308 | 855 | full | 0.888 (0.871 to 0.905) | 0.077 (0.066 to 0.089) | 0.874 (0.852 to 0.893) |
| controlled | 13,308 | 855 | bp_only | 0.884 (0.866 to 0.902) | 0.082 (0.070 to 0.094) | 0.855 (0.830 to 0.878) |
| controlled | 13,308 | 855 | persistence | 0.886 (0.869 to 0.904) | 0.101 (0.087 to 0.114) | 0.500 (0.500 to 0.500) |
| uncontrolled | 18,466 | 1,188 | full | 0.916 (0.903 to 0.927) | 0.062 (0.055 to 0.070) | 0.881 (0.866 to 0.895) |
| uncontrolled | 18,466 | 1,188 | bp_only | 0.909 (0.896 to 0.921) | 0.067 (0.060 to 0.076) | 0.859 (0.843 to 0.874) |
| uncontrolled | 18,466 | 1,188 | persistence | 0.913 (0.901 to 0.924) | 0.079 (0.070 to 0.089) | 0.500 (0.500 to 0.500) |

Persistence is constant within a status, so its within-status AUC is about 0.5 by
construction. The 0.48 values on Run B grouped CV are a pooling artifact: each fold
uses slightly different training rates. The temporal and external evaluations show
exactly 0.500.

### Transition rows

Rows where the next status differs from the current one. Observed
P(control at k+1 | controlled at k) = 0.886 in both Run B and California.
P(control at k+1 | uncontrolled at k) = 0.095 (Run B) and 0.087 (California). Both
sit on the persistence side of 0.5 in every evaluation, so thresholded persistence
repeats the current status and scores 0 on transition rows by construction.

| Evaluation | Transition rows | Patients | Model | Accuracy on transition rows | Accuracy on stable rows |
|---|---|---|---|---|---|
| Run B, grouped 5-fold | 9,844 of 95,148 (10.3%) | 1,781 | full | 0.197 (0.182 to 0.210) | 0.984 (0.982 to 0.986) |
| | | | bp_only | 0.236 (0.223 to 0.251) | 0.970 (0.967 to 0.973) |
| | | | persistence | 0.000 | 1.000 |
| Run B, temporal | 2,040 of 19,030 (10.7%) | 705 | full | 0.199 (0.171 to 0.228) | 0.983 (0.979 to 0.987) |
| | | | bp_only | 0.207 (0.184 to 0.231) | 0.969 (0.964 to 0.974) |
| | | | persistence | 0.000 | 1.000 |
| California, external | 3,119 of 31,774 (9.8%) | 626 | full | 0.181 (0.160 to 0.203) | 0.983 (0.979 to 0.986) |
| | | | bp_only | 0.217 (0.196 to 0.240) | 0.973 (0.968 to 0.978) |
| | | | persistence | 0.000 | 1.000 |

### Calibration, full model

- Run B grouped 5-fold: ECE 0.0052. Every decile gap is at most 0.014. Distinct
  patients per decile range from 447 to 1,527.
- Run B temporal: ECE 0.0113. Distinct patients per decile 262 to 673. Mild
  over-prediction in deciles 4 and 6 (mean predicted 0.114 vs observed 0.079, gap
  0.035; 0.622 vs 0.581, gap 0.041).
- California external: ECE 0.0056. Distinct patients per decile 125 to 541. The
  largest decile gap is 0.021 (decile 7: 0.751 predicted vs 0.730 observed), and
  there is no systematic direction.

Run B temporal calibration table:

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

California external calibration table:

| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |
|---|---|---|---|---|---|
| 1 | 3,178 | 361 | 0.000 | 0.002 | 0.001 |
| 2 | 3,177 | 499 | 0.004 | 0.007 | 0.003 |
| 3 | 3,177 | 536 | 0.016 | 0.016 | 0.000 |
| 4 | 3,178 | 515 | 0.051 | 0.040 | 0.011 |
| 5 | 3,177 | 541 | 0.133 | 0.136 | 0.003 |
| 6 | 3,177 | 528 | 0.375 | 0.379 | 0.003 |
| 7 | 3,178 | 475 | 0.751 | 0.730 | 0.021 |
| 8 | 3,177 | 387 | 0.932 | 0.928 | 0.004 |
| 9 | 3,177 | 254 | 0.990 | 0.981 | 0.009 |
| 10 | 3,178 | 125 | 0.999 | 0.998 | 0.002 |
| all | 31,774 | 1,433 | | | ECE 0.0056 |

Reliability diagram (Run B): reports/phase3_runb_reliability.png. Run A temporal
ECE was 0.014 and Run A California ECE was 0.010, so these values are comparable.

### What the Phase 3 evidence supports

1. **Full vs persistence.** The full model is more accurate by a small margin on
   Run B (+0.006, interval 0.004 to 0.008; temporal +0.006, 0.003 to 0.010). On
   California the accuracy difference is +0.002 and its interval includes 0
   (-0.000 to 0.005). Brier and AUC differences are larger and hold in all three
   evaluations, but persistence is a two-valued score, so those gaps overstate the
   practical advantage. Accuracy is the fairer comparison, and there the
   advantage is not established externally.
2. **Full vs BP-only.** The full model is better on accuracy, Brier and AUC with
   intervals excluding 0 in all three evaluations: Run B CV (+0.009, -0.006,
   +0.006), Run B temporal (+0.012, -0.007, +0.007), California external (+0.005,
   -0.005, +0.005). Direction and size are consistent across cohorts, with a
   somewhat smaller accuracy gain externally. On Run A this interval included
   zero; the Run A result reflected low power (138 patients). The ablation
   attributes the lift to BP history, not to medications, BMI, eGFR or age.
3. **BP-only vs persistence.** BP-only is not more accurate than persistence on
   Run B CV (-0.002, -0.005 to 0.000) or California (-0.003, -0.007 to 0.001), and
   is slightly less accurate on the Run B temporal split (-0.005, -0.010 to
   -0.001). It is better on Brier and AUC only.
4. **Transitions.** Only about 10% of rows are transitions, and the models identify
   about 18 to 24% of them at the 0.5 threshold (full 0.181 to 0.199, BP-only
   0.207 to 0.236). The full model's overall accuracy lead comes from stable rows
   (0.983 to 0.984 vs 0.969 to 0.973 for BP-only). Neither model is shown to
   usefully predict a change in control status. BP-only is higher on transitions
   and lower on stable rows, which is a threshold trade-off, not a real difference
   in ability.
5. **Ranking within status.** Given current status, the full model ranks who will
   change status with AUC about 0.87 to 0.88 (BP-only about 0.86), in Run B and
   California alike. This is largely regression to the mean from BP values and
   history, not a clinical signal.
6. **Calibration.** Good in all three evaluations (ECE 0.005 grouped CV, 0.011
   temporal, 0.006 external). The mild temporal over-prediction in two deciles did
   not appear on California. Full and BP-only ECE differences include 0 in every
   evaluation, so there is no calibration difference between them.
7. **Transfer.** Models fitted on Massachusetts, with no refitting, performed on
   the California cohort almost exactly as on Massachusetts. Because both cohorts
   come from the same Synthea modules, this shows the result is stable across
   simulated populations. It is expected from a shared generator and is not
   evidence about transfer to real clinical sites.
8. All of this describes Synthea module logic (physiology engine disabled as
   configured), not hypertension physiology.

### Caveats specific to Phase 3

- Intervals resample patients, not rows, and describe sampling of patients in these
  simulated cohorts. They do not describe uncertainty about real populations.
- Out-of-fold predictions come from five fitted models and the bootstrap does not
  refit models, so the intervals omit training-set variability and are narrower
  than the full uncertainty. The external intervals resample California patients
  only.
- ECE intervals are biased upward when the true gap is near zero, so a point
  estimate can sit at or below its lower bound. Brier is more stable for
  comparisons.
- Many comparisons are reported without multiplicity adjustment. Read the paired
  differences, not overlap of individual intervals.
- The temporal split reuses training patients (all 3,157 test patients).
- The California cohort is about 39% of Run B's size and a separate simulated
  population, not a real site. Run B's Synthea properties were compared with the
  Synthea default properties (Compare-Object, empty result): no setting differs,
  so California used the same effective settings. This compares against the
  resource in the source tree, not the copy embedded in the jar.
- No practical-significance threshold or pass criterion is defined. Statistical
  exclusion of zero is not evidence that a difference matters.

## Phase 3b: Transition targets (exploratory)

Source: reports/phase3_transition.md (`src/phase3_transition.py`), replacing the
earlier transition report, whose persistence rows were wrong (it showed 11.4% and
9.5% accuracy and Brier 0.886 and 0.905; the correct values are the reverse). 1,000
patient-level bootstrap resamples, seed 42, paired differences on the same
resampled rows. Written before any practical-significance threshold, so every
comparison is exploratory.

Two tasks: **loss of control** (controlled at k, event = uncontrolled at k+1) and
**gain of control** (uncontrolled at k, event = controlled at k+1). Models:
base rate, `margin` (max(SBP-130, DBP-80), one feature), `bp_only`, `bp_hist`
(SBP, DBP, running means) and `full` (11 features). "No change" is the persistence
analogue: accuracy = 1 - event rate, Brier = event rate.

| Task | Evaluation | Rows (patients) | Event rate | Model | AUC | AP | Brier | Top-decile lift |
|---|---|---|---|---|---|---|---|---|
| Loss | Run B CV | 42,195 (2,419) | 0.114 | margin | 0.858 | 0.375 | 0.081 | 3.74 |
| | | | | bp_only | 0.860 | 0.411 | 0.080 | 3.93 |
| | | | | full | 0.881 | 0.473 | 0.075 | 4.52 |
| | California | 13,308 (855) | 0.114 | margin | 0.863 | 0.386 | 0.080 | 3.95 |
| | | | | bp_only | 0.856 | 0.404 | 0.081 | 3.89 |
| | | | | full | 0.873 | 0.449 | 0.077 | 4.30 |
| Gain | Run B CV | 52,953 (3,313) | 0.095 | margin | 0.853 | 0.337 | 0.071 | 4.12 |
| | | | | bp_only | 0.862 | 0.370 | 0.070 | 4.00 |
| | | | | full | 0.885 | 0.455 | 0.065 | 4.77 |
| | California | 18,466 (1,188) | 0.087 | margin | 0.844 | 0.299 | 0.067 | 4.08 |
| | | | | bp_only | 0.859 | 0.367 | 0.065 | 4.23 |
| | | | | full | 0.883 | 0.424 | 0.061 | 5.03 |

Brier for "no change": 0.114 and 0.095 (Run B), 0.114 and 0.087 (California).
Accuracy at 0.5 differs from "no change" by at most 0.008 in every setting, so
accuracy mostly reflects the base rate here. See the report for all intervals.

Paired differences (intervals from the report):

- **Full minus bp_only**: AUC +0.021 and +0.023 (Run B), +0.018 and +0.025
  (California); AP +0.045 to +0.084; Brier -0.004 to -0.005. All exclude 0 in all
  four settings and replicate externally.
- **Full minus bp_hist**: no difference on any metric in three of four settings;
  in California gain AUC +0.002 (0.000 to 0.003), negligible. The gain over
  bp_only comes from BP history.
- **bp_only minus margin**: AUC +0.002 (loss, Run B), -0.007 (loss, California,
  interval -0.015 to 0.000), +0.009 and +0.015 (gain). Most of the signal is the
  single distance to the control threshold.
- **Margin minus base rate**: AUC +0.34 to +0.38.

What this supports: the models rank next-visit change in control well above the
base rate (AP 0.42 to 0.47 against a no-skill 0.09 to 0.11; top-decile lift 4 to
5), most of it from distance to the threshold, with a modest, replicated gain from
BP history. It does not support calling this a reliable alert: AP stays below 0.5.
The running-mean features estimate each simulated patient's own BP level; this
shows the simulator has patient-level baselines, not that history predicts
clinical deterioration.

## Phase 5: Blood-pressure forecast (Run B, exploratory)

Source: forecast_bp.py, results committed in 2987a4f. Ridge regression for
next-visit SBP and DBP against a persistence (last value) forecast; trained on
Run B, tested on a temporal split and on California. **Details not re-verified
here:** the script and report were produced in a separate working session and I
have not read the committed files. Reported figures:

| Target | Ridge MAE (three evaluations) | Persistence MAE (same three) |
|---|---|---|
| SBP (mmHg) | 5.02 / 4.97 / 5.11 | 5.88 / 5.84 / 5.94 |
| DBP (mmHg) | 3.38 / 3.36 / 3.46 | 3.80 / 3.77 / 3.84 |

The three evaluations are Run B, temporal and California, in the order reported in
the committed log; confirm against the report (open item 7).

Ridge 90% interval coverage was 0.892 to 0.899 against a nominal 0.90, with
external 90% width 20.2 (SBP) and 13.4 (DBP) mmHg. Coverage close to nominal is a
fair description; "perfectly calibrated" is not, and no confidence intervals have
been computed for the MAE gains. The Phase 5 criteria (MAE below persistence,
coverage in 0.85 to 0.95) were proposed and are pending sign-off. Treat results as exploratory.

## Reproducibility (Run B)

Re-running the pipeline from Bronze reproduced the dataset exactly: parse_fhir.py
(17,239 bundles, 13,037,314 rows, 302 LOINC codes, QC flags identical), then
harmonize_units.py, hypertension_control.py, extract_clinical.py,
build_dataset.py and leakage_checks.py (17 of 17 PASS).

| Hash | Value (identical before and after the rebuild) |
|---|---|
| dataset_sha256 | 05c9e98a998f79d70a9d306c7b0296434b37434ff7d93cdbc471a6511ce0bf5c |
| cohort_sha256 | ea6f9ffc98de055b46e4bc2473f2db4e3195a958986e0f981edde19d3a1afcba |

This shows determinism of the processing pipeline given the same Bronze. It does
not show Synthea regeneration is reproducible (time-based clinician seed).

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

### Run A conclusions and their current status

1. Full beats persistence on AUC (Run A CI 0.956-0.991 vs 0.860-0.951). Run B and
   California agree on direction (paired AUC +0.069 to +0.076), with the caveat
   that persistence is a two-valued score. The accuracy gain is small on Run B
   (+0.006) and not established on California (+0.002, includes 0).
2. Run A: full not shown to beat BP-only (paired AUC +0.003, -0.000 to +0.006).
   **Does not carry over.** Run B and California show a measurable but small
   difference (paired AUC +0.005 to +0.007).
3. Run A: calibration met the proposed ECE <= 0.05 on California (upper bound
   0.043). On the Run B model, California ECE is 0.006 (0.004 to 0.012), also far
   below 0.05. No ECE threshold has been signed off.
4. Run A: persistence Brier = ECE = 0.080 because it was a hard 0/1 predictor.
   Persistence in Phase 3 uses training-set probabilities, so Brier and ECE differ.
5. California is a separate simulated population, not a real site. It tests
   transfer across simulated populations, which is weaker than an external
   clinical site.

## Open items (block sign-off, not engineering)

1. Glucose: resolved. Four codes verified on Run B (two blood or serum/plasma, two
   urine; counts in Data handling decisions). No action left except to keep the
   codes unmerged.
2. eGFR: Run B has 239,927 rows in two units, 183,909 indexed
   (mL/min/{1.73_m2}) and 56,018 unindexed (mL/min). The 56,018 is a
   population-wide count of rows rejected by harmonize_units, not a cohort
   exclusion; the number of unindexed rows inside the model cohort is not
   measured. 3,787 of 95,148 Run B prediction rows have no eGFR before visit k.
3. Diastolic plausibility floor 50 -> 30: justify and sign off, or restore. Run A
   flagged 54 readings below 50 in 7 patients; Run B keeps 2,055 in 158 and
   California 953 in 66 (code: `PLAUSIBLE` in `hypertension_control.py`, review
   threshold `LOW_DBP_REVIEW` 50).
4. UCUM criterion: not met as written (99.9976% on Run B, 99.9979% on California,
   against 100%). The exception rows are the same rows as the LOINC-unmapped rows:
   190 on Run B and 58 on California, all flagged `unmapped_loinc;missing_ucum_unit`.
   Sampled rows are scoliosis observations (body position and posture, Cobb angle,
   Risser sign) with no LOINC code and no unit; none relate to blood pressure or
   the model features. Sign off as an accepted exception for this use, or map the
   three codes and rerun.
5. Practical-significance threshold and pass criteria for Phase 3, 3b and 5: define
   the smallest gain that would count as useful, before looking at new results.
   Currently none exists.
6. Resolved: exactly one California observation lies after the reference date
   2026-12-20. It is a Cause of Death observation (LOINC 69453-9) dated
   2026-12-23 09:30:26+03:30. No model-dataset time column exceeds 2026-12-20
   (as_of max 2026-12-13, label_time max 2026-12-20 18:08 UTC). Run B has no rows
   after its cutoff.
7. Phase 5: confirm the evaluation labels and add intervals for the MAE gains.

Resolved: hypertension cohort size on Run B (3,997 of 17,239, 23.2%); paired and
bootstrap comparison (Phase 3); California external cohort (6,747 patients,
17 of 17 checks pass); California generation settings (Compare-Object: no
differences from Synthea defaults); California data quality report (4,590,697
rows, LOINC mapped 99.9987%, UCUM valid 99.9979% (58 rows, the same rows as the unmapped LOINC rows), 282 LOINC
codes, 1,404 duplicate groups of which 30 span encounters, 39 of 183,878 BP
readings out of bounds); Phase 5 and transition re-runs on Run B; pipeline
reproducibility from Bronze.

## Known limitations carried forward

- Synthea is a simulator. BP dynamics and control rates are not validated against
  real populations. The physiology engine was disabled as configured; BP comes
  from module distributions.
- Treatment effects are not identifiable: no cohort patient has visits between
  diagnosis and first antihypertensive request, so there is no untreated
  hypertensive period. Of 198 patients with a request, 47 had their first request
  before diagnosis (Run A figures). An earlier before/after comparison reflected
  pre-diagnosis visits and must not be reported as a treatment effect.
- Genotype data are not available. Synthea does not generate variants.
- No clinical outcomes are labelled for acute deterioration.
- 190 unmapped rows remain outside the LOINC map (Run B).
- 139 duplicate groups span encounters (but do not form duplicate visits in the
  model dataset).
- Timestamps carry Tehran offsets (+03:30/+04:30) due to the host JVM timezone.
  Internally consistent; not a US Eastern rendering.
- The model's lift over simple baselines is small. At the 0.5 threshold it
  identifies about 18 to 24% of transitions; as a ranking, transition AUC is about
  0.87 to 0.88 and AP 0.42 to 0.47, mostly from distance to the control threshold.
  See Phase 3 and 3b.
- External validation used a same-generator population at about 39% of Run B's
  size. It does not test generalization to real data.

## Next

- Propose pass criteria with a practical-significance threshold before looking at
  new results (open item 5).
- Resolve open items 2, 4 and 7.
- README updated: full reproduction order, reference hashes. The commit it cited
  (3d41a0e...) does not exist in the repository and was removed.
- Decide whether to continue with transition-focused targets or BP-change
  targets, using `margin` as the baseline for any such target.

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
  "External validation" as not done. Both were completed in phase4_external.md
  (Run A).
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
  (paired AUC +0.005 to +0.007), attributed to BP history. The Run A statement
  that the full model is not shown to beat BP-only does not carry over.
- The previous draft planned California "at Run B scale". The external cohort has
  6,747 patients (about 39% of Run B) because a 15,000 target ran out of disk
  space.
- The transition report committed earlier (ed66acf) gave persistence accuracy
  0.114 and 0.095 and Brier 0.886 and 0.905. These were swapped; the correct values
  are accuracy 0.886 and 0.905 and Brier 0.114 and 0.095. Replaced by the
  phase3_transition.py re-run.
- Earlier transition text said the transition results "prove genuine clinical
  signal". Replaced: the signal is regression to the mean plus simulator
  patient-level baselines.
- An earlier "distance-to-threshold" baseline was identical to BP-only (shifting
  features by constants only moves the intercept). `margin` = max(SBP-130, DBP-80)
  is the genuinely different baseline.
- Text saying "only exporter settings differ" between runs was wrong: a
  Compare-Object against Synthea defaults found no differences.
- The eGFR figure 56,018 was described as cohort exclusions; it is a
  population-wide count of unindexed-unit rows.
- Advice to prioritise accuracy over AUC for a roughly 10% event was backwards:
  accuracy mostly reflects the base rate, so rank metrics are the more informative.
- The README cited commit 3d41a0ee... as the reproducible state. It is not a valid
  object in the repository. Replaced by the two reference hashes.
- The glucose line "four codes, two blood and two serum/plasma" was wrong. The
  codes are two blood or serum/plasma and two urine.
