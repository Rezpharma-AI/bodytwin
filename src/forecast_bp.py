"""Phase 5: short-horizon blood pressure forecasting with calibrated 90% intervals.

Target    : next visit's SBP and DBP. The time to that visit is the horizon. It is
            reported but never used as a feature.
Methods   : persistence (current value), history_mean (running mean), ridge
            (standardized ridge regression on all model_dataset features).
Intervals : 90% prediction intervals from the 5th and 95th percentiles of residuals
            on a calibration split (20% of training rows by time, held out from fitting).
Splits    : internal 5-fold by patient; temporal (labels before cutoff, visits from
            cutoff on); external (fit on Massachusetts Run B, apply to California unchanged).
Pass criteria (PROPOSED, pending sign-off): MAE below persistence, and empirical
coverage of the 90% interval between 0.85 and 0.95.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MA_SILVER = Path("data/silver")
CA_SILVER = Path(r"D:\bodytwin\body-twin_ca6k\data\silver")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

# Feature list (inlined to remove dependency on train_baseline.py)
FULL = [
    "sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
    "days_since_first", "age", "bmi", "egfr", "antihtn_count",
]

TARGETS = ["next_sbp", "next_dbp"]
METHODS = ["persistence", "history_mean", "ridge"]
SEED = 42
CUTOFF_Q = 0.8
CAL_FRAC = 0.2
COVERAGE_BAND = (0.85, 0.95)


def load(silver: Path) -> pd.DataFrame:
    ds = pd.read_parquet(silver / "model_dataset.parquet")
    for c in ["as_of", "label_time"]:
        ds[c] = pd.to_datetime(ds[c], utc=True)
    visits = pd.read_parquet(silver / "htn_visits.parquet")
    visits["t_utc"] = pd.to_datetime(visits["t_utc"], utc=True)
    nxt = visits[["patient_ref", "t_utc", "sbp", "dbp"]].rename(columns={
        "t_utc": "label_time", "sbp": "next_sbp", "dbp": "next_dbp"})
    ds = ds.merge(nxt, on=["patient_ref", "label_time"], how="left")
    before = len(ds)
    ds = ds.dropna(subset=TARGETS).reset_index(drop=True)
    print(f"{silver}: {len(ds)} rows with next-visit BP (dropped {before - len(ds)})")
    return ds


def make_ridge():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0))


def point(fit_df: pd.DataFrame, apply_df: pd.DataFrame, method: str, target: str) -> np.ndarray:
    base = target.replace("next_", "")
    if method == "persistence":
        return apply_df[base].to_numpy(float)
    if method == "history_mean":
        return apply_df[f"{base}_mean_hist"].to_numpy(float)
    model = make_ridge()
    model.fit(fit_df[FULL].to_numpy(float), fit_df[target].to_numpy(float))
    return model.predict(apply_df[FULL].to_numpy(float))


def evaluate(train: pd.DataFrame, test: pd.DataFrame, target: str, method: str) -> dict:
    """Calibration uses the most recent CAL_FRAC of training rows by time, so the
    intervals reflect the period just before the test data."""
    ordered = train.sort_values("as_of")
    n_cal = max(1, int(len(ordered) * CAL_FRAC))
    fit_df = ordered.iloc[:-n_cal]
    cal_df = ordered.iloc[-n_cal:]

    resid = cal_df[target].to_numpy(float) - point(fit_df, cal_df, method, target)
    lo, hi = np.quantile(resid, [0.05, 0.95])

    pred = point(fit_df, test, method, target)
    y = test[target].to_numpy(float)
    return {
        "mae": float(np.mean(np.abs(y - pred))),
        "rmse": float(np.sqrt(np.mean((y - pred) ** 2))),
        "coverage": float(np.mean((y >= pred + lo) & (y <= pred + hi))),
        "width": float(hi - lo),
    }


def mean_of(dicts: list) -> dict:
    return {k: float(np.mean([d[k] for d in dicts])) for k in dicts[0]}


def main() -> None:
    print("Loading Run B (Massachusetts)...")
    ma = load(MA_SILVER).sort_values(["as_of", "patient_ref"]).reset_index(drop=True)
    print("Loading California (external)...")
    ca = load(CA_SILVER)

    cutoff = ma["as_of"].iloc[int(len(ma) * CUTOFF_Q)]
    t_train = ma[ma["label_time"] < cutoff]
    t_test = ma[ma["as_of"] >= cutoff]
    gkf = GroupKFold(n_splits=5)

    print(f"\nRun B: {len(ma)} rows, {ma['patient_ref'].nunique()} patients")
    print(f"Temporal split: train {len(t_train)} rows, test {len(t_test)} rows, cutoff {cutoff}")
    print(f"California: {len(ca)} rows, {ca['patient_ref'].nunique()} patients")

    rows = []
    for target in TARGETS:
        for method in METHODS:
            folds = [evaluate(ma.iloc[tr], ma.iloc[te], target, method)
                     for tr, te in gkf.split(ma, groups=ma["patient_ref"].to_numpy())]
            internal = mean_of(folds)
            temporal = evaluate(t_train, t_test, target, method)
            external = evaluate(ma, ca, target, method)
            rows.append((target, method, internal, temporal, external))

    horizon_ma = (ma["label_time"] - ma["as_of"]).dt.days.median()
    horizon_ca = (ca["label_time"] - ca["as_of"]).dt.days.median()
    lines = [
        "# Phase 5: BP forecasting with calibrated 90% intervals (Run B)",
        "",
        f"Training cohort: Run B (Massachusetts, seed 2027), {len(ma)} rows, "
        f"{ma['patient_ref'].nunique()} patients.",
        f"External cohort: California (seed 2028), {len(ca)} rows, "
        f"{ca['patient_ref'].nunique()} patients. No refitting.",
        "",
        f"Temporal cutoff: {cutoff}. Targets: next visit SBP and DBP (mm[Hg]).",
        f"Median days to next visit: {horizon_ma:.0f} (Massachusetts), "
        f"{horizon_ca:.0f} (California). Horizon is not used as a feature.",
        "",
        "| Target | Method | Internal MAE | Internal coverage | Temporal MAE | "
        "Temporal coverage | External MAE | External coverage | External 90% width |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for target, method, internal, temporal, external in rows:
        lines.append(
            f"| {target} | {method} | {internal['mae']:.2f} | {internal['coverage']:.3f} | "
            f"{temporal['mae']:.2f} | {temporal['coverage']:.3f} | "
            f"{external['mae']:.2f} | {external['coverage']:.3f} | {external['width']:.1f} |")

    def verdict(target: str) -> list:
        r = {m: (i, t, e) for tg, m, i, t, e in rows if tg == target}
        out = []
        for name, j in [("internal", 0), ("temporal", 1), ("external", 2)]:
            ridge, pers = r["ridge"][j], r["persistence"][j]
            beats = ridge["mae"] < pers["mae"]
            in_band = COVERAGE_BAND[0] <= ridge["coverage"] <= COVERAGE_BAND[1]
            out.append(
                f"- {target}, {name}: ridge MAE {ridge['mae']:.2f} vs persistence "
                f"{pers['mae']:.2f} ({'beats' if beats else 'does not beat'}); "
                f"ridge coverage {ridge['coverage']:.3f} "
                f"({'in' if in_band else 'outside'} {COVERAGE_BAND} band).")
        return out

    lines += ["", f"Pass criteria (PROPOSED, pending sign-off): MAE below persistence; "
              f"coverage in {COVERAGE_BAND}.", ""]
    for target in TARGETS:
        lines += verdict(target)
    lines += [
        "",
        "## Notes",
        "",
        "- Persistence and history_mean have no fitted parameters. Their intervals still come "
        "from the calibration split, so the comparison is like for like.",
        "- Interval coverage is the empirical share of test visits inside the interval. A "
        "coverage far below 0.90 means the intervals are too narrow; far above means too wide.",
        "- Synthea's BP dynamics are simulated. These results check the pipeline, not clinical "
        "forecasting skill.",
        "- The feature list (FULL) is inlined in this script for reproducibility; it matches "
        "the 11 features used in Phase 3.",
    ]

    out = REPORTS / "phase5_forecast.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()