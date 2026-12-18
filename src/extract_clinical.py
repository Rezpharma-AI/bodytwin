"""Bronze FHIR -> Silver clinical context: patients and medication requests.

Writes:
  data/silver/patients.parquet  patient_ref, birth_date, gender
  data/silver/medreq.parquet    patient_ref, authored_utc, rxnorm_code, display, status, encounter_ref

patient_ref uses the entry fullUrl for Patients, which matches the subject
references used by Observations and Conditions. authoredOn is converted to UTC.
Antihypertensive matching is a keyword list; the matched names are printed so
they can be checked against the data.
"""
import json
import re
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
SILVER.mkdir(parents=True, exist_ok=True)

ANTIHTN_PATTERN = re.compile(
    r"pril\b|sartan|olol\b|dipine|thiazide|chlorthalidone|indapamide|"
    r"spironolactone|eplerenone|clonidine|hydralazine|doxazosin|prazosin|terazosin",
    re.IGNORECASE,
)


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

    matched = md[md["display"].fillna("").str.contains(ANTIHTN_PATTERN)]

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