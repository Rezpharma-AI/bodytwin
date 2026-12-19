"""Type 2 diabetes: baseline models with internal and temporal validation.

Target : loss of control (see t2d_dataset.py). Persistence is not defined here: every
         row is controlled at visit k, so it would predict a constant.
Models : hba1c_only (current HbA1c), full (all features).
Internal : 5-fold GroupKFold by patient.
Temporal : train on rows whose label is known before the cutoff (80th percentile of
           as_of); test on rows with as_of >= cutoff.
Reporting: test-set event counts, observed vs expected events, and 95 % bootstrap
           intervals for AUC (patient-level resampling, 500 draws, seed 42).
           The event rate is low, so ECE and Brier are close to the base rate by
           construction; read them together with observed vs expected events.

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
SEED = 42
N_BOOT = 500


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, cols) -> np.ndarray:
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
            "ece": ece(y, p), "n": int(len(y)), "events": int(y.sum())}


def bootstrap_auc_ci(test: pd.DataFrame, p: np.ndarray) -> tuple[float, float, int]:
    """Patient-level bootstrap. Returns (low, high, number of valid draws)."""
    y = test["label"].to_numpy(float)
    _, inv = np.unique(test["patient_ref"].to_numpy(), return_inverse=True)
    rows_by = [np.flatnonzero(inv == i) for i in range(inv.max() + 1)]
    rng = np.random.default_rng(SEED)
    aucs = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(rows_by), len(rows_by))
        idx = np.concatenate([rows_by[i] for i in pick])
        if y[idx].min() == y[idx].max():
            continue
        aucs.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    return float(lo), float(hi), len(aucs)


def internal_cv(ds: pd.DataFrame, cols) -> dict:
    folds = []
    gkf = GroupKFold(n_splits=5)
    for tr, te in gkf.split(ds, groups=ds["patient_ref"].to_numpy()):
        train, test = ds.iloc[tr], ds.iloc[te]
        p = fit_predict(train, test, cols)
        folds.append(metrics(test["label"].to_numpy(float), p))
    return {k: float(np.nanmean([f[k] for f in folds])) for k in folds[0]}


def main() -> None:
    ds = pd.read_parquet(SILVER / "t2d_dataset.parquet")
    for c in ["as_of", "label_time"]:
        ds[c] = pd.to_datetime(ds[c], utc=True)
    ds = ds.sort_values(["as_of", "patient_ref"]).reset_index(drop=True)

    cutoff = ds["as_of"].iloc[int(len(ds) * CUTOFF_Q)]
    t_train = ds[ds["label_time"] < cutoff]
    t_test = ds[ds["as_of"] >= cutoff]
    y_test = t_test["label"].to_numpy(float)

    internal_rows, temporal_rows = [], []
    results = {}
    for name, cols in MODELS.items():
        internal = internal_cv(ds, cols)
        p = fit_predict(t_train, t_test, cols)
        temporal = metrics(y_test, p)
        lo, hi, n_boot = bootstrap_auc_ci(t_test, p)
        results[name] = (internal, temporal)
        internal_rows.append(
            f"| {name} | {internal['auc']:.3f} | {internal['brier']:.4f} | {internal['ece']:.4f} |")
        temporal_rows.append(
            f"| {name} | {temporal['auc']:.3f} ({lo:.3f} to {hi:.3f}) | {temporal['brier']:.4f} | "
            f"{temporal['ece']:.4f} | {temporal['events']} | {p.sum():.1f} |")

    full_ok = results["full"][1]["ece"] <= ECE_PROPOSED
    lines = [
        "# Type 2 diabetes: next-visit loss of control",
        "",
        "Target: HbA1c >= 7.0 % at the next visit, among visits controlled now (HbA1c < 7.0 %). "
        "The 7.0 % threshold is PROPOSED, pending clinical sign-off.",
        "",
        f"Rows: {len(ds)}, patients: {ds.patient_ref.nunique()}, "
        f"events: {int(ds.label.sum())} (rate {ds.label.mean():.4f}).",
        f"Temporal cutoff: {cutoff}. Training rows: {len(t_train)}, "
        f"test rows: {len(t_test)}, test events: {int(y_test.sum())}.",
        "",
        "## Internal (5-fold grouped by patient)",
        "",
        "| Model | AUC | Brier | ECE |",
        "|---|---|---|---|",
        *internal_rows,
        "",
        "## Temporal test",
        "",
        "| Model | AUC (95 % CI) | Brier | ECE | Observed events | Expected events |",
        "|---|---|---|---|---|---|",
        *temporal_rows,
        "",
        f"Calibration threshold (PROPOSED, pending sign-off): temporal ECE <= {ECE_PROPOSED}. "
        f"Full model temporal ECE {results['full'][1]['ece']:.4f}: "
        f"{'meets' if full_ok else 'does not meet'} the threshold. With "
        f"{int(y_test.sum())} test events, read this with the observed vs expected column.",
        "",
        "## Notes",
        "",
        "- Synthea's HbA1c dynamics are simulated. These results check the pipeline, not clinical skill.",
        "- Events are rare, so the intervals are wide and the calibration check is weak.",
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
