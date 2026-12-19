"""Bronze FHIR -> Silver clinical context: patients and medication requests.

Writes:
  data/silver/patients.parquet  patient_ref, birth_date, gender
  data/silver/medreq.parquet    patient_ref, authored_utc, rxnorm_code, display, status, encounter_ref

patient_ref uses the entry fullUrl for Patients, which matches the subject
references used by Observations and Conditions. authoredOn is converted to UTC.

Medication attribution (handoff_real_data.md, known gap):
  - Broad antihypertensive matching uses a keyword pattern on Synthea display
    names. For real data, replace ANTIHTN_PATTERN with RxNorm ingredient or
    ATC class codes (see ATC_ANTIHYPERTENSIVES) and verify against the real
    formulary.
  - Sacubitril/valsartan (Entresto, an ARNI) is EXCLUDED from the
    antihypertensive count: it is indicated for HFrEF, not essential
    hypertension, and would confound antihtn_count. Decision 2026-12-18,
    pending clinical sign-off.
"""
import json
import re
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
SILVER.mkdir(parents=True, exist_ok=True)

# --- Antihypertensive vocabularies ---
# CURRENT (Synthea): keyword pattern on display names.
ANTIHTN_PATTERN = re.compile(
    r"pril\b|sartan|olol\b|dipine|thiazide|chlorthalidone|indapamide|"
    r"spironolactone|eplerenone|clonidine|hydralazine|doxazosin|prazosin|terazosin",
    re.IGNORECASE,
)

# FUTURE (real data): replace the keyword pattern with ATC classes and verify
# against the real formulary.
#   C02 Antihypertensives, C03 Diuretics, C07 Beta blockers,
#   C08 Calcium channel blockers, C09 renin-angiotensin agents.
ATC_ANTIHYPERTENSIVES = {"C02", "C03", "C07", "C08", "C09"}

# Explicit exclusions: matched by the pattern but NOT counted as antihypertensives
# for this cohort. Kept small and auditable.
#   sacubitril -> Entresto (ARNI), indicated for HFrEF, not essential HTN.
#   ophthalmic products (e.g. timolol eye drops for glaucoma) are not antihypertensives.
EXCLUDE_ANTIHYPERTENSIVE_PATTERN = re.compile(r"sacubitril|ophthalmic", re.IGNORECASE)


def is_antihypertensive(display) -> bool:
    """True if the display name counts as an antihypertensive for this cohort."""
    text = display or ""
    if not ANTIHTN_PATTERN.search(text):
        return False
    if EXCLUDE_ANTIHYPERTENSIVE_PATTERN.search(text):
        return False
    return True


def main() -> None:
    files = sorted(BRONZE.glob("*.json"))
    if not files:
        raise SystemExit(f"No FHIR bundles found in {BRONZE}.")

    patients, meds = [], []
    for f in files:
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            rtype = res.get("resourceType")

            if rtype == "Patient":
                patients.append({
                    "patient_ref": entry.get("fullUrl"),
                    "birth_date": res.get("birthDate"),
                    "gender": res.get("gender"),
                })

            elif rtype == "MedicationRequest":
                cc = res.get("medicationCodeableConcept") or {}
                codings = cc.get("coding", [])
                rxnorm = next(
                    (c.get("code") for c in codings if "rxnorm" in c.get("system", "").lower()),
                    None,
                )
                display = cc.get("text") or next(
                    (c.get("display") for c in codings if c.get("display")), None
                )
                meds.append({
                    "patient_ref": (res.get("subject") or {}).get("reference"),
                    "authored_utc": res.get("authoredOn"),
                    "rxnorm_code": rxnorm,
                    "display": display,
                    "status": res.get("status"),
                    "encounter_ref": (res.get("encounter") or {}).get("reference"),
                })

    pts = pd.DataFrame(patients)
    pts["birth_date"] = pd.to_datetime(pts["birth_date"])
    pts_out = SILVER / "patients.parquet"
    pts.to_parquet(pts_out, index=False)

    md = pd.DataFrame(meds)
    md["authored_utc"] = pd.to_datetime(md["authored_utc"], utc=True)
    md_out = SILVER / "medreq.parquet"
    md.to_parquet(md_out, index=False)

    # Apply the attribution rule (pattern match minus explicit exclusions).
    matched = md[md["display"].fillna("").apply(is_antihypertensive)]

    print(f"Patients:                    {len(pts)}")
    print(f"Medication requests:         {len(md)}")
    print(f"Antihypertensive requests:   {len(matched)} "
          f"across {matched['patient_ref'].nunique()} patients")
    print("\nMatched display names (check these):")
    print(matched["display"].value_counts().to_string())
    print(f"\nWritten: {pts_out}")
    print(f"Written: {md_out}")


if __name__ == "__main__":
    main()