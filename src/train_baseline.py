"""Phase 3: baseline models with internal and temporal validation, and calibration.

Models (standardized logistic regression, median-imputed; persistence has no model):
  persistence : predict the current control status
  bp_only     : current SBP and DBP
  full        : all features in model_dataset.parquet

Validation:
  internal : 5-fold GroupKFold by patient, all rows
  temporal : train on rows whose label is known before the cutoff (label_time < cutoff),
             test on rows with as_of >= cutoff. Cutoff = 80th percentile of as_of.
             Train rows never use a label from after the cutoff.

Calibration: Brier score, expected calibration error (ECE, from calibration.py),
and a binned predicted-vs-observed table on the temporal test set. Binary predictors
(persistence) are binned by their predicted value; continuous ones by quantile.

Writes reports/phase3_validation.md and data/silver/phase3_predictions.parquet.
The calibration threshold used in the report is PROPOSED and needs sign-off.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from calibration import calib_table, ece

SILVER = Path("data/silver")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

FULL = ["sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
        "days_since_first", "age", "bmi", "egfr", "antihtn_count"]
BP_ONLY = ["sbp", "dbp"]
MODELS = {"persistence": None, "bp_only": BP_ONLY, "full": FULL}
CUTOFF_Q = 0.8
ECE_PROPOSED = 0.05


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, cols):
    if cols is None:
        return test["controlled"].to_numpy(float)
    m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                      LogisticRegression(max_iter=1000))
    m.fit(train[cols].to_numpy(float), train["label"].to_numpy())
    return m.predict_proba(test[cols].to_numpy(float))[:, 1]


def internal_cv(ds: pd.DataFrame, cols):
    y = ds["label"].to_numpy()
    groups = ds["patient_ref"].to_numpy()
    aucs, briers = [], []
    for tr, te in GroupKFold(n_splits=5).split(ds, y, groups):
        p = fit_predict(ds.iloc[tr], ds.iloc[te], cols)
        aucs.append(roc_auc_score(y[te], p))
        briers.append(brier_score_loss(y[te], p))
    return float(np.mean(aucs)), float(np.std(aucs)), float(np.mean(briers))


def main() -> None:
    ds = pd.read_parquet(SILVER / "model_dataset.parquet")
    ds["as_of"] = pd.to_datetime(ds["as_of"], utc=True)
    ds["label_time"] = pd.to_datetime(ds["label_time"], utc=True)
    ds = ds.sort_values(["as_of", "patient_ref"]).reset_index(drop=True)

    cutoff = ds["as_of"].iloc[int(len(ds) * CUTOFF_Q)]
    train = ds[ds["label_time"] < cutoff]
    test = ds[ds["as_of"] >= cutoff]
    y_test = test["label"].to_numpy()

    lines = [
        "# Phase 3 validation: baseline models",
        "",
        f"Temporal cutoff: {cutoff}",
        f"Internal (5-fold by patient): {len(ds)} rows, {ds['patient_ref'].nunique()} patients.",
        f"Temporal: train {len(train)} rows (labels before cutoff), "
        f"test {len(test)} rows (visits from cutoff on), "
        f"{test['patient_ref'].nunique()} test patients.",
        "",
        "## Results",
        "",
        "| Model | Internal AUC (sd) | Internal Brier | Temporal AUC | Temporal Brier | Temporal ECE | Temporal accuracy |",
        "|---|---|---|---|---|---|---|",
    ]

    preds = test[["patient_ref", "as_of", "label"]].copy()
    temporal_tables = {}
    for name, cols in MODELS.items():
        i_auc, i_sd, i_brier = internal_cv(ds, cols)
        p = fit_predict(train, test, cols)
        t_auc = roc_auc_score(y_test, p)
        t_brier = brier_score_loss(y_test, p)
        t_ece = ece(y_test, p)
        t_acc = accuracy_score(y_test, p >= 0.5)
        lines.append(f"| {name} | {i_auc:.3f} ({i_sd:.3f}) | {i_brier:.3f} | "
                     f"{t_auc:.3f} | {t_brier:.3f} | {t_ece:.3f} | {t_acc:.3f} |")
        preds[f"p_{name}"] = p
        temporal_tables[name] = calib_table(y_test, p)

    full_ece = ece(y_test, preds["p_full"].to_numpy())
    verdict = "meets" if full_ece <= ECE_PROPOSED else "does not meet"
    lines += [
        "",
        f"Calibration threshold (PROPOSED, pending sign-off): ECE <= {ECE_PROPOSED}. "
        f"Full model temporal ECE {full_ece:.3f} {verdict} it.",
        "",
        "## Calibration table, full model, temporal test",
        "",
        temporal_tables["full"].to_markdown(index=False),
        "",
        "## Calibration table, persistence, temporal test",
        "",
        temporal_tables["persistence"].to_markdown(index=False),
        "",
        "## Notes",
        "",
        "- Survival model and mechanistic or pharmacokinetic modules are not included yet.",
        "- The temporal test uses patients who also appear in training, because a time split "
        "cannot hold patients out. This is a weaker test than a site or population split.",
        "- Synthea's control dynamics are simulated. These results check the pipeline, "
        "not clinical performance.",
    ]

    scaler_model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                 LogisticRegression(max_iter=1000))
    scaler_model.fit(train[FULL].to_numpy(float), train["label"].to_numpy())
    coef = pd.Series(scaler_model[-1].coef_[0], index=FULL)
    lines += ["", "## Standardized coefficients, full model, fit on temporal train",
              "", coef.sort_values(key=abs, ascending=False).round(3).to_frame("coef").to_markdown()]

    out_pred = SILVER / "phase3_predictions.parquet"
    preds.to_parquet(out_pred, index=False)
    out_rep = REPORTS / "phase3_validation.md"
    out_rep.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out_rep}")
    print(f"Written: {out_pred}")


if __name__ == "__main__":
    main()