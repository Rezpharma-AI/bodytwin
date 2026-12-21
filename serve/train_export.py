"""Fit the deployable bodytwin models on all of Run B and export them with a manifest.

Run from the Run B processing folder (the one with data/silver and src):
    python serve\\train_export.py [--out serve\\artifacts]

Guards: the dataset must match its manifest hash (via load_dir). Models are the same
pipelines validated in Phase 3 (median imputer, standard scaler, logistic regression):
  full     : 11 features
  bp_only  : sbp, dbp
Exports model files plus manifest.json (dataset and cohort hashes, feature list, training
medians, persistence reference rates, model file hashes). Nothing is clinically validated.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "src")
import joblib
import numpy as np
import sklearn
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from phase3_external import load_dir

FULL = ["sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
        "days_since_first", "age", "bmi", "egfr", "antihtn_count"]
FEATURE_SETS = {"full": FULL, "bp_only": ["sbp", "dbp"]}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--silver", default="data/silver")
    ap.add_argument("--out", default="serve/artifacts")
    a = ap.parse_args()
    ds, man = load_dir(Path(a.silver))
    y = (ds["label"] == 1).astype(int).to_numpy()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    files = {}
    for name, cols in FEATURE_SETS.items():
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(max_iter=1000))
        m.fit(ds[cols].to_numpy(float), y)
        p = out / f"bp_control_{name}.joblib"
        joblib.dump(m, p)
        files[name] = {"file": p.name, "sha256": sha(p), "features": cols}

    ctl = ds["controlled"].to_numpy() == 1
    manifest = {
        "task": "bp-control",
        "target": "P(controlled at next visit); controlled means SBP < 130 and DBP < 80",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sklearn_version": sklearn.__version__,
        "training_rows": int(len(ds)),
        "training_patients": int(ds["patient_ref"].nunique()),
        "dataset_sha256": man["dataset_sha256"],
        "cohort_sha256": man.get("cohort_sha256"),
        "persistence_reference": {
            "p_controlled_next_if_controlled": float(y[ctl].mean()),
            "p_controlled_next_if_uncontrolled": float(y[~ctl].mean()),
        },
        "training_medians": {c: float(np.nanmedian(ds[c].to_numpy(float))) for c in FULL},
        "models": files,
        "status": "research only; synthetic data; no clinical validation",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in
                      ("training_rows", "training_patients", "dataset_sha256")}, indent=2))
    print("Wrote", out)


if __name__ == "__main__":
    main()
