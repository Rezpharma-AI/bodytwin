"""Hypertension control, visit level.

Cohort : patients with a Condition coded SNOMED 59621000 (Essential hypertension).
Visit  : one (patient, encounter) with plausible SBP and DBP readings.
         Multiple readings of the same code in one encounter are averaged.
Outcome: controlled = SBP < 130 and DBP < 80 mm[Hg]
         (2017 ACC/AHA target for adults with confirmed hypertension).

The plausibility bounds are project assumptions, not guideline values. Readings
outside them are excluded from the outcome, and the exclusions are reported.
"""
import json
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")

HTN_SNOMED = "59621000"
SBP, DBP = "8480-6", "8462-4"
PLAUSIBLE = {SBP: (50.0, 260.0), DBP: (30.0, 160.0)}
TARGET_SBP_LT, TARGET_DBP_LT = 130, 80


def hypertensive_patients() -> set:
    ids = set()
    for f in sorted(BRONZE.glob("*.json")):
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            if res.get("resourceType") != "Condition":
                continue
            codes = {c.get("code") for c in res.get("code", {}).get("coding", [])}
            if HTN_SNOMED in codes:
                ids.add(res["subject"]["reference"])
    return ids


def is_plausible(code: str, value) -> bool:
    if pd.isna(value):
        return False
    lo, hi = PLAUSIBLE[code]
    return lo <= value <= hi


def main() -> None:
    cohort = hypertensive_patients()
    print(f"Hypertensive patients (SNOMED {HTN_SNOMED}): {len(cohort)}")

    df = pd.read_parquet(SILVER / "observations.parquet")
    bp = df[
        df.loinc_code.isin([SBP, DBP])
        & df.patient_ref.isin(cohort)
        & ~df.qc_flags.fillna("").str.contains("panel_container")
    ].copy()
    bp["plausible"] = [is_plausible(c, v) for c, v in zip(bp.loinc_code, bp.value_num)]

    print(f"BP readings in cohort:       {len(bp)}")
    print(f"  implausible (excluded):    {(~bp.plausible).sum()}")
    print(f"  no encounter (excluded):   {bp.encounter_ref.isna().sum()}")

    ok = bp[bp.plausible & bp.encounter_ref.notna()]

    wide = ok.pivot_table(
        index=["patient_ref", "encounter_ref"],
        columns="loinc_code",
        values="value_num",
        aggfunc="mean",
    )
    wide = wide.reindex(columns=[SBP, DBP]).dropna()
    times = ok.groupby(["patient_ref", "encounter_ref"])["effective_time"].min()

    visits = wide.join(times).reset_index()
    visits = visits.rename(columns={SBP: "sbp", DBP: "dbp"})
    visits["controlled"] = (visits["sbp"] < TARGET_SBP_LT) & (visits["dbp"] < TARGET_DBP_LT)
    visits = visits.sort_values(["patient_ref", "effective_time"]).reset_index(drop=True)

    latest = visits.groupby("patient_ref").tail(1)

    print()
    print(f"Visits with paired SBP+DBP:  {len(visits)}")
    print(f"Patients with >=1 visit:     {visits.patient_ref.nunique()} of {len(cohort)}")
    print(f"Visit-level control rate:    {visits.controlled.mean():.1%}")
    print(f"Latest-visit control rate:   {latest.controlled.mean():.1%} (n={len(latest)})")

    out = SILVER / "htn_visits.parquet"
    visits.to_parquet(out, index=False)
    print(f"Written: {out}")


if __name__ == "__main__":
    main()