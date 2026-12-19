"""Type 2 diabetes: feature drift between the training and temporal test periods.

Uses the same cutoff as t2d_baseline.py. For each model feature, reports the
standardized mean difference (test minus train, divided by the training SD) and the
missing-value rate in each period. Large values mean the feature distribution changed
over time, which can make a model miscalibrated on later visits.

Writes reports/t2d_feature_drift.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from t2d_baseline import CUTOFF_Q, FULL, SILVER

REPORTS = Path("reports")
SMD_FLAG = 0.1


def drift_table(ds: pd.DataFrame, cutoff) -> pd.DataFrame:
    train = ds[ds["label_time"] < cutoff]
    test = ds[ds["as_of"] >= cutoff]
    rows = []
    for c in FULL:
        tr, te = train[c].astype(float), test[c].astype(float)
        sd = tr.std()
        smd = (te.mean() - tr.mean()) / sd if sd and np.isfinite(sd) else np.nan
        rows.append({
            "feature": c,
            "train_mean": tr.mean(),
            "test_mean": te.mean(),
            "smd": smd,
            "train_missing": tr.isna().mean(),
            "test_missing": te.isna().mean(),
        })
    return pd.DataFrame(rows)


def main() -> None:
    ds = pd.read_parquet(SILVER / "t2d_dataset.parquet")
    for c in ["as_of", "label_time"]:
        ds[c] = pd.to_datetime(ds[c], utc=True)
    ds = ds.sort_values(["as_of", "patient_ref"]).reset_index(drop=True)
    cutoff = ds["as_of"].iloc[int(len(ds) * CUTOFF_Q)]
    t = drift_table(ds, cutoff)

    flagged = t[t["smd"].abs() > SMD_FLAG]["feature"].tolist()
    lines = [
        "# Type 2 diabetes: feature drift, training vs temporal test",
        "",
        f"Cutoff: {cutoff}. Standardized mean difference (SMD) = (test mean - train mean) / train SD. "
        f"Flag: |SMD| > {SMD_FLAG}.",
        "",
        "| Feature | Train mean | Test mean | SMD | Train missing | Test missing |",
        "|---|---|---|---|---|---|",
    ]
    for _, r in t.iterrows():
        lines.append(
            f"| {r.feature} | {r.train_mean:.3f} | {r.test_mean:.3f} | {r.smd:+.3f} | "
            f"{r.train_missing:.1%} | {r.test_missing:.1%} |")
    lines += [
        "",
        f"Flagged features: {', '.join(flagged) if flagged else 'none'}.",
        "",
        "Flagged features are the first place to look when the full model's temporal "
        "calibration differs from the HbA1c-only model's.",
    ]
    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / "t2d_feature_drift.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
