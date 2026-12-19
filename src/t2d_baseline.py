"""Type 2 diabetes: baseline models with internal and temporal validation.

Models : hba1c_only (current HbA1c), full (all features).
Target : loss of control (see t2d_dataset.py). Persistence is not defined here: every
         row is controlled at visit k, so it would predict a constant.
Internal : 5-fold GroupKFold by patient.
Temporal : train on rows whose label is known before the cutoff (80th percentile of
           as_of); test on rows with as_of >= cutoff.
Calibration: Brier, ECE (10 quantile bins). The ECE threshold is PROPOSED.

Writes reports/t2d_validation.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from calibration import ece

SILVER = Path("data/silver")
REPORTS = Path("reports")
HBA1C_ONLY = ["hba1c"]
FULL = ["hba1c", "hba1c_prev", "hba1c_mean_hist", "visit_idx",
        "days_since_first", "age", "bmi", "egfr", "sbp", "dbp", "antidiab_count"]
MODELS = {"hba1c_only": HBA1C_ONLY, "full": FULL}
CUTOFF_Q = 0.8
ECE_PROPOSED = 0.05


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, cols):
    if cols is None:
        return test["controlled"].to_numpy(float)
    m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                      LogisticRegression(max_iter=1000))
    m.fit(train[cols].to_numpy(float), train["label"].to_numpy())
    return m.predict_proba(test[cols].to_numpy(float))[:, 1]


def metrics(y: np.ndarray, p: np.ndarray) -> dict:
    try:
        auc = float(roc_auc_score(y, p))
    except ValueError:
        auc = float("nan")
    return {"auc": auc, "brier": float(brier_score_loss(y, p)),
            "ece": ece(y, p), "n": int(len(y)), "base_rate": float(np.mean(y))}


def internal_cv(ds: pd.DataFrame, cols) -> dict:
    folds = []
    gkf = GroupKFold(n_splits=5)
    for tr, te in gkf.split(ds, groups=ds["patient_ref"].to_numpy()):
        train, test = ds.iloc[tr], ds.iloc[te]
        p = fit_predict(train, test, cols)
        folds.append(metrics(test["label"].to_numpy(), p))
    return {k: float(np.nanmean([f[k] for f in folds])) for k in folds[0]}


def main() -> None:
    ds = pd.read_parquet(SILVER / "t2d_dataset.parquet")
    for c in ["as_of", "label_time"]:
        ds[c] = pd.to_datetime(ds[c], utc=True)
    ds = ds.sort_values(["as_of", "patient_ref"]).reset_index(drop=True)

    cutoff = ds["as_of"].iloc[int(len(ds) * CUTOFF_Q)]
    t_train = ds[ds["label_time"] < cutoff]
    t_test = ds[ds["as_of"] >= cutoff]

    lines = [
        "# Type 2 diabetes: next-visit HbA1c control",
        "",
        f"Rows: {len(ds)}, patients: {ds.patient_ref.nunique()}, "
        f"loss-of-control rate (HbA1c >= 7.0 % at next visit): {ds.label.mean():.3f}.",
        f"Temporal cutoff: {cutoff}. Training rows: {len(t_train)}; test rows: {len(t_test)}.",
        "",
        "| Model | Internal AUC | Internal Brier | Internal ECE | Temporal AUC | Temporal Brier | Temporal ECE |",
        "|---|---|---|---|---|---|---|",
    ]
    results = {}
    for name, cols in MODELS.items():
        internal = internal_cv(ds, cols)
        if cols is None:
            temporal = metrics(t_test["label"].to_numpy(), t_test["controlled"].to_numpy(float))
        else:
            p = fit_predict(t_train, t_test, cols)
            temporal = metrics(t_test["label"].to_numpy(), p)
        results[name] = (internal, temporal)
        lines.append(
            f"| {name} | {internal['auc']:.3f} | {internal['brier']:.3f} | {internal['ece']:.3f} | "
            f"{temporal['auc']:.3f} | {temporal['brier']:.3f} | {temporal['ece']:.3f} |")

    full_ok = results["full"][1]["ece"] <= ECE_PROPOSED
    lines += [
        "",
        f"Calibration threshold (PROPOSED, pending sign-off): temporal ECE <= {ECE_PROPOSED}. "
        f"Full model temporal ECE {results['full'][1]['ece']:.3f}: "
        f"{'meets' if full_ok else 'does not meet'} the proposed threshold.",
        "",
        "## Notes",
        "",
        "- Synthea's HbA1c dynamics are simulated. These results check the pipeline, not clinical skill.",
        "- Persistence is not reported: all rows are controlled at visit k.",
        "- External validation is not yet run for this condition.",
    ]

    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / "t2d_validation.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
