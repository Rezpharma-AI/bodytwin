# Phase 0, 1 and 2 closure (synthetic data)

## Run lineage - read first

Two Silver builds exist. They are not interchangeable.

- **Run A**: Synthea Massachusetts, seed 42. 679 patients, 541,229 Silver rows.
  Source of every result in phase0_hypertension_control.md, phase3_validation.md,
  phase4_ci.md, phase4_external.md, phase5_forecast.md. Superseded.
- **Run B**: Synthea Massachusetts, seed 2027. 17,239 patients, 13,037,314 Silver
  rows. Source of reports/data_quality.md (commit a786c40), the Phase 2 cohort,
  prediction dataset, leakage checks (reports/phase2_checks.md) and the model run
  below.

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

Run B is 25.4x the patients and 24.1x the rows of Run A. Phases 0 to 2 are now
complete on Run B. Phases 3 to 5 (temporal split, external validation,
calibration, bootstrap CIs, forecast) have **not** been re-run on Run B; the
results for those phases in this document are Run A and are superseded pending
re-run.

Status: Phase 0 waived in part. Phase 1 met on Run B except the UCUM criterion,
which is not met as written. Phase 2 complete on Run B (17 of 17 checks pass).
Thresholds are proposed and pending sign-off. Nothing here is clinically signed
off.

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

Grouped 5-fold by patient, mean (sd). 95,148 rows, 3,997 patients.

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

Interpretation:

- Persistence AUC is computed on hard 0/1 predictions, so it is not comparable to
  the model's probability AUC. Accuracy is the fairer comparison, and the gap is
  0.006 (0.903 vs 0.897).
- Current BP alone reaches AUC 0.962. BP history, medications, BMI, eGFR and age
  together add at most 0.005 AUC. The model is mostly persistence plus regression
  to the mean.
- These are properties of the Synthea module logic (physiology engine disabled),
  not of hypertension physiology.
- Not yet tested: whether the gap over persistence, or over BP-only, is
  statistically distinguishable from zero. No paired test or patient-bootstrap
  interval has been run on Run B. The fold sd (0.003 AUC) is not a confidence
  interval for the difference.

Imputer medians are fit per training fold: verified by code inspection
(`SimpleImputer` sits inside the pipeline fitted on `X[tr]` only). Not covered by
an automated check.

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

## What the Run A evidence supports (Phases 3 to 5, pending re-run on Run B)

1. The full model beats persistence on AUC (CI 0.956-0.991 vs 0.860-0.951, no
   overlap). The gain over persistence is established on Run A. The Run B
   persistence AUC is on hard predictions, so this comparison needs a
   probabilistic persistence baseline to be repeated fairly.
2. The full model is **not shown to beat current BP alone**. Paired AUC difference
   +0.003 (-0.000 to +0.006) includes zero; Massachusetts agrees (0.953 vs 0.951,
   fold sd ~0.02). History, medications, BMI, eGFR and age add nothing measurable.
   Run B's ablation points the same way (0.967 vs 0.962) but is untested.
3. Calibration meets the proposed ECE <= 0.05 with the whole patient-bootstrap
   interval below it (upper 0.043). Caveats: 48 clusters, percentile bootstrap,
   conditional on this one California run. The temporal ECE 0.014 has no interval.
4. Persistence Brier = ECE = 0.080 is expected, not an error: a hard 0/1 predictor
   makes both equal the error rate (1 - 0.920 accuracy). Every bootstrap replicate
   must agree.
5. No paired test of full minus persistence is reported. Brier CIs overlap
   (0.031-0.080 vs 0.045-0.128), so the Brier improvement is not established.
6. Verification: the California calibration table sums to 917 rows; weighted
   absolute predicted-minus-observed gives ECE 0.0103, and the observed column
   reproduces the 38.6% base rate. The table is internally consistent.
7. California is a separate simulated population, not a real site. It tests
   transfer across simulated populations, which is weaker than an external
   clinical site. The temporal split also reuses training patients, as a time
   split cannot hold patients out. Both caveats are stated in the source reports.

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
5. A California counterpart at Run B scale, for external validation (tracked in
   Phase 3 below).

Resolved and removed from this list: hypertension cohort size on Run B
(measured: 3,997 of 17,239, 23.2%).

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
- The model's lift over a simple baseline is small in this data. See the
  interpretation under "Model run on the validated dataset".

## Next: Phase 3 validation on Run B

- Probabilistic persistence baseline: P(control at k+1 | status at k), so AUC and
  Brier are comparable to the model.
- Paired comparison on identical rows: full vs persistence vs BP-only, with
  patient-level bootstrap confidence intervals for the differences (accuracy,
  AUC, Brier).
- Transition subsets: metrics separately for rows where current status is
  controlled vs uncontrolled, and for rows where status changes at k+1.
  Persistence fails by construction on transitions.
- Temporal split: train on earlier visits, test on later visits. State that
  training patients reappear in the test period.
- Calibration: ECE, Brier score, reliability diagrams, reporting distinct
  patients per bin alongside the row count.
- External validation: California cohort at Run B scale (needs a Synthea run and
  parse).
- Resolve open items 1 to 4 above.

Until then, phases 3 to 5 describe Run A.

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