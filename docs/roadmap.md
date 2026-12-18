# Roadmap: Bodytwin against the Body Digital Twin Framework

Source: `Body_Digital_Twin_Framework_v2`, section 9. Phase numbers follow the framework.

Status key: **Done**, **In progress**, **Not started**. Exit criteria are from the framework.

| Phase | Goal | Status | Evidence | Gap to exit |
|---|---|---|---|---|
| 0. Scoping | One clinical question, one setting, one decision | In progress | Phase 0 report; question is next-visit BP control | Clinical sign-off on the question, thresholds, and intended use |
| 1. Data foundation | Lakehouse, FHIR ingestion, pseudonymization | In progress | Bronze and Silver tiers; data-quality report | Mapping coverage is 99.9994% for LOINC but the UCUM gate is not met (3 rows); no data versioning (DVC or similar) |
| 2. Preprocessing | Cohort, labels, features, point-in-time store | Done for the simulated cohort | Phase 2: 15 checks pass; dataset manifest with hashes | Dataset is not in the repository; regenerate locally |
| 3. Baseline models | Transparent baseline and survival model | In progress | Phase 3: logistic regression, persistence, temporal test | No survival model; no decision-curve analysis |
| 4. External validation | Test at one or more external sites with no retraining | In progress | Phase 4: California cohort, models not refitted, CIs reported | California run is staged, not parsed (224 patients, 48 used); simulated population, not a real site |
| 5. Digital-twin prototype | State estimation and forecasting better than baseline; calibrated uncertainty | In progress | Phase 5: ridge beats persistence on all six target and cohort combinations; coverage 0.862 to 0.913 | No state-space or Kalman model; no counterfactual analysis (requires stated causal assumptions) |
| 6. Silent and shadow deployment | Run in production without alerts | Not started | — | Needs a real site and integration |
| 7. Controlled pilot | Limited clinical use under governance | Not started | — | Needs clinical governance, approval, and monitoring |
| 8. Expansion | More diseases, sites, and federated learning | Not started | — | Repeats phases 2-7 for each expansion |

## Current priorities

1. Close the failing data-quality gate (UCUM, 3 rows) and document the 3 rows.
2. Regenerate Phase 0 and any affected reports after the Entresto decision.
3. Parse the California run and rerun Phase 4 on the full staged cohort.
4. Add decision-curve analysis and a fairness breakdown (Phase 3 and Phase 4).
5. Add data versioning so that results can be regenerated from a recorded snapshot.

Model documentation: `docs/model_card.md`. Reporting: `docs/tripod_ai_checklist.md`. Hazards: `docs/hazard_analysis.md`.
