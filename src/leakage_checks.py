"""Phase 2 leakage and point-in-time checks for model_dataset.parquet.

Each check recomputes its value from the Silver tables, independent of the
build code. Writes reports/phase2_checks.md. Exits with status 1 on any failure.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from build_dataset import SILVER, dataset_hash, utc
from extract_clinical import is_antihypertensive

REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)


def main() -> int:
    ds = pd.read_parquet(SILVER / "model_dataset.parquet")
    for c in ["as_of", "label_time", "bmi_time", "egfr_time", "last_antihtn_time"]:
        ds[c] = utc(ds[c])

    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    visits["t_utc"] = utc(visits["t_utc"])
    visits = visits.sort_values(["patient_ref", "t_utc"]).reset_index(drop=True)

    meds = pd.read_parquet(SILVER / "medreq.parquet")

    # UPDATED: Apply the centralized attribution rule (excludes Entresto)
    meds = meds[meds["display"].fillna("").apply(is_antihypertensive)].copy()
    meds["authored_utc"] = utc(meds["authored_utc"])

    results = []

    def record(name, passed, detail=""):
        results.append((name, bool(passed), detail))

    # 1. Feature source timestamps are not after as_of
    for c in ["bmi_time", "egfr_time", "last_antihtn_time"]:
        bad = int((ds[c] > ds["as_of"]).sum())
        record(f"{c} <= as_of", bad == 0, f"{bad} violations")

    # 2. The label is the next visit, strictly after as_of
    bad = int((ds["label_time"] <= ds["as_of"]).sum())
    record("label_time > as_of", bad == 0, f"{bad} violations")
    nxt = visits.assign(next_t=visits.groupby("patient_ref")["t_utc"].shift(-1))
    nxt = nxt[["patient_ref", "t_utc", "next_t"]].rename(columns={"t_utc": "as_of"})
    chk = ds.merge(nxt, on=["patient_ref", "as_of"], how="left")
    bad = int((chk["label_time"] != chk["next_t"]).sum())
    record("label_time is the next visit", bad == 0, f"{bad} mismatches")

    # 3. The label equals the control status of that next visit
    lab = visits[["patient_ref", "t_utc", "controlled"]].rename(
        columns={"t_utc": "label_time", "controlled": "next_ctrl"})
    chk = ds.merge(lab, on=["patient_ref", "label_time"], how="left")
    bad = int((chk["label"].astype(float) != chk["next_ctrl"].astype(float)).sum())
    record("label equals next visit's control status", bad == 0, f"{bad} mismatches")

    # 4. Current-visit values match the visit's own values
    cur = visits[["patient_ref", "t_utc", "sbp", "dbp", "controlled"]].rename(
        columns={"t_utc": "as_of", "sbp": "sbp_v", "dbp": "dbp_v", "controlled": "ctrl_v"})
    chk = ds.merge(cur, on=["patient_ref", "as_of"], how="left")
    missing = int(chk["sbp_v"].isna().sum())
    bad = int(((chk["sbp"] - chk["sbp_v"]).abs() > 1e-9).sum()
              + ((chk["dbp"] - chk["dbp_v"]).abs() > 1e-9).sum()
              + (chk["controlled"].astype(float) != chk["ctrl_v"].astype(float)).sum())
    record("current-visit SBP/DBP/status match visit table", bad == 0 and missing == 0,
           f"{bad} mismatches, {missing} unmatched rows")

    # 5. Running means recomputed from visits up to as_of
    v = visits.copy()
    v["sbp_hist_chk"] = v.groupby("patient_ref")["sbp"].expanding().mean().reset_index(
        level=0, drop=True)
    v["dbp_hist_chk"] = v.groupby("patient_ref")["dbp"].expanding().mean().reset_index(
        level=0, drop=True)
    hist = v[["patient_ref", "t_utc", "sbp_hist_chk", "dbp_hist_chk"]].rename(
        columns={"t_utc": "as_of"})
    chk = ds.merge(hist, on=["patient_ref", "as_of"], how="left")
    bad = int(((chk["sbp_mean_hist"] - chk["sbp_hist_chk"]).abs() > 1e-9).sum()
              + ((chk["dbp_mean_hist"] - chk["dbp_hist_chk"]).abs() > 1e-9).sum())
    record("history means use visits up to as_of only", bad == 0, f"{bad} mismatches")

    # 6. Medication features recomputed from requests authored up to as_of
    med_by = {p: g["authored_utc"] for p, g in meds.groupby("patient_ref")}
    recomputed = []
    for p, t in zip(ds["patient_ref"], ds["as_of"]):
        s = med_by.get(p)
        recomputed.append(0 if s is None else int((s <= t).sum()))
    bad = int((np.array(recomputed) != ds["antihtn_count"].to_numpy()).sum())
    record("medication count uses requests authored up to as_of", bad == 0,
           f"{bad} mismatches")
    inconsistent = int(((ds["antihtn_count"] > 0) != ds["last_antihtn_time"].notna()).sum())
    record("last medication time present iff count > 0", inconsistent == 0,
           f"{inconsistent} inconsistent rows")

    # 7. Structure and label sanity
    n_dup = int(ds.duplicated(["patient_ref", "as_of"]).sum())
    record("one row per patient and as_of", n_dup == 0,
           f"{n_dup} duplicate (patient, as_of) rows")
    bad_idx = int(((ds["visit_idx"] < 1) | (ds["days_since_first"] < 0)).sum())
    record("visit_idx >= 1 and days_since_first >= 0", bad_idx == 0,
           f"{bad_idx} violations")
    non_binary = int((~ds["label"].isin([0, 1])).sum())
    record("labels are binary", non_binary == 0, f"{non_binary} non-binary labels")
    n_missing = int(ds[["sbp", "dbp", "label"]].isna().sum().sum())
    record("no missing sbp, dbp or label", n_missing == 0, f"{n_missing} missing values")

    # 8. Cross-encounter duplicates: identical reading at one instant in different encounters
    key = ["patient_ref", "t_utc", "sbp", "dbp"]
    cross = int((visits.groupby(key)["encounter_ref"].nunique() > 1).sum())
    record("no cross-encounter duplicate visits", cross == 0,
           f"{cross} identical readings in different encounters at one instant")

    # 9. Age is computed as of visit k, not at export time
    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    agechk = ds.merge(pts, on="patient_ref", how="left")
    recomputed_age = (agechk["as_of"].dt.tz_convert(None) - agechk["birth_date"]).dt.days / 365.25
    bad = int(((agechk["age"] - recomputed_age).abs() > 1e-6).sum())
    record("age computed as of visit k", bad == 0, f"{bad} mismatches")

    # 10. Reproducibility: dataset hash matches the manifest
    manifest_path = SILVER / "model_manifest.json"
    if manifest_path.exists():
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        ok = dataset_hash(ds) == m["dataset_sha256"]
        record("dataset hash matches manifest", ok, "hash matches" if ok else "hash MISMATCH")
    else:
        record("dataset hash matches manifest", False, "manifest missing; run build_dataset.py")

    failed = [r for r in results if not r[1]]
    lines = [
        "# Phase 2 leakage and point-in-time checks",
        "",
        f"Rows checked: {len(ds)}. Patients: {ds['patient_ref'].nunique()}.",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for name, passed, detail in results:
        lines.append(f"| {name} | {'PASS' if passed else 'FAIL'} | {detail} |")
    lines += ["", f"Overall: {'PASS' if not failed else 'FAIL'} ({len(failed)} failed)"]

    out = REPORTS / "phase2_checks.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())