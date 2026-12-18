"""Phase 4: external validation of the Phase 3 models on the California cohort.

Models are fit once on all Massachusetts rows, then applied to California
without refitting. Reports discrimination, Brier, ECE, calibration, label base
rates and feature shift. The ECE threshold is the proposed value from Phase 3.

Run from the Massachusetts repo (body-twin). The California dataset comes from
the body-twin_ca workspace.
"""
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score

from train_baseline import BP_ONLY, ECE_PROPOSED, FULL, calib_table, ece, fit_predict

MA_DATASET = Path("data/silver/model_dataset.parquet")
CA_DATASET = Path(r"D:\bodytwin\body-twin_ca\data\silver\model_dataset.parquet")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)


def load(path: Path) -> pd.DataFrame:
    ds = pd.read_parquet(path)
    for c in ["as_of", "label_time"]:
        ds[c] = pd.to_datetime(ds[c], utc=True)
    return ds


def main() -> None:
    ma = load(MA_DATASET)
    ca = load(CA_DATASET)
    y = ca["label"].to_numpy()

    models = {"persistence": None, "bp_only": BP_ONLY, "full": FULL}
    preds = ca[["patient_ref", "as_of", "label"]].copy()
    perf_rows = []
    for name, cols in models.items():
        p = fit_predict(ma, ca, cols)
        preds[f"p_{name}"] = p
        perf_rows.append(
            f"| {name} | {roc_auc_score(y, p):.3f} | {brier_score_loss(y, p):.3f} | "
            f"{ece(y, p):.3f} | {accuracy_score(y, p >= 0.5):.3f} |"
        )

    full_p = preds["p_full"].to_numpy()
    full_ece = ece(y, full_p)
    verdict = "meets" if full_ece <= ECE_PROPOSED else "does not meet"

    shift = pd.DataFrame({
        "MA mean": ma[FULL].mean(),
        "CA mean": ca[FULL].mean(),
        "MA missing %": ma[FULL].isna().mean() * 100,
        "CA missing %": ca[FULL].isna().mean() * 100,
    }).round(2)

    lines = [
        "# Phase 4 external validation: California cohort",
        "",
        "Models fit on all Massachusetts rows, then applied to California without refitting.",
        f"Massachusetts: {len(ma)} rows, {ma['patient_ref'].nunique()} patients, "
        f"control base rate {ma['label'].mean():.1%}.",
        f"California: {len(ca)} rows, {ca['patient_ref'].nunique()} patients, "
        f"control base rate {ca['label'].mean():.1%}.",
        "",
        "## Performance on California",
        "",
        "| Model | AUC | Brier | ECE | Accuracy |",
        "|---|---|---|---|---|",
        *perf_rows,
        "",
        f"Calibration threshold (PROPOSED, pending sign-off): ECE <= {ECE_PROPOSED}. "
        f"Full model external ECE {full_ece:.3f} {verdict} it.",
        "",
        "## Calibration, full model, California",
        "",
        calib_table(y, full_p).to_markdown(index=False),
        "",
        "## Feature shift (Massachusetts vs California)",
        "",
        shift.to_markdown(),
        "",
        "## Notes",
        "",
        "- California is a separate simulated population, not a real site. It tests whether "
        "the model transfers across simulated populations, which is weaker than an external "
        "clinical site.",
        "- The imputer uses Massachusetts medians (frozen). Missing rates in the feature shift "
        "table show where that matters.",
    ]

    out_rep = REPORTS / "phase4_external.md"
    out_pred = Path("data/silver/phase4_predictions.parquet")
    preds.to_parquet(out_pred, index=False)
    out_rep.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out_rep}")
    print(f"Written: {out_pred}")


if __name__ == "__main__":
    main()