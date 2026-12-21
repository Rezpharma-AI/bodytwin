"""Phase 3 external validation: train on Run B (Massachusetts), test on a separate cohort.

Run from the Run B folder (the folder whose data/silver holds the training data):

    python src\\phase3_external.py --external-dir D:\\bodytwin\\body-twin_ca15k\\data\\silver

Prerequisite: in the external folder, build_dataset.py and leakage_checks.py have been
run and leakage_checks reports Overall: PASS. This script refuses to run if the external
model_dataset.parquet does not match its own model_manifest.json, or if the training
dataset does not match its manifest.

Models (same definitions as phase3_runb.py) are fitted on ALL Run B rows and scored on
ALL external rows. Persistence rates P(label = 1 | controlled) come from Run B only.
Nothing is refit or recalibrated on the external cohort. Intervals are patient-level
bootstrap on the external patients (resamples of external patients; models are fixed).

Writes reports/phase3_external.md. No pass criteria are proposed here.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from build_dataset import SILVER, dataset_hash, utc
from phase3_runb import REPORTS, TIME_COLS, block, predict_all


def load_dir(d: Path) -> tuple[pd.DataFrame, dict]:
    ds = pd.read_parquet(d / "model_dataset.parquet")
    for c in TIME_COLS:
        ds[c] = utc(ds[c])
    manifest = json.loads((d / "model_manifest.json").read_text(encoding="utf-8"))
    if dataset_hash(ds) != manifest["dataset_sha256"]:
        sys.exit(f"{d}: model_dataset.parquet does not match model_manifest.json. "
                 "Rerun build_dataset.py and leakage_checks.py there first.")
    return ds, manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--external-dir", required=True,
                    help="silver folder of the external cohort (has model_dataset.parquet)")
    ap.add_argument("--label", default="external cohort")
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    train, m_train = load_dir(SILVER)
    test, m_test = load_dir(Path(args.external_dir))
    if m_train["dataset_sha256"] == m_test["dataset_sha256"]:
        sys.exit("Training and external datasets are identical (same hash).")
    shared = set(train["patient_ref"]) & set(test["patient_ref"])
    if shared:
        sys.exit(f"{len(shared)} patient_ref values appear in both cohorts; "
                 "the external cohort is not independent.")

    preds = predict_all(train, test)
    y = test["label"].to_numpy()
    ctrl = test["controlled"].to_numpy()
    pats = test["patient_ref"].to_numpy()

    lines = [f"# Phase 3 external validation ({args.label})", "",
             f"Training: Run B model_dataset.parquet, {len(train)} rows, "
             f"{train['patient_ref'].nunique()} patients, base rate {train['label'].mean():.3f}, "
             f"sha256 {m_train['dataset_sha256'][:16]}...",
             f"External: {len(test)} rows, {test['patient_ref'].nunique()} patients, "
             f"base rate {y.mean():.3f}, sha256 {m_test['dataset_sha256'][:16]}... "
             "(each matches its own manifest). No patient appears in both.",
             "Models and persistence rates are fixed from Run B. Nothing is refit or "
             "recalibrated on the external cohort.",
             "Synthetic data only. This is a separate simulated population, not a real "
             "site, so it tests transfer across simulated populations. No pass criteria "
             "are proposed here.", ""]
    lines += block(f"External: {args.label}", y, ctrl, preds, pats, args.boot, args.seed)
    lines += ["## Caveats", "",
              "- A separate simulated population is a weaker test than a real external site.",
              "- Intervals resample external patients only. They do not include variability "
              "from fitting the models on Run B.",
              "- ECE intervals are biased upward when the true gap is near zero. Prefer Brier.",
              "- Differences in base rate, age mix or module versions between the cohorts will "
              "move calibration. Report the two base rates alongside any calibration claim.",
              "- Many comparisons are reported without multiplicity adjustment.", ""]
    out = REPORTS / "phase3_external.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
