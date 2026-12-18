"""Investigate the 198 (antihypertensive meds) vs 138 (HTN cohort) patient gap.

Stage 1 (silver): quantify the gap using pipeline-produced parquets, so the
patient_ref format is guaranteed consistent with the pipeline.
Stage 2 (bronze): for gap patients, list their FHIR Conditions to reveal what
indication the antihypertensive-class drug is actually treating.
"""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from extract_clinical import is_antihypertensive

SILVER = Path("data/silver")
BRONZE = Path("data/bronze/fhir")


def normalize_ref(ref):
    """Strip FHIR reference prefixes so urn:uuid:x, Patient/x, and x all match."""
    if ref is None:
        return None
    ref = str(ref)
    for prefix in ("urn:uuid:", "Patient/"):
        if ref.startswith(prefix):
            ref = ref[len(prefix):]
    return ref


def main():
    # ---- Stage 1: quantify the gap from silver parquets ----
    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    htn_refs = {normalize_ref(r) for r in visits["patient_ref"].unique()}

    meds = pd.read_parquet(SILVER / "medreq.parquet")
    anti = meds[meds["display"].fillna("").apply(is_antihypertensive)].copy()
    med_refs = {normalize_ref(r) for r in anti["patient_ref"].unique()}

    gap_refs = med_refs - htn_refs

    print(f"HTN-cohort patients (htn_visits):            {len(htn_refs)}")
    print(f"Patients with >=1 antihypertensive request:  {len(med_refs)}")
    print(f"Gap (meds but not in HTN cohort):            {len(gap_refs)}\n")

    # Which drugs do the gap patients carry?
    anti["norm_ref"] = anti["patient_ref"].map(normalize_ref)
    gap_drugs = anti[anti["norm_ref"].isin(gap_refs)]
    print("Drugs carried by gap patients:")
    for d, n in gap_drugs["display"].value_counts().head(20).items():
        print(f"  {n:5d}  {d}")
    print()

    # ---- Stage 2: what conditions do gap patients actually have? ----
    gap_conditions = Counter()
    for f in sorted(BRONZE.glob("*.json")):
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            if res.get("resourceType") != "Condition":
                continue
            pref = normalize_ref((res.get("subject") or {}).get("reference"))
            if pref not in gap_refs:
                continue
            cc = res.get("code") or {}
            disp = cc.get("text") or next(
                (c.get("display") for c in cc.get("coding", []) if c.get("display")),
                "",
            )
            gap_conditions[disp] += 1

    print("Conditions recorded for gap patients:")
    for c, n in gap_conditions.most_common(20):
        print(f"  {n:5d}  {c}")


if __name__ == "__main__":
    main()