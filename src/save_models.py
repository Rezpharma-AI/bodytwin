"""Fit the baseline models on all rows and save them to models/ with a version and hash.

Usage (from repo root, with data/silver built):
    python src/save_models.py [version] [task ...]
With task names (hba1c-loss-of-control, bp-control) only those tasks are refitted; the
others keep their existing entries and files from models/manifest.json. Each task
records its own version and row count, so a task never claims a newer version than the
data it was trained on.

Writes models/<name>.joblib and models/manifest.json (sha256 per file, features, row
counts, library versions). Both models are trained on SYNTHETIC (Synthea) data:
research output only, not for clinical use.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SILVER = Path("data/silver")
OUT = Path("models")
T2D_FEATURES = {
    "hba1c_only": ["hba1c"],
    "full": ["hba1c", "hba1c_prev", "hba1c_mean_hist", "visit_idx", "days_since_first",
             "age", "bmi", "egfr", "sbp", "dbp", "antidiab_count"],
}
BP_FEATURES = {
    "bp_only": ["sbp", "dbp"],
    "full": ["sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
             "days_since_first", "age", "bmi", "egfr", "antihtn_count"],
}
TASKS = {
    "hba1c-loss-of-control": ("t2d_dataset.parquet", T2D_FEATURES, "hba1c_only"),
    "bp-control": ("model_dataset.parquet", BP_FEATURES, "full"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(version: str, only: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    unknown = set(only) - set(TASKS)
    if unknown:
        sys.exit(f"unknown task(s) {sorted(unknown)}; choose from {sorted(TASKS)}")
    old = json.loads((OUT / "manifest.json").read_text()) if (OUT / "manifest.json").exists() else {}
    manifest = {"version": version, "created": datetime.now(timezone.utc).isoformat(),
                "sklearn": sklearn.__version__, "synthetic_data_only": True, "tasks": {}}
    for task, (dataset, models, primary) in TASKS.items():
        if only and task not in only:
            if task in old.get("tasks", {}):
                kept = old["tasks"][task]
                kept.setdefault("version", old.get("version", "unknown"))
                manifest["tasks"][task] = kept
            continue
        ds = pd.read_parquet(SILVER / dataset)
        entry = {"primary": primary, "version": version, "rows": len(ds), "models": {}}
        for name, cols in models.items():
            m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                              LogisticRegression(max_iter=1000))
            m.fit(ds[cols].to_numpy(float), ds["label"].to_numpy())
            f = OUT / f"{task}__{name}.joblib"
            joblib.dump(m, f)
            entry["models"][name] = {"file": f.name, "features": cols, "sha256": sha256(f)}
        manifest["tasks"][task] = entry
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "0.1.0", sys.argv[2:])
