"""Type 2 diabetes, visit level.

Cohort : patients with a Condition coded SNOMED 44054006 (Diabetes mellitus type 2).
Visit  : one (patient, encounter) with a plausible HbA1c (LOINC 4548-4). Multiple
         results in one encounter are averaged.
Time   : effective_time is parsed to UTC before ordering (mixed local offsets).
Outcome: controlled = HbA1c < 7.0 %. PROPOSED threshold (common diabetes target
         for many adults); pending clinical sign-off.

The plausibility bounds are project assumptions. Readings outside them are excluded.
"""
import json
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")

T2D_SNOMED = "44054006"
HBA1C = "4548-4"
# Lower bound 2.0 %: the lowest observed value is 2.26 %, so this removes only impossible
# values. The first version used 3.0 %, which excluded 20 % of rows.
PLAUSIBLE_HBA1C = (2.0, 20.0)
TARGET_HBA1C_LT = 7.0


def diabetic_patients() -> set:
    ids = set()
    for f in sorted(BRONZE.glob("*.json")):
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            if res.get("resourceType") != "Condition":
                continue
            codes = {c.get("code") for c in res.get("code", {}).get("coding", [])}
            if T2D_SNOMED in codes:
                ids.add(res["subject"]["reference"])
    return ids


def is_plausible_hba1c(value) -> bool:
    if pd.isna(value):
        return False
    lo, hi = PLAUSIBLE_HBA1C
    return lo <= value <= hi


def is_controlled(hba1c: float) -> bool:
    return bool(hba1c < TARGET_HBA1C_LT)


def main() -> None:
    cohort = diabetic_patients()
    if not cohort:
        raise SystemExit(f"No Type 2 diabetes patients found (SNOMED {T2D_SNOMED}).")
    print(f"Type 2 diabetes patients (SNOMED {T2D_SNOMED}): {len(cohort)}")

    df = pd.read_parquet(SILVER / "observations_harmonized.parquet")
    a1c = df[
        df.loinc_code.eq(HBA1C)
        & df.patient_ref.isin(cohort)
        & ~df.qc_flags.fillna("").str.contains("panel_container")
    ].copy()
    a1c["plausible"] = a1c["value_num"].apply(is_plausible_hba1c)
    a1c["t_utc"] = pd.to_datetime(a1c["effective_time"], utc=True)

    print(f"HbA1c results in cohort:     {len(a1c)}")
    print(f"  implausible (excluded):    {(~a1c.plausible).sum()}")
    print(f"  no encounter (excluded):   {a1c.encounter_ref.isna().sum()}")

    ok = a1c[a1c.plausible & a1c.encounter_ref.notna()]
    visits = (
        ok.groupby(["patient_ref", "encounter_ref"])
        .agg(hba1c=("value_num", "mean"), t_utc=("t_utc", "min"))
        .reset_index()
    )
    visits["controlled"] = visits["hba1c"].apply(is_controlled)
    visits = visits.sort_values(["patient_ref", "t_utc"]).reset_index(drop=True)

    print()
    print(f"Visits with HbA1c:           {len(visits)}")
    print(f"Patients with >=1 visit:     {visits.patient_ref.nunique()} of {len(cohort)}")
    print(f"Visit-level control rate:    {visits.controlled.mean():.1%}")

    out = SILVER / "t2d_visits.parquet"
    visits.to_parquet(out, index=False)
    print(f"Written: {out}")


if __name__ == "__main__":
    main()
