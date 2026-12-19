"""Type 2 diabetes: point-in-time model dataset (next-visit HbA1c control).

Unit   : visit k of a diabetic patient that has a visit k+1.
as_of  : time of visit k. Every feature uses only information with time <= as_of.
label  : loss of control at visit k+1 (1 = HbA1c >= 7.0 %). Only visits that are
         controlled at visit k (HbA1c < 7.0 %) are kept. PROPOSED threshold.

Writes:
  data/silver/t2d_dataset.parquet
  data/silver/t2d_manifest.json
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from antidiabetic import is_antidiabetic
from build_dataset import latest_before, utc

# Usage: python src\t2d_dataset.py [threshold]   (default 7.0; 8 gives the HbA1c >= 8 % target)
THRESHOLD = 7.0
SUFFIX = ""

SILVER = Path("data/silver")
BMI, EGFR = "39156-5", "33914-3"
EGFR_UNIT = "mL/min/{1.73_m2}"
SBP, DBP = "8480-6", "8462-4"
PLAUSIBLE_BP = {SBP: (50.0, 260.0), DBP: (30.0, 160.0)}
VERSION = "t2d-1"
FEATURE_COLS = [
    "patient_ref", "as_of", "visit_idx", "hba1c", "hba1c_prev", "hba1c_mean_hist",
    "controlled", "days_since_first", "age", "bmi", "egfr", "sbp", "dbp",
    "antidiab_count", "label", "label_time",
]


def label_next_visit(v: pd.DataFrame, threshold: float):
    """Next-visit HbA1c and the event HbA1c >= threshold (NaN when there is no next visit)."""
    next_hba1c = v.groupby("patient_ref")["hba1c"].shift(-1)
    label = (next_hba1c >= threshold).astype(float).where(next_hba1c.notna())
    return next_hba1c, label


def dataset_hash(df: pd.DataFrame) -> str:
    csv = df.sort_values(["patient_ref", "as_of"])[FEATURE_COLS].to_csv(index=False)
    return hashlib.sha256(csv.encode("utf-8")).hexdigest()


def build() -> pd.DataFrame:
    visits = pd.read_parquet(SILVER / "t2d_visits.parquet")
    visits["t_utc"] = utc(visits["t_utc"])
    v = visits.sort_values(["patient_ref", "t_utc"]).reset_index(drop=True)
    v["controlled"] = v["controlled"].astype(int)

    g = v.groupby("patient_ref")
    v["visit_idx"] = g.cumcount() + 1
    v["hba1c_prev"] = g["hba1c"].shift(1)
    v["hba1c_mean_hist"] = g["hba1c"].transform(lambda s: s.expanding().mean())
    v["days_since_first"] = (v["t_utc"] - g["t_utc"].transform("min")).dt.days
    v["next_hba1c"], v["label"] = label_next_visit(v, THRESHOLD)
    v["label_time"] = utc(g["t_utc"].shift(-1))

    obs = pd.read_parquet(SILVER / "observations_harmonized.parquet")
    obs = obs[~obs["qc_flags"].fillna("").str.contains("panel_container")].copy()
    obs["t_utc"] = utc(obs["effective_time"])

    bmi_src = obs[(obs.loinc_code == BMI) & obs.value_num.notna()].rename(
        columns={"value_num": "bmi"})
    egfr_src = obs[(obs.loinc_code == EGFR) & (obs.unit_ucum == EGFR_UNIT)
                   & obs.value_num.notna()].rename(columns={"value_num": "egfr"})
    v = latest_before(v, bmi_src, "bmi")
    v = latest_before(v, egfr_src, "egfr")
    for code, name in [(SBP, "sbp"), (DBP, "dbp")]:
        lo, hi = PLAUSIBLE_BP[code]
        src = obs[(obs.loinc_code == code) & obs.value_num.between(lo, hi)].rename(
            columns={"value_num": name})
        v = latest_before(v, src, name)

    v["as_of"] = v["t_utc"]
    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    v = v.merge(pts, on="patient_ref", how="left")
    v["age"] = (v["t_utc"].dt.tz_convert(None) - v["birth_date"]).dt.days / 365.25

    meds = pd.read_parquet(SILVER / "medreq.parquet")
    meds = meds[meds["display"].fillna("").apply(is_antidiabetic)].copy()
    meds["authored_utc"] = utc(meds["authored_utc"])
    med_by = {p: grp["authored_utc"].sort_values().reset_index(drop=True)
              for p, grp in meds.groupby("patient_ref")}
    counts = []
    for p, t in zip(v["patient_ref"], v["t_utc"]):
        s = med_by.get(p)
        counts.append(0 if s is None else int((s <= t).sum()))
    v["antidiab_count"] = counts

    out = v[(v["hba1c"] < THRESHOLD) & v["label"].notna()].copy()
    out["label"] = out["label"].astype(int)
    return out[FEATURE_COLS].reset_index(drop=True)


def main() -> None:
    out = build()
    out_path = SILVER / f"t2d_dataset{SUFFIX}.parquet"
    out.to_parquet(out_path, index=False)
    manifest = {
        "version": VERSION,
        "built_utc": datetime.now(timezone.utc).isoformat(),
        "target": f"HbA1c >= {THRESHOLD:g} % at next visit, among visits with HbA1c < {THRESHOLD:g} % at visit k",
        "rows": len(out),
        "patients": int(out["patient_ref"].nunique()),
        "label_base_rate": round(float(out["label"].mean()), 4),
        "dataset_sha256": dataset_hash(out),
        "threshold_note": f"{THRESHOLD:g} % threshold is PROPOSED, pending clinical sign-off.",
    }
    manifest_path = SILVER / f"t2d_manifest{SUFFIX}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    print(f"Written: {out_path}")
    print(f"Written: {manifest_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        THRESHOLD = float(sys.argv[1])
        SUFFIX = f"_hba1c{THRESHOLD:g}"
    main()
