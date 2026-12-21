"""Phase 5 add-on: patient-level bootstrap intervals for the BP forecast (exploratory).

Re-uses forecast_bp.py (same features, splits, calibration) and adds, per evaluation:
  - MAE of persistence, history_mean, ridge with 95% intervals
  - paired MAE difference ridge - persistence and ridge - history_mean (negative = ridge better)
  - relative MAE reduction versus persistence
  - ridge 90%-interval coverage with a 95% interval
Evaluations: internal (grouped 5-fold by patient, out-of-fold rows pooled, so numbers can
differ slightly from the fold means in phase5_forecast.md), temporal, external (California).
Bootstrap resamples patients, seed 42, percentile intervals. Intervals do not include
model-fitting variability. Writes reports/phase5_intervals.md.

Usage (from the Run B folder): python src\\phase5_intervals.py [--boot 1000]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

import forecast_bp as fb

METHODS = fb.METHODS


def eval_rows(train, test, target, method):
    ordered = train.sort_values("as_of")
    n_cal = max(1, int(len(ordered) * fb.CAL_FRAC))
    fit_df, cal_df = ordered.iloc[:-n_cal], ordered.iloc[-n_cal:]
    resid = cal_df[target].to_numpy(float) - fb.point(fit_df, cal_df, method, target)
    lo, hi = np.quantile(resid, [0.05, 0.95])
    pred = fb.point(fit_df, test, method, target)
    y = test[target].to_numpy(float)
    return np.abs(y - pred), ((y >= pred + lo) & (y <= pred + hi)).astype(float)


def gather(train_test_pairs, target):
    """Return dict method -> (abs_err, covered) and the patient array, pooled over pairs."""
    out = {m: ([], []) for m in METHODS}
    pats = []
    for tr, te in train_test_pairs:
        pats.append(te["patient_ref"].to_numpy())
        for m in METHODS:
            e, c = eval_rows(tr, te, target, m)
            out[m][0].append(e)
            out[m][1].append(c)
    res = {m: (np.concatenate(v[0]), np.concatenate(v[1])) for m, v in out.items()}
    return res, np.concatenate(pats)


def boot(res, pats, n_boot, seed):
    codes, uniq = pd.factorize(pats)
    P = len(uniq)
    n_p = np.bincount(codes, minlength=P).astype(float)
    s_err = {m: np.bincount(codes, weights=res[m][0], minlength=P) for m in METHODS}
    s_cov = np.bincount(codes, weights=res["ridge"][1], minlength=P)
    rng = np.random.default_rng(seed)

    def stats(w):
        n = (w * n_p).sum()
        mae = {m: (w * s_err[m]).sum() / n for m in METHODS}
        return {
            **{f"mae_{m}": mae[m] for m in METHODS},
            "d_pers": mae["ridge"] - mae["persistence"],
            "d_hist": mae["ridge"] - mae["history_mean"],
            "rel_pers": (mae["persistence"] - mae["ridge"]) / mae["persistence"],
            "cov": (w * s_cov).sum() / n,
        }

    point = stats(np.ones(P))
    reps = pd.DataFrame([stats(np.bincount(rng.integers(0, P, P), minlength=P).astype(float))
                         for _ in range(n_boot)])
    lo, hi = reps.quantile(0.025), reps.quantile(0.975)
    return point, lo, hi, len(pats), P


def f(point, lo, hi, k, d=2):
    return f"{point[k]:.{d}f} ({lo[k]:.{d}f} to {hi[k]:.{d}f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    ma = fb.load(fb.MA_SILVER).sort_values(["as_of", "patient_ref"]).reset_index(drop=True)
    ca = fb.load(fb.CA_SILVER)
    cutoff = ma["as_of"].iloc[int(len(ma) * fb.CUTOFF_Q)]
    t_train = ma[ma["label_time"] < cutoff]
    t_test = ma[ma["as_of"] >= cutoff]
    folds = [(ma.iloc[tr], ma.iloc[te]) for tr, te in
             GroupKFold(n_splits=5).split(ma, groups=ma["patient_ref"].to_numpy())]
    evals = [("internal (grouped 5-fold, pooled)", folds),
             ("temporal", [(t_train, t_test)]),
             ("external (California)", [(ma, ca)])]

    L = ["# Phase 5: bootstrap intervals for the BP forecast (exploratory)", "",
         f"Source: forecast_bp.py logic. Bootstrap: {a.boot} patient-level resamples, seed "
         f"{a.seed}, percentile 95% intervals. Intervals do not include fitting variability. "
         "Exploratory: no practical-significance threshold was fixed beforehand.", "",
         "Difference rows: negative MAE difference means ridge is better. Relative reduction is "
         "(persistence MAE - ridge MAE) / persistence MAE.", ""]
    for target in fb.TARGETS:
        L += [f"## {target}", "",
              "| Evaluation | Rows (patients) | MAE persistence | MAE history mean | MAE ridge | "
              "Ridge - persistence | Ridge - history mean | Relative reduction vs persistence | "
              "Ridge coverage |", "|---|---|---|---|---|---|---|---|---|"]
        for name, pairs in evals:
            res, pats = gather(pairs, target)
            pt, lo, hi, n, P = boot(res, pats, a.boot, a.seed)
            L.append(f"| {name} | {n} ({P}) | {f(pt, lo, hi, 'mae_persistence')} | "
                     f"{f(pt, lo, hi, 'mae_history_mean')} | {f(pt, lo, hi, 'mae_ridge')} | "
                     f"{f(pt, lo, hi, 'd_pers', 3)} | {f(pt, lo, hi, 'd_hist', 3)} | "
                     f"{f(pt, lo, hi, 'rel_pers', 3)} | {f(pt, lo, hi, 'cov', 3)} |")
            print(name, target, "done")
        L.append("")
    out = fb.REPORTS / "phase5_intervals.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"Written: {out}")


if __name__ == "__main__":
    main()
