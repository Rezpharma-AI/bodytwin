"""Phase 3 validation on Run B: next-visit hypertension control.

Reads the validated data/silver/model_dataset.parquet (refuses to run if its hash
differs from model_manifest.json). Compares three models on identical rows:

  full         logistic regression, all 11 features
  bp_only      logistic regression, current SBP and DBP
  persistence  P(label = 1 | controlled at k), estimated on the training rows only,
               so AUC and Brier are comparable to the other two

Two evaluations:
  A. Grouped 5-fold by patient. Every row is predicted by a model that never saw
     its patient. Metrics are computed on the pooled out-of-fold predictions.
  B. Temporal split. Train on rows whose label_time is before the cutoff, test on
     rows with as_of at or after it. Training patients reappear in the test period.

Uncertainty: patient-level bootstrap (resample patients with replacement, keep all
of a patient's rows). Paired differences are computed inside each replicate, on
the same resampled rows.

Also reported: metrics by current control status, transition rows (label differs
from current status), and calibration with distinct patients per bin.

No pass criteria are proposed here. Writes reports/phase3_runb.md.

Usage: python src\\phase3_runb.py [--boot 1000] [--seed 42]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from build_dataset import SILVER, dataset_hash, utc

REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

FULL = ["sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
        "days_since_first", "age", "bmi", "egfr", "antihtn_count"]
BP_ONLY = ["sbp", "dbp"]
MODELS = ["full", "bp_only", "persistence"]
PAIRS = [("full", "persistence"), ("full", "bp_only"), ("bp_only", "persistence")]
METRICS = ["acc", "brier", "auc", "ece"]
CUTOFF_Q = 0.8
N_BINS = 10
TIME_COLS = ["as_of", "label_time", "bmi_time", "egfr_time", "last_antihtn_time"]


# ----------------------------------------------------------------------------- data
def load() -> tuple[pd.DataFrame, dict]:
    ds = pd.read_parquet(SILVER / "model_dataset.parquet")
    for c in TIME_COLS:
        ds[c] = utc(ds[c])
    manifest = json.loads((SILVER / "model_manifest.json").read_text(encoding="utf-8"))
    if dataset_hash(ds) != manifest["dataset_sha256"]:
        sys.exit("model_dataset.parquet does not match model_manifest.json. "
                 "Rerun build_dataset.py and leakage_checks.py first.")
    return ds, manifest


# --------------------------------------------------------------------------- models
def fit_predict(train: pd.DataFrame, test: pd.DataFrame, cols: list) -> np.ndarray:
    m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                      LogisticRegression(max_iter=1000))
    m.fit(train[cols].to_numpy(dtype=float), train["label"].to_numpy())
    return m.predict_proba(test[cols].to_numpy(dtype=float))[:, 1]


def persistence_prob(train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
    rate = train.groupby("controlled")["label"].mean()
    fallback = test["controlled"].astype(float)  # only used if a class is absent in train
    return test["controlled"].map(rate).fillna(fallback).to_numpy(dtype=float)


def predict_all(train: pd.DataFrame, test: pd.DataFrame) -> dict:
    return {"full": fit_predict(train, test, FULL),
            "bp_only": fit_predict(train, test, BP_ONLY),
            "persistence": persistence_prob(train, test)}


def oof_predictions(ds: pd.DataFrame) -> dict:
    preds = {m: np.zeros(len(ds)) for m in MODELS}
    for tr, te in GroupKFold(n_splits=5).split(ds, ds["label"], ds["patient_ref"]):
        out = predict_all(ds.iloc[tr], ds.iloc[te])
        for m in MODELS:
            preds[m][te] = out[m]
    return preds


# -------------------------------------------------------------------------- metrics
def auc(y, p) -> float:
    return float(roc_auc_score(y, p)) if 0 < y.sum() < len(y) else np.nan


def make_edges(p: np.ndarray) -> np.ndarray:
    """Interior bin edges: midpoints if p takes few distinct values, else deciles."""
    u = np.unique(p)
    if len(u) <= N_BINS:
        return (u[:-1] + u[1:]) / 2
    return np.unique(np.quantile(p, np.linspace(0, 1, N_BINS + 1)[1:-1]))


def ece(y, p, edges) -> float:
    b = np.digitize(p, edges)
    k = len(edges) + 1
    sp = np.bincount(b, weights=p, minlength=k)
    sy = np.bincount(b, weights=y, minlength=k)
    return float(np.abs(sp - sy).sum() / len(y))


def stats(idx, y, ctrl, preds, edges) -> dict:
    yy, cc = y[idx], ctrl[idx]
    out = {}
    trans = yy != cc
    for m in MODELS:
        p = preds[m][idx]
        hit = (p >= 0.5) == yy
        out[f"{m}|acc"] = float(hit.mean())
        out[f"{m}|brier"] = float(((p - yy) ** 2).mean())
        out[f"{m}|auc"] = auc(yy, p)
        out[f"{m}|ece"] = ece(yy, p, edges[m])
        for s in (1, 0):
            mask = cc == s
            out[f"{m}|acc|c{s}"] = float(hit[mask].mean()) if mask.any() else np.nan
            out[f"{m}|brier|c{s}"] = float(((p - yy)[mask] ** 2).mean()) if mask.any() else np.nan
            out[f"{m}|auc|c{s}"] = auc(yy[mask], p[mask]) if mask.any() else np.nan
        out[f"{m}|trans_acc"] = float(hit[trans].mean()) if trans.any() else np.nan
        out[f"{m}|stable_acc"] = float(hit[~trans].mean()) if (~trans).any() else np.nan
    return out


def add_diffs(df: pd.DataFrame) -> pd.DataFrame:
    for metric in METRICS:
        for a, b in PAIRS:
            df[f"{a}-{b}|{metric}"] = df[f"{a}|{metric}"] - df[f"{b}|{metric}"]
    return df


def bootstrap(y, ctrl, preds, edges, patients, n_boot, seed) -> pd.DataFrame:
    codes, _ = pd.factorize(patients)
    order = np.argsort(codes, kind="stable")
    counts = np.bincount(codes)
    starts = np.r_[0, np.cumsum(counts)[:-1]]
    rows = [order[s:s + c] for s, c in zip(starts, counts)]
    rng = np.random.default_rng(seed)
    recs = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(rows), len(rows))
        idx = np.concatenate([rows[i] for i in pick])
        recs.append(stats(idx, y, ctrl, preds, edges))
    return pd.DataFrame(recs)


def fmt(pt, lo, hi, d=3) -> str:
    return f"{pt:.{d}f} ({lo:.{d}f} to {hi:.{d}f})"


def calibration_table(y, p, pats) -> tuple[list, float]:
    edges = make_edges(p)
    b = np.digitize(p, edges)
    df = pd.DataFrame({"bin": b, "y": y, "p": p, "pat": pats})
    g = df.groupby("bin")
    t = pd.DataFrame({"rows": g.size(), "patients": g["pat"].nunique(),
                      "pred": g["p"].mean(), "obs": g["y"].mean()})
    t["gap"] = (t["pred"] - t["obs"]).abs()
    e = float((t["gap"] * t["rows"]).sum() / t["rows"].sum())
    lines = ["| Bin | Rows | Distinct patients | Mean predicted | Observed | Abs gap |",
             "|---|---|---|---|---|---|"]
    for i, r in t.iterrows():
        lines.append(f"| {i + 1} | {int(r.rows)} | {int(r.patients)} | {r.pred:.3f} | "
                     f"{r.obs:.3f} | {r.gap:.3f} |")
    lines.append(f"| all | {int(t.rows.sum())} | {len(np.unique(pats))} | | | ECE {e:.4f} |")
    return lines, e


# --------------------------------------------------------------------------- report
def block(title, y, ctrl, preds, pats, n_boot, seed) -> list:
    n = len(y)
    edges = {m: make_edges(preds[m]) for m in MODELS}
    point = add_diffs(pd.DataFrame([stats(np.arange(n), y, ctrl, preds, edges)])).iloc[0]
    reps = add_diffs(bootstrap(y, ctrl, preds, edges, pats, n_boot, seed))
    lo, hi = reps.quantile(0.025), reps.quantile(0.975)

    def g(k, d=3):
        return fmt(point[k], lo[k], hi[k], d)

    L = [f"## {title}", "",
         f"Rows {n}. Patients {len(np.unique(pats))}. Base rate of label = 1: {y.mean():.3f}. "
         f"Bootstrap: {n_boot} patient-level resamples, seed {seed}, percentile 95% intervals.", "",
         "### Overall", "",
         "| Model | Accuracy | Brier (lower is better) | AUC | ECE |", "|---|---|---|---|---|"]
    for m in MODELS:
        L.append(f"| {m} | {g(m + '|acc')} | {g(m + '|brier')} | {g(m + '|auc')} | "
                 f"{g(m + '|ece')} |")
    L += ["", "Persistence is a two-valued probability here, so its AUC has ties and its ECE "
          "is a calibration of two points.", "",
          "### Paired differences (same resampled rows)", "",
          "Accuracy and AUC: positive favours the first model. Brier and ECE: negative "
          "favours the first model.", "",
          "| First minus second | Accuracy | Brier | AUC | ECE | Interval excludes 0 on |",
          "|---|---|---|---|---|---|"]
    for a, b in PAIRS:
        ex = [mt for mt in METRICS if not (lo[f"{a}-{b}|{mt}"] <= 0 <= hi[f"{a}-{b}|{mt}"])]
        L.append(f"| {a} - {b} | " + " | ".join(g(f"{a}-{b}|{mt}") for mt in METRICS)
                 + f" | {', '.join(ex) if ex else 'none'} |")

    L += ["", "### By current control status", "",
          "| Current status | Rows | Patients | Model | Accuracy | Brier | AUC |",
          "|---|---|---|---|---|---|---|"]
    for s, name in ((1, "controlled"), (0, "uncontrolled")):
        mask = ctrl == s
        for m in MODELS:
            L.append(f"| {name} | {int(mask.sum())} | {len(np.unique(pats[mask]))} | {m} | "
                     f"{g(f'{m}|acc|c{s}')} | {g(f'{m}|brier|c{s}')} | {g(f'{m}|auc|c{s}')} |")

    trans = y != ctrl
    p1 = y[ctrl == 1].mean() if (ctrl == 1).any() else float("nan")
    p0 = y[ctrl == 0].mean() if (ctrl == 0).any() else float("nan")
    hard = (p1 > 0.5) and (p0 < 0.5)
    L += ["", "### Transition rows", "",
          f"Rows where the next status differs from the current one: {int(trans.sum())} of {n} "
          f"({trans.mean():.1%}), {len(np.unique(pats[trans]))} patients. Stable rows are the "
          f"rest. Observed P(control at k+1 | controlled at k) = {p1:.3f}; "
          f"P(control at k+1 | uncontrolled at k) = {p0:.3f}. "
          + ("Both sit on the persistence side of 0.5, so thresholded persistence repeats the "
             "current status and scores 0 on transition rows by construction."
             if hard else
             "These do NOT both sit on the persistence side of 0.5, so thresholded persistence "
             "does not always repeat the current status and its transition accuracy is not 0 "
             "by construction."), "",
          "| Model | Accuracy on transition rows | Accuracy on stable rows |", "|---|---|---|"]
    for m in MODELS:
        L.append(f"| {m} | {g(m + '|trans_acc')} | {g(m + '|stable_acc')} |")

    cal, _ = calibration_table(y, preds["full"], pats)
    L += ["", "### Calibration, full model (deciles of predicted probability)", ""] + cal + [""]
    return L


def reliability_plot(panels: list, path: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    fig, axes = plt.subplots(1, len(panels), figsize=(5 * len(panels), 4.5), squeeze=False)
    for ax, (title, y, p) in zip(axes[0], panels):
        b = np.digitize(p, make_edges(p))
        df = pd.DataFrame({"b": b, "y": y, "p": p}).groupby("b").mean()
        ax.plot([0, 1], [0, 1], "k--", lw=1)
        ax.plot(df["p"], df["y"], "o-")
        ax.set_xlabel("Mean predicted")
        ax.set_ylabel("Observed")
        ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    ds, manifest = load()
    ds = ds.sort_values(["patient_ref", "as_of"]).reset_index(drop=True)
    lines = ["# Phase 3 validation, Run B (next-visit hypertension control)", "",
             f"Dataset: model_dataset.parquet, {len(ds)} rows, {ds['patient_ref'].nunique()} "
             f"patients, sha256 {manifest['dataset_sha256'][:16]}... (matches manifest).",
             "Synthetic data only. Results describe Synthea module logic, not clinical "
             "physiology. No pass criteria are proposed here.", ""]

    # A. grouped 5-fold, pooled out-of-fold
    print("Grouped 5-fold predictions...")
    oof = oof_predictions(ds)
    y, ctrl = ds["label"].to_numpy(), ds["controlled"].to_numpy()
    pats = ds["patient_ref"].to_numpy()
    print("Bootstrap A...")
    lines += block("A. Grouped 5-fold by patient (pooled out-of-fold predictions)",
                   y, ctrl, oof, pats, args.boot, args.seed)

    # B. temporal split
    print("Temporal split...")
    t = ds.sort_values("as_of").reset_index(drop=True)
    cutoff = t["as_of"].iloc[int(len(t) * CUTOFF_Q)]
    train, test = t[t["label_time"] < cutoff], t[t["as_of"] >= cutoff].reset_index(drop=True)
    overlap = len(set(train["patient_ref"]) & set(test["patient_ref"]))
    tp = predict_all(train, test)
    print("Bootstrap B...")
    lines += [f"Temporal split cutoff (UTC): {cutoff}. Train: label_time before cutoff, "
              f"{len(train)} rows, {train['patient_ref'].nunique()} patients. Test: as_of at or "
              f"after cutoff, {len(test)} rows, {test['patient_ref'].nunique()} patients. "
              f"{overlap} test patients also appear in training: a time split cannot hold "
              "patients out.", ""]
    lines += block("B. Temporal split", test["label"].to_numpy(), test["controlled"].to_numpy(),
                   tp, test["patient_ref"].to_numpy(), args.boot, args.seed)

    plotted = reliability_plot(
        [("Grouped 5-fold, full model", y, oof["full"]),
         ("Temporal test, full model", test["label"].to_numpy(), tp["full"])],
        REPORTS / "phase3_runb_reliability.png")
    if plotted:
        lines += ["Reliability diagram: reports/phase3_runb_reliability.png", ""]

    lines += ["## Caveats", "",
              "- Intervals resample patients, not rows. They reflect sampling of patients in "
              "this one simulated cohort, not uncertainty about real populations.",
              "- Pooled out-of-fold predictions come from five different fitted models. The "
              "bootstrap does not refit models, so it does not capture training-set variability.",
              "- ECE intervals are biased upward when the true calibration gap is near zero "
              "(each bin gap is an absolute value of a noisy difference), so a point estimate can "
              "sit at or below the lower bound. Compare ECE with caution; Brier is more stable.",
              "- Persistence uses training-set rates, so it is a fair probabilistic baseline "
              "but still a two-point score.",
              "- The temporal split reuses training patients. External validation (California "
              "at Run B scale) is not yet done.",
              "- Several comparisons are reported without multiplicity adjustment. Read the "
              "paired differences, not the individual intervals, to compare models.", ""]

    out = REPORTS / "phase3_runb.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
