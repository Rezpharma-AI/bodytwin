"""Bronze FHIR Bundles -> Silver observations table.

Keeps every code system (local + LOINC), raw values, UCUM units,
and QC flags. Nothing is silently dropped.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
SILVER.mkdir(parents=True, exist_ok=True)


def iter_observations(bundle: dict):
    for entry in bundle.get("entry", []):
        res = entry.get("resource", {})
        if res.get("resourceType") == "Observation":
            yield res


def parse_observation(obs: dict, source_file: str, ingested_at: str) -> dict:
    codings = obs.get("code", {}).get("coding", [])
    loinc = next((c for c in codings if "loinc.org" in c.get("system", "")), {})
    qty = obs.get("valueQuantity", {})

    # Coded results (e.g. "positive", "normal") live in valueCodeableConcept
    vcc = obs.get("valueCodeableConcept", {})
    value_coded = vcc.get("text") or next(
        (c.get("display") for c in vcc.get("coding", []) if c.get("display")), None
    )
    value_coded_code = next(
        (c.get("code") for c in vcc.get("coding", []) if c.get("code")), None
    )

    row = {
        "observation_id": obs.get("id"),
        "patient_ref": obs.get("subject", {}).get("reference"),
        "effective_time": obs.get("effectiveDateTime"),
        "status": obs.get("status"),
        "loinc_code": loinc.get("code"),
        "display": loinc.get("display") or obs.get("code", {}).get("text"),
        "all_codes_json": json.dumps(codings),  # retain local codes for audit
        "value_num": qty.get("value"),
        "unit_display": qty.get("unit"),
        "unit_ucum": qty.get("code"),
        "value_string": obs.get("valueString"),
        "value_coded": value_coded,
        "value_coded_code": value_coded_code,
        "source_file": source_file,
        "ingested_at": ingested_at,
    }

    # QC flags: keep the row, attach the reason (per Section 4.5)
    flags = []
    if row["loinc_code"] is None:
        flags.append("unmapped_loinc")
    if row["value_num"] is not None and row["unit_ucum"] is None:
        flags.append("missing_ucum_unit")
    has_value = any(
        row[k] is not None for k in ("value_num", "value_string", "value_coded")
    )
    if not has_value:
        flags.append("no_value")
    row["qc_flags"] = ";".join(flags)
    return row


def main() -> None:
    ingested_at = datetime.now(timezone.utc).isoformat()
    files = sorted(BRONZE.glob("*.json"))
    if not files:
        raise SystemExit(f"No FHIR bundles found in {BRONZE}. Run make_fhir.py or Synthea first.")

    rows = []
    for f in files:
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for obs in iter_observations(bundle):
            rows.append(parse_observation(obs, f.name, ingested_at))

    df = pd.DataFrame(rows)
    out = SILVER / "observations.parquet"
    df.to_parquet(out, index=False)

    print(f"Bundles read:         {len(files)}")
    print(f"Observations parsed:  {len(df)}")
    print(f"Distinct LOINC codes: {df['loinc_code'].nunique()}")
    print("QC flags:")
    print(df["qc_flags"].replace("", "ok").value_counts().head(10).to_string())
    print(f"Written: {out}")


if __name__ == "__main__":
    main()