# Bodytwin: Hypertension Control Prediction Pipeline

A clinical informatics pipeline that processes Synthea-simulated FHIR bundles to predict whether a patient's blood pressure will be controlled at their next visit.

## Important Disclaimers
- **All patient data is Synthea-simulated.** No real patient data is used or distributed.
- **Validates the pipeline, not clinical performance.** 
- Thresholds (ECE <= 0.05, coverage 0.85-0.95) are **proposed** and pending clinical sign-off.

## Reproducibility
See the \eports/\ directory for Phase 2-5 validation logs. 
Run \python src/build_dataset.py\ to reproduce the model dataset (verify \dataset_sha256\ in the output).
