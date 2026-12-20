# Phase 0: Hypertension control, next-visit prediction

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Status: pipeline working on synthetic data. Results describe the Synthea simulator, not real patients.

## 1. Question

Given a hypertensive patient's history up to visit k, is the patient controlled at visit k+1?

Control definition: SBP < 130 and DBP < 80 mm[Hg], the 2017 ACC/AHA target for adults with confirmed hypertension (checked against the AAFP summary of the guideline).

## 2. Data

- Source: Synthea FHIR R4, Massachusetts run (seed 42, 679 patients). A California run (224 patients) is staged but not yet parsed.
- Bronze: 679 patient bundles, unmodified.
- Silver: 541,229 rows, one per measurement. Panel parents are kept as containers (`panel_container`) and their components are linked by `parent_id`. Every row carries its encounter reference.
- Timestamps carry mixed local offsets (+03:30 / +04:30). All ordering is done in UTC.

## 3. Cohort

- 138 of 679 patients (20%) have the hypertension diagnosis (SNOMED 59621000, Essential hypertension).
- 8,022 BP readings in the cohort. 1 implausible reading excluded (SBP 47.7, below the 50 mm[Hg] project bound). 54 diastolic readings below 50 mm[Hg] in 7 patients are kept and flagged for physiology review.
- 3,973 visits with paired SBP and DBP, from all 138 patients.

## 4. Descriptive results

- Visit-level control rate: 46.9%.
- Latest-visit control rate: 45.7% (n = 138).

## 5. Prediction

Unit: visit k with a visit k+1 (3,835 rows, 138 patients). Base rate of control at k+1: 47.3%.

Features use only information recorded at or before visit k: SBP and DBP, controlled status, visit index, BP history, days since first visit, age, latest BMI, latest indexed eGFR, and antihypertensive requests authored up to visit k.

Evaluation: 5-fold grouped by patient.

| Model | AUC (sd) | Accuracy |
|---|---|---|
| Logistic regression, full features | 0.953 (0.019) | 0.888 |
| Logistic regression, current BP only | 0.951 (0.022) | 0.896 |
| Persistence (next = current) | 0.878 (0.034) | 0.885 |

Ablation: adding visit history, medications, BMI, eGFR, or age does not measurably improve AUC over current BP.

Interpretation: next-visit control is almost entirely predicted by the current BP reading. The model's advantage over persistence comes from using the continuous BP values, not from history or medications.

## 6. Treatment effect: not identifiable in this cohort

- 198 patients have an antihypertensive request, but only 138 have the hypertension diagnosis. Of the 198, 47 had their first request before diagnosis, which suggests those prescriptions are for other conditions (e.g., heart failure).
- No cohort patient has visits between diagnosis and first antihypertensive request, so there is no untreated hypertensive period to compare against.
- An earlier before/after comparison (BP rose after the first request) reflected pre-diagnosis visits, not drug effects. It should not be reported as a treatment effect.

Conclusion: this cohort cannot estimate whether antihypertensives change BP. Any treatment claim needs a source with untreated hypertensive visits.

## 7. Known limitations

- Synthea is a simulator. Its BP dynamics and control rates are not validated against real populations.
- Two eGFR units exist. Only the indexed unit (`mL/min/{1.73_m2}`) is used; 1,870 unindexed rows are excluded from features.
- Glucose appears under two LOINC codes (blood, serum). They are not merged.
- Sacubitril/valsartan (a heart-failure drug with BP-lowering effect) is included in the antihypertensive pattern.
- Genotype data are not available. Synthea does not generate variants.
- No clinical outcomes are labelled for acute deterioration.
- The model has 138 patients. Fold-to-fold variation (sd ~0.02) is comparable to the gap between models.

## 8. Not done

- Unit harmonization script (UCUM conversions and assay-specific reference ranges), which the framework's Section 4.4 requires for labs.
- Clinical review and any real-data work.

Done since this was first written: the California cohort was parsed and external
validation was run (see phase4_external.md). Both are Run A results.

## 9. Reproduce

```
python src\parse_fhir.py
python src\hypertension_control.py
python src\extract_clinical.py
python src\predict_next_visit.py
python src\treatment_response_onset.py
```
