"""Phase 2: reproducible, point-in-time model dataset (next-visit hypertension control).

Unit   : visit k of a hypertensive patient that has a visit k+1.
as_of  : time of visit k. Every feature uses only information with time <= as_of.
label  : controlled status at visit k+1 (SBP < 130 and DBP < 80).
         label_time is the time of that next visit.

Writes:
  data/silver/model_dataset.parquet  one row per (patient, visit k)
  data/silver/model_manifest.json    input hashes, cohort hash, dataset hash, counts
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

# UPDATED: Import the attribution function instead of the raw regex pattern
from extract_clinical import is_antihypertensive

SILVER = Path("data/silver")
BMI, EGFR = "39156-5", "33914-3"
EGFR_UNIT = "mL/min/{1.73_m2}"
VERSION = "phase2-1"
INPUTS = ["observations_harmonized.parquet", "htn_visits.parquet", "medreq.parquet", "patients.parquet"]
FEATURE_COLS = [
    "patient_ref", "encounter_ref", "as_of", "visit_idx", "sbp", "dbp", "controlled",
    "sbp_mean_hist", "dbp_mean_hist", "days_since_first", "age",
    "bmi", "bmi_time", "egfr", "egfr_time", "antihtn_count", "last_antihtn_time",
    "label", "label_time",
]


def utc(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, utc=True).astype("datetime64[ns, UTC]")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dataset_hash(df: pd.DataFrame) -> str:
    csv = df.sort_values(["patient_ref", "as_of"])[FEATURE_COLS].to_csv(index=False)
    return hashlib.sha256(csv.encode("utf-8")).hexdigest()


def latest_before(v: pd.DataFrame, src: pd.DataFrame, name: str) -> pd.DataFrame:
    """Attach the most recent src value at or before each visit, plus its timestamp."""
    s = src[["patient_ref", "t_utc", name]].copy()
    s[f"{name}_time"] = s["t_utc"]
    return pd.merge_asof(
        v.sort_values("t_utc"),
        s.sort_values("t_utc"),
        on="t_utc",
        by="patient_ref",
        direction="backward",
        allow_exact_matches=True,
    )


def build() -> pd.DataFrame:
    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    visits["t_utc"] = utc(visits["t_utc"])
    v = visits.sort_values(["patient_ref", "t_utc"]).reset_index(drop=True)

    g = v.groupby("patient_ref")
    v["controlled"] = v["controlled"].astype(int)
    v["visit_idx"] = g.cumcount() + 1
    v["sbp_mean_hist"] = g["sbp"].transform(lambda s: s.expanding().mean())
    v["dbp_mean_hist"] = g["dbp"].transform(lambda s: s.expanding().mean())
    v["days_since_first"] = (v["t_utc"] - g["t_utc"].transform("min")).dt.days
    v["label"] = g["controlled"].shift(-1)
    v["label_time"] = utc(g["t_utc"].shift(-1))

    obs = pd.read_parquet(SILVER / "observations_harmonized.parquet")
    
    # --- Glucose LOINC Harmonization ---
    # Map Serum/Plasma glucose (2345-7) to Blood glucose (2339-0) to create a single metabolic feature.
    obs.loc[obs['loinc_code'] == '2345-7', 'loinc_code'] = '2339-0'
    
    obs["t_utc"] = utc(obs["effective_time"])
    bmi_src = obs[(obs.loinc_code == BMI) & obs.value_num.notna()].rename(
        columns={"value_num": "bmi"})
    egfr_src = obs[(obs.loinc_code == EGFR) & (obs.unit_ucum == EGFR_UNIT)
                   & obs.value_num.notna()].rename(columns={"value_num": "egfr"})
    v = latest_before(v, bmi_src, "bmi")
    v = latest_before(v, egfr_src, "egfr")

    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    v = v.merge(pts, on="patient_ref", how="left")
    v["age"] = (v["t_utc"].dt.tz_convert(None) - v["birth_date"]).dt.days / 365.25

    meds = pd.read_parquet(SILVER / "medreq.parquet")
    
    # UPDATED: Apply the centralized attribution rule (excludes Entresto)
    meds = meds[meds["display"].fillna("").apply(is_antihypertensive)].copy()
    
    meds["authored_utc"] = utc(meds["authored_utc"])
    med_by = {p: grp["authored_utc"].sort_values().reset_index(drop=True)
              for p, grp in meds.groupby("patient_ref")}
    counts, last = [], []
    for p, t in zip(v["patient_ref"], v["t_utc"]):
        s = med_by.get(p)
        if s is None:
            counts.append(0)
            last.append(pd.NaT)
            continue
        n = int((s <= t).sum())
        counts.append(n)
        last.append(s.iloc[n - 1] if n else pd.NaT)
    v["antihtn_count"] = counts
    v["last_antihtn_time"] = utc(pd.Series(last, index=v.index))

    out = v[v["label"].notna()].copy()
    out["label"] = out["label"].astype(int)
    out["as_of"] = out["t_utc"]
    return out[FEATURE_COLS].reset_index(drop=True)


def main() -> None:
    out = build()
    out_path = SILVER / "model_dataset.parquet"
    out.to_parquet(out_path, index=False)

    manifest = {
        "version": VERSION,
        "built_utc": datetime.now(timezone.utc).isoformat(),
        "inputs_sha256": {f: sha256_file(SILVER / f) for f in INPUTS},
        "inputs_note": ("observations_harmonized.parquet embeds ingested_at, so its hash changes "
                        "on every parse. Use cohort_sha256 and dataset_sha256 to check "
                        "reproducibility."),
        "cohort_sha256": hashlib.sha256(
            "\n".join(sorted(out["patient_ref"].unique())).encode("utf-8")).hexdigest(),
        "dataset_sha256": dataset_hash(out),
        "rows": len(out),
        "patients": int(out["patient_ref"].nunique()),
        "label_base_rate": round(float(out["label"].mean()), 4),
    }
    manifest_path = SILVER / "model_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    print(f"Written: {out_path}")
    print(f"Written: {manifest_path}")


if __name__ == "__main__":
    main()