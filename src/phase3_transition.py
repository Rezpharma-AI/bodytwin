"""Phase 3 Transition Targets: Loss of Control and Gain of Control.

Evaluates whether the model can predict a *change* in status, rather than 
just persistence. Compares Full model, BP-only, and a Distance-to-Threshold 
baseline (margin_sbp = sbp - 130, margin_dbp = dbp - 80).
"""
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score, brier_score_loss
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

SILVER = Path("data/silver")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

FEATURES = [
    "sbp", "dbp", "controlled", "visit_idx", "sbp_mean_hist", "dbp_mean_hist",
    "days_since_first", "age", "bmi", "egfr", "antihtn_count",
]

def evaluate_task(name: str, data: pd.DataFrame, y: np.ndarray, groups: np.ndarray):
    """Evaluate models on a specific transition task."""
    print(f"\n--- {name} ---")
    print(f"Rows: {len(data)}, Patients: {data['patient_ref'].nunique()}, Base rate (event): {y.mean():.1%}")
    
    # Precompute distance features (no missing values, so no imputer needed)
    X_dist = np.column_stack((data["sbp"] - 130, data["dbp"] - 80))
    X_bp = data[["sbp", "dbp"]].to_numpy(dtype=float)
    X_full = data[FEATURES].to_numpy(dtype=float)
    
    # Persistence for transition tasks always predicts "no change" (majority class)
    # If task is "loss of control" (currently controlled=1, target=0), persistence predicts 1.
    # Accuracy of persistence is simply 1 - base_rate.
    persist_pred = np.zeros_like(y) if y.mean() > 0.5 else np.ones_like(y)
    persist_acc = accuracy_score(y, persist_pred)
    persist_brier = brier_score_loss(y, persist_pred.astype(float))
    
    results = {"Model": [], "Accuracy": [], "Brier": [], "AUC": []}
    
    # Define pipelines
    pipelines = {
        "Distance-to-threshold": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "BP-only": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)),
        "Full": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)),
    }
    
    X_dict = {
        "Distance-to-threshold": X_dist,
        "BP-only": X_bp,
        "Full": X_full,
    }
    
    for model_name, pipe in pipelines.items():
        aucs, accs, briers = [], [], []
        for tr, te in GroupKFold(n_splits=5).split(X_full, y, groups):
            pipe.fit(X_dict[model_name][tr], y[tr])
            prob = pipe.predict_proba(X_dict[model_name][te])[:, 1]
            pred = (prob >= 0.5).astype(int)
            
            aucs.append(roc_auc_score(y[te], prob))
            accs.append(accuracy_score(y[te], pred))
            briers.append(brier_score_loss(y[te], prob))
            
        results["Model"].append(model_name)
        results["Accuracy"].append(f"{np.mean(accs):.3f} ({np.std(accs):.3f})")
        results["Brier"].append(f"{np.mean(briers):.3f} ({np.std(briers):.3f})")
        results["AUC"].append(f"{np.mean(aucs):.3f} ({np.std(aucs):.3f})")
        
    # Add persistence
    results["Model"].append("Persistence (no change)")
    results["Accuracy"].append(f"{persist_acc:.3f}")
    results["Brier"].append(f"{persist_brier:.3f}")
    results["AUC"].append("N/A (hard prediction)")
    
    df = pd.DataFrame(results)
    print(df.to_markdown(index=False))
    return df.to_markdown(index=False)

def main():
    ds = pd.read_parquet(SILVER / "model_dataset.parquet")
    y = ds["label"].to_numpy()
    groups = ds["patient_ref"].to_numpy()
    
    lines = [
        "# Phase 3: Transition Targets (Loss and Gain of Control)",
        "",
        "Evaluates whether the model can predict a *change* in status, rather than just persistence.",
        "Baseline: Distance-to-threshold (logistic regression on `sbp - 130` and `dbp - 80`).",
        "",
    ]
    
    # Task 1: Loss of Control (Currently controlled = 1, Target = 0)
    loss_data = ds[ds["controlled"] == 1].copy()
    loss_data["target"] = (loss_data["label"] == 0).astype(int)
    lines.append("## Task 1: Loss of Control (Currently Controlled -> Uncontrolled at k+1)")
    lines.append(evaluate_task("Loss of Control", loss_data, loss_data["target"].to_numpy(), loss_data["patient_ref"].to_numpy()))
    
    # Task 2: Gain of Control (Currently uncontrolled = 0, Target = 1)
    gain_data = ds[ds["controlled"] == 0].copy()
    gain_data["target"] = (gain_data["label"] == 1).astype(int)
    lines.append("\n## Task 2: Gain of Control (Currently Uncontrolled -> Controlled at k+1)")
    lines.append(evaluate_task("Gain of Control", gain_data, gain_data["target"].to_numpy(), gain_data["patient_ref"].to_numpy()))
    
    lines.append("\n## Interpretation")
    lines.append("- **Persistence** accuracy is exactly `1 - base_rate` because it always predicts 'no change'.")
    lines.append("- If the **Full** or **BP-only** models do not significantly beat the **Distance-to-threshold** baseline,")
    lines.append("  it indicates the model is merely capturing regression to the mean, not clinical signal.")
    lines.append("- AUC may be misleading for highly imbalanced transition tasks; prioritize Accuracy and Brier score.")
    
    out_path = REPORTS / "phase3_transition.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWritten: {out_path}")

if __name__ == "__main__":
    main()