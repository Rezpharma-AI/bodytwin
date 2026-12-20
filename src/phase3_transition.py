"""Phase 3 transition targets: loss of control and gain of control (exploratory).

  Loss of control: rows where the patient is controlled at visit k; event = uncontrolled at k+1.
  Gain of control: rows where the patient is uncontrolled at visit k; event = controlled at k+1.

Models (logistic regression, fitted inside each training fold):
  base_rate  constant = event rate in the training rows
  margin     one feature: max(SBP - 130, DBP - 80), the distance to the control threshold
             (control means both are below target, so this single margin is the natural rule)
  bp_only    current SBP and DBP
  bp_hist    SBP, DBP and their running means (BP history)
  full       all 11 model features
Also reported: "no change" (always predict the current status). It is a hard prediction
whose accuracy is 1 - event rate and whose Brier score equals the event rate.

Evaluation: pooled out-of-fold predictions from grouped 5-fold by patient, with a
patient-level bootstrap. Paired differences are computed on the same resampled rows.
With --external-dir, models are fitted on all training rows and scored on the external
cohort with nothing refitted.

Metrics: AUC, average precision (AP; its no-skill value is the event rate), Brier score,
top-decile lift (event rate among the 10% highest predicted risks divided by the overall
event rate), and accuracy at 0.5. With a rare event, accuracy mostly reflects the base rate.

Exploratory: written before any practical-significance threshold was defined.
Writes reports/phase3_transition.md.

Usage: python src\\phase3_transition.py [--external-dir DIR] [--boot 1000] [--seed 42]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from build_dataset import SILVER
from phase3_external import load_dir
from phase3_runb import FULL, REPORTS

FEATURE_SETS = {
    "margin": ["margin"],
    "bp_only": ["sbp", "dbp"],
    "bp_hist": ["sbp", "dbp", "sbp_mean_hist", "dbp_mean_hist"],
    "full": FULL,
}
MODELS = ["base_rate", "margin", "bp_only", "bp_hist", "full"]
PAIRS = [("full", "margin"), ("full", "bp_only"), ("full", "bp_hist"),
         ("bp_hist", "bp_only"), ("bp_only", "margin"), ("margin", "base_rate")]
DIFF_METRICS = ["auc", "ap", "brier", "lift"]
TASKS = [
    ("Loss of control (controlled at k, event = uncontrolled at k+1)", 1, 0),
    ("Gain of control (uncontrolled at k, event = controlled at k+1)", 0, 1),
]


def add_margin(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["margin"] = np.maximum(df["sbp"] - 130.0, df["dbp"] - 80.0)
    return df


def fit_predict(train, ytr, test, cols):
    m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                      LogisticRegression(max_iter=1000))
    m.fit(train[cols].to_numpy(dtype=float), ytr)
    return m.predict_proba(test[cols].to_numpy(dtype=float))[:, 1]


def predict_all(train, ytr, test) -> dict:
    out = {"base_rate": np.full(len(test), float(ytr.mean()))}
    for name, cols in FEATURE_SETS.items():
        out[name] = fit_predict(train, ytr, test, cols)
    return out


def oof_predictions(df, y, groups) -> dict:
    preds = {m: np.zeros(len(df)) for m in MODELS}
    for tr, te in GroupKFold(n_splits=5).split(df, y, groups):
        out = predict_all(df.iloc[tr], y[tr], df.iloc[te])
        for m in MODELS:
            preds[m][te] = out[m]
    return preds


def stats(idx, y, preds) -> dict:
    yy = y[idx]
    n = len(yy)
    base = float(yy.mean())
    k = max(1, int(np.ceil(0.1 * n)))
    out = {"no_change|acc": 1.0 - base, "no_change|brier": base}
    for m in MODELS:
        p = preds[m][idx]
        out[f"{m}|auc"] = float(roc_auc_score(yy, p)) if 0 < yy.sum() < n else np.nan
        out[f"{m}|ap"] = float(average_precision_score(yy, p)) if yy.sum() > 0 else np.nan
        out[f"{m}|brier"] = float(((p - yy) ** 2).mean())
        out[f"{m}|acc"] = float(((p >= 0.5) == yy).mean())
        if m == "base_rate" or base == 0:
            out[f"{m}|lift"] = np.nan
        else:
            top = np.argsort(-p, kind="stable")[:k]
            out[f"{m}|lift"] = float(yy[top].mean() / base)
    return out


def add_diffs(df: pd.DataFrame) -> pd.DataFrame:
    for metric in DIFF_METRICS:
        for a, b in PAIRS:
            df[f"{a}-{b}|{metric}"] = df[f"{a}|{metric}"] - df[f"{b}|{metric}"]
    return df


def bootstrap(y, preds, patients, n_boot, seed) -> pd.DataFrame:
    codes, _ = pd.factorize(patients)
    order = np.argsort(codes, kind="stable")
    counts = np.bincount(codes)
    starts = np.r_[0, np.cumsum(counts)[:-1]]
    rows = [order[s:s + c] for s, c in zip(starts, counts)]
    rng = np.random.default_rng(seed)
    recs = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(rows), len(rows))
        recs.append(stats(np.concatenate([rows[i] for i in pick]), y, preds))
    return pd.DataFrame(recs)


def fmt(pt, lo, hi, d=3) -> str:
    if not np.isfinite(pt):
        return "n/a"
    return f"{pt:.{d}f} ({lo:.{d}f} to {hi:.{d}f})"


def block(title, y, preds, pats, n_boot, seed) -> list:
    n = len(y)
    point = add_diffs(pd.DataFrame([stats(np.arange(n), y, preds)])).iloc[0]
    reps = add_diffs(bootstrap(y, preds, pats, n_boot, seed))
    lo, hi = reps.quantile(0.025), reps.quantile(0.975)

    def g(k, d=3):
        return fmt(point[k], lo[k], hi[k], d)

    base = float(y.mean())
    L = [f"### {title}", "",
         f"Rows {n}. Patients {len(np.unique(pats))}. Events {int(y.sum())} ({base:.1%}). "
         f"Bootstrap: {n_boot} patient-level resamples, seed {seed}, percentile 95% intervals. "
         f"AP no-skill value = event rate = {base:.3f}.", "",
         "| Model | AUC | AP | Brier (lower is better) | Top-decile lift | Accuracy at 0.5 |",
         "|---|---|---|---|---|---|"]
    for m in MODELS:
        L.append(f"| {m} | {g(m + '|auc')} | {g(m + '|ap')} | {g(m + '|brier')} | "
                 f"{g(m + '|lift', 2)} | {g(m + '|acc')} |")
    L.append(f"| no change (hard) | n/a | n/a | {g('no_change|brier')} | n/a | "
             f"{g('no_change|acc')} |")
    L += ["", "Paired differences on the same resampled rows. AUC, AP and lift: positive "
          "favours the first model. Brier: negative favours the first model.", "",
          "| First minus second | AUC | AP | Brier | Top-decile lift | Interval excludes 0 on |",
          "|---|---|---|---|---|---|"]
    for a, b in PAIRS:
        ex = [mt for mt in DIFF_METRICS
              if np.isfinite(point[f"{a}-{b}|{mt}"])
              and not (lo[f"{a}-{b}|{mt}"] <= 0 <= hi[f"{a}-{b}|{mt}"])]
        L.append(f"| {a} - {b} | " + " | ".join(
            g(f"{a}-{b}|{mt}", 3 if mt != "lift" else 2) for mt in DIFF_METRICS)
            + f" | {', '.join(ex) if ex else 'none'} |")
    L.append("")
    return L


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--external-dir", default=None)
    ap.add_argument("--label", default="external cohort")
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    train_ds, m_train = load_dir(SILVER)
    train_ds = add_margin(train_ds)
    ext_ds = None
    if args.external_dir:
        ext_ds, m_ext = load_dir(Path(args.external_dir))
        if m_ext["dataset_sha256"] == m_train["dataset_sha256"]:
            sys.exit("Training and external datasets are identical (same hash).")
        if set(train_ds["patient_ref"]) & set(ext_ds["patient_ref"]):
            sys.exit("Patients appear in both cohorts; the external cohort is not independent.")
        ext_ds = add_margin(ext_ds)

    lines = ["# Phase 3: transition targets (loss and gain of control), exploratory", "",
             f"Training: Run B model_dataset.parquet, {len(train_ds)} rows, "
             f"{train_ds['patient_ref'].nunique()} patients, sha256 "
             f"{m_train['dataset_sha256'][:16]}... (matches manifest).",
             "Synthetic data only. Written before any practical-significance threshold was "
             "defined, so treat every comparison as exploratory. No pass criteria are proposed.",
             "", "How to read this:",
             "- Persistence cannot score on these targets. 'No change' predicts the current "
             "status, so its accuracy is 1 - event rate and its Brier score equals the event "
             "rate.",
             "- With a rare event, accuracy at 0.5 mostly reflects the base rate. Use AUC, AP "
             "and top-decile lift to judge ranking.",
             "- 'margin' is the single distance to the control threshold, max(SBP - 130, "
             "DBP - 80). A logistic model on SBP - 130 and DBP - 80 separately is identical to "
             "'bp_only', because shifting features by constants only moves the intercept; "
             "'margin' is a genuinely different, simpler baseline.",
             "- 'bp_hist' adds running means of SBP and DBP. In Synthea these estimate a "
             "patient's own BP level, which is a property of the simulator, not clinical "
             "signal.", ""]

    for title, status, event_label in TASKS:
        sub = train_ds[train_ds["controlled"] == status].reset_index(drop=True)
        y = (sub["label"] == event_label).astype(int).to_numpy()
        pats = sub["patient_ref"].to_numpy()
        print(f"{title}: {len(sub)} rows, event rate {y.mean():.3f}")
        preds = oof_predictions(sub, y, pats)
        lines += [f"## {title}", ""]
        lines += block("Run B, grouped 5-fold by patient (pooled out-of-fold)", y, preds, pats,
                       args.boot, args.seed)
        if ext_ds is not None:
            esub = ext_ds[ext_ds["controlled"] == status].reset_index(drop=True)
            ey = (esub["label"] == event_label).astype(int).to_numpy()
            epreds = predict_all(sub, y, esub)
            lines += block(f"External: {args.label} (fitted on Run B, nothing refit)", ey, epreds,
                           esub["patient_ref"].to_numpy(), args.boot, args.seed)

    lines += ["## Caveats", "",
              "- Intervals resample patients, not rows, and do not include variability from "
              "fitting. Fold standard deviations are not confidence intervals.",
              "- Many comparisons are reported without multiplicity adjustment.",
              "- Exploratory: no practical-significance threshold existed when this was run.",
              "- Every feature here comes from the simulator's module logic. A gain from BP "
              "history shows the simulator has patient-level BP baselines, not that history "
              "predicts clinical deterioration.", ""]
    out = REPORTS / "phase3_transition.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
