"""Patient-level bootstrap 95% CIs for external performance (Phase 4 exit criterion).

Reads data/silver/phase4_predictions.parquet, which holds frozen predictions on
the California cohort. Patients are resampled with replacement and every visit of
a sampled patient is kept together. Reports point estimates and 2.5th-97.5th
percentile intervals for AUC, Brier and ECE, and the paired AUC difference
full minus BP-only.

Writes reports/phase4_ci.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

from train_baseline import ece

PRED = Path("data/silver/phase4_predictions.parquet")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)
N_BOOT = 1000
SEED = 42
MODELS = ["persistence", "bp_only", "full"]
METRICS = {"auc": "AUC", "brier": "Brier", "ece": "ECE"}


def score(y: np.ndarray, p: np.ndarray) -> dict:
    return {"auc": roc_auc_score(y, p), "brier": brier_score_loss(y, p), "ece": ece(y, p)}


def main() -> None:
    df = pd.read_parquet(PRED)
    y_all = df["label"].to_numpy()

    estimates = {m: score(y_all, df[f"p_{m}"].to_numpy(float)) for m in MODELS}

    rng = np.random.default_rng(SEED)
    patients = df["patient_ref"].unique()
    by_patient = {p: g for p, g in df.groupby("patient_ref")}
    boots = {m: {k: [] for k in METRICS} for m in MODELS}
    diffs = []
    for _ in range(N_BOOT):
        sample = rng.choice(patients, size=len(patients), replace=True)
        boot = pd.concat([by_patient[p] for p in sample], ignore_index=True)
        y = boot["label"].to_numpy()
        if len(np.unique(y)) < 2:
            continue
        scores = {}
        for m in MODELS:
            s = score(y, boot[f"p_{m}"].to_numpy(float))
            scores[m] = s
            for k in METRICS:
                boots[m][k].append(s[k])
        diffs.append(scores["full"]["auc"] - scores["bp_only"]["auc"])

    lines = [
        "# Phase 4: patient-level bootstrap 95% CIs (California)",
        "",
        f"Resamples: {N_BOOT} (seed {SEED}). Patients resampled with replacement, "
        f"all visits kept together. Patients in data: {len(patients)}.",
        "",
        "| Model | Metric | Estimate | 95% CI |",
        "|---|---|---|---|",
    ]
    for m in MODELS:
        for k, label in METRICS.items():
            lo, hi = np.percentile(boots[m][k], [2.5, 97.5])
            lines.append(f"| {m} | {label} | {estimates[m][k]:.3f} | {lo:.3f} to {hi:.3f} |")

    lo, hi = np.percentile(diffs, [2.5, 97.5])
    diff_est = estimates["full"]["auc"] - estimates["bp_only"]["auc"]
    lines += [
        "",
        f"Paired AUC difference, full minus BP-only: {diff_est:+.3f} "
        f"(95% CI {lo:+.3f} to {hi:+.3f}).",
        "If the interval includes zero, the extra features are not shown to help on this population.",
    ]

    out = REPORTS / "phase4_ci.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()