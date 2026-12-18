# TRIPOD+AI reporting checklist: Bodytwin

Scope: next-visit hypertension control and BP forecasting, on Synthea data.

This is a self-assessment against the TRIPOD+AI reporting domains. Item numbers are not given here; check each domain against the official TRIPOD+AI checklist before publication.

Status key: **Met**, **Partial**, **Not met**.

| Domain | Status | Evidence or gap |
|---|---|---|
| Title and abstract identify the study as a prediction model study | Partial | Titles say "prediction pipeline"; no abstract exists yet |
| Background, including the clinical question and the intended use | Partial | `README.md` and `docs/model_card.md` state the question; no clinical sign-off yet |
| Objectives | Met | Phase 0 report, section 1 |
| Source of data and participants | Met | Phase 0 report, sections 2-3 (Synthea, 679 patients, 138 hypertensive) |
| Outcome definition | Met | Control = SBP < 130 and DBP < 80 mm[Hg] (Phase 0, section 1) |
| Predictors and how they were measured | Met | Phase 2 dataset definition, `src/build_dataset.py` |
| Sample size | Not met | No formal sample size justification; 138 patients is a small cohort |
| Missing data and how it was handled | Partial | Missing eGFR and BMI handled by latest-before-visit; frozen medians for external imputation; no formal missingness analysis |
| Model development and selection | Partial | Baselines compared; no pre-registered selection rule |
| Model specification and risk groups | Partial | Logistic regression and ridge are specified in code; no risk groups reported |
| Internal validation | Met | 5-fold grouped by patient, bootstrap CIs (Phase 3, Phase 4) |
| Temporal validation | Partial | Phase 3 temporal split; test patients overlap with training |
| External validation | Partial | California simulated cohort, 48 patients; not a real clinical site |
| Model performance: discrimination | Met | AUC with sd and CIs (Phases 3 and 4) |
| Model performance: calibration | Met | ECE and calibration tables (Phases 3 and 4) |
| Model performance: clinical utility | Not met | No decision-curve analysis |
| Model performance: fairness and subgroups | Not met | Not reported |
| Model updating or recalibration | Not met | No recalibration procedure defined |
| Risk groups and thresholds | Not met | Thresholds are proposed and pending sign-off |
| Limitations, including simulated data | Met | `docs/model_card.md`, section 5 |
| Interpretation and clinical implications | Partial | Phase 0 and Phase 5 notes state the results describe the simulator |
| Code and data availability | Partial | Code is public; simulated data must be regenerated locally |
| Funding and conflicts of interest | Not met | Not stated in the repository |

## Priority gaps

1. Clinical utility (decision-curve analysis) and fairness analysis.
2. Clinical sign-off on thresholds and the intended use.
3. Formal sample-size justification and a missingness analysis.
4. Funding and conflicts-of-interest statement.
