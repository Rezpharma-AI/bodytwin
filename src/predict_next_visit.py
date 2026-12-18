"""Next-visit hypertension control prediction (leakage-safe).

Unit: one visit k of a hypertensive patient.
Features use only what was recorded at or before visit k:
  SBP, DBP and controlled status at k; running means of SBP and DBP;
  visit index; days since first visit; age; latest BMI and latest eGFR
  (indexed unit only) at or before k; antihypertensive requests authored
  at or before k.
Target: controlled status at visit k+1 (SBP < 130 and DBP < 80).
Evaluation: 5-fold GroupKFold by patient. Baseline: persistence (predict the
current status). An ablation shows which feature groups add predictive value.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from extract_clinical import ANTIHTN_PATTERN

SILVER = Path("data/silver")
BMI, EGFR = "39156-5", "33914-3"
EGFR_UNIT = "mL/min/{1.73_m2}"

FEATURES = [
    "sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
    "days_since_first", "age", "bmi", "egfr", "antihtn_count",
]


def latest_before(visits: pd.DataFrame, src: pd.DataFrame, name: str) -> pd.DataFrame:
    """Attach the most recent value at or before each visit, per patient."""
    v = visits.assign(t_utc=visits["t_utc"].astype("datetime64[ns, UTC]")).sort_values("t_utc")
    s = src.assign(t_utc=src["t_utc"].astype("datetime64[ns, UTC]")).sort_values("t_utc")
    return pd.merge_asof(
        v, s[["patient_ref", "t_utc", name]],
        on="t_utc", by="patient_ref", direction="backward", allow_exact_matches=True,
    )


def build_dataset() -> pd.DataFrame:
    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    visits["t_utc"] = pd.to_datetime(visits["t_utc"], utc=True)

    # Per-patient history, computed in time order before any merge
    v = visits.sort_values(["patient_ref", "t_utc"]).reset_index(drop=True)
    v["controlled"] = v["controlled"].astype(int)
    g = v.groupby("patient_ref")
    v["visit_idx"] = g.cumcount() + 1
    v["sbp_mean_hist"] = g["sbp"].transform(lambda s: s.expanding().mean())
    v["dbp_mean_hist"] = g["dbp"].transform(lambda s: s.expanding().mean())
    v["days_since_first"] = (v["t_utc"] - g["t_utc"].transform("min")).dt.days
    v["next_controlled"] = g["controlled"].shift(-1)  # target: status at k+1

    # Latest BMI and latest indexed eGFR at or before each visit
    obs = pd.read_parquet(SILVER / "observations.parquet")
    obs["t_utc"] = pd.to_datetime(obs["effective_time"], utc=True)
    bmi_src = obs[(obs.loinc_code == BMI) & obs.value_num.notna()].rename(
        columns={"value_num": "bmi"})[["patient_ref", "t_utc", "bmi"]]
    egfr_src = obs[(obs.loinc_code == EGFR) & (obs.unit_ucum == EGFR_UNIT)
                   & obs.value_num.notna()].rename(
        columns={"value_num": "egfr"})[["patient_ref", "t_utc", "egfr"]]
    v = latest_before(v, bmi_src, "bmi")
    v = latest_before(v, egfr_src, "egfr")

    # Age at visit k
    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    v = v.merge(pts, on="patient_ref", how="left")
    v["age"] = (v["t_utc"].dt.tz_convert(None) - v["birth_date"]).dt.days / 365.25

    # Antihypertensive requests authored at or before visit k
    meds = pd.read_parquet(SILVER / "medreq.parquet")
    meds = meds[meds["display"].fillna("").str.contains(ANTIHTN_PATTERN)]
    med_times = {p: grp["authored_utc"] for p, grp in meds.groupby("patient_ref")}
    counts = []
    for p, t in zip(v["patient_ref"], v["t_utc"]):
        s = med_times.get(p)
        counts.append(0 if s is None else int((s <= t).sum()))
    v["antihtn_count"] = counts

    data = v[v["next_controlled"].notna()].copy()
    data["next_controlled"] = data["next_controlled"].astype(int)
    return data


def cv_scores(data: pd.DataFrame, cols: list, y: np.ndarray, groups: np.ndarray):
    """Grouped 5-fold logistic regression: mean AUC, sd AUC, mean accuracy."""
    Xs = data[cols].to_numpy(dtype=float)
    aucs, accs = [], []
    for tr, te in GroupKFold(n_splits=5).split(Xs, y, groups):
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(max_iter=1000))
        m.fit(Xs[tr], y[tr])
        p = m.predict_proba(Xs[te])[:, 1]
        aucs.append(roc_auc_score(y[te], p))
        accs.append(accuracy_score(y[te], p >= 0.5))
    return float(np.mean(aucs)), float(np.std(aucs)), float(np.mean(accs))


def main() -> None:
    data = build_dataset()
    y = data["next_controlled"].to_numpy()
    groups = data["patient_ref"].to_numpy()
    persistence = data["controlled"].to_numpy()

    print(f"Prediction rows (visit k with a visit k+1): {len(data)}")
    print(f"Patients:                                   {data['patient_ref'].nunique()}")
    print(f"Base rate, control at k+1:                  {y.mean():.1%}")
    print(f"Visits missing BMI / eGFR before k:         "
          f"{data['bmi'].isna().sum()} / {data['egfr'].isna().sum()}")

    # Full model vs persistence
    lr_auc, lr_acc, pe_auc, pe_acc = [], [], [], []
    X = data[FEATURES].to_numpy(dtype=float)
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(max_iter=1000))
        m.fit(X[tr], y[tr])
        prob = m.predict_proba(X[te])[:, 1]
        lr_auc.append(roc_auc_score(y[te], prob))
        lr_acc.append(accuracy_score(y[te], prob >= 0.5))
        pe_auc.append(roc_auc_score(y[te], persistence[te]))
        pe_acc.append(accuracy_score(y[te], persistence[te]))

    print()
    print("Grouped 5-fold, mean (sd) across folds:")
    print(f"  Logistic regression (full)  AUC {np.mean(lr_auc):.3f} ({np.std(lr_auc):.3f})  "
          f"accuracy {np.mean(lr_acc):.3f} ({np.std(lr_acc):.3f})")
    print(f"  Persistence                 AUC {np.mean(pe_auc):.3f} ({np.std(pe_auc):.3f})  "
          f"accuracy {np.mean(pe_acc):.3f} ({np.std(pe_acc):.3f})")

    # Standardized coefficients, fit on all rows
    final = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(max_iter=1000))
    final.fit(X, y)
    coef = pd.Series(final[-1].coef_[0], index=FEATURES)
    print()
    print("Standardized coefficients (fit on all rows):")
    print(coef.sort_values(key=abs, ascending=False).round(3).to_string())

    # Ablation: which feature groups add predictive value?
    base = ["sbp", "dbp"]
    cur = base + ["controlled", "visit_idx"]
    hist = cur + ["sbp_mean_hist", "dbp_mean_hist", "days_since_first"]
    meds_set = hist + ["antihtn_count"]
    steps = [
        ("current BP only", base),
        ("+ controlled, visit index", cur),
        ("+ BP history", hist),
        ("+ medications", meds_set),
        ("+ BMI, eGFR, age (full)", FEATURES),
    ]
    print()
    print("Ablation (grouped 5-fold):")
    for label, cols in steps:
        a, s, acc = cv_scores(data, cols, y, groups)
        print(f"  {label:<28} AUC {a:.3f} ({s:.3f})  accuracy {acc:.3f}")


if __name__ == "__main__":
    main()