"""Bronze FHIR Bundles -> Silver observations table.

One row per measurement. A panel parent that has components and no value of its
own is kept as a container (qc_flags='panel_container'). Each component is its
own row, with parent_id pointing at the panel. Raw codes, values, UCUM units,
encounter reference and QC flags are retained. Repeated measurements (same
patient, time, LOINC code and value) are kept and flagged 'duplicate' on every
occurrence after the first, per framework Section 4.5.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
SILVER.mkdir(parents=True, exist_ok=True)

VALUE_KEYS = ("valueQuantity", "valueCodeableConcept", "valueString")
DUP_KEY = ["patient_ref", "effective_time", "loinc_code", "value_num", "value_coded"]


def loinc_coding(code_obj: dict) -> dict:
    return next(
        (c for c in code_obj.get("coding", []) if "loinc.org" in c.get("system", "")),
        {},
    )


def value_fields(src: dict) -> dict:
    qty = src.get("valueQuantity") or {}
    vcc = src.get("valueCodeableConcept") or {}
    coded = vcc.get("coding", [])
    return {
        "value_num": qty.get("value"),
        "unit_display": qty.get("unit"),
        "unit_ucum": qty.get("code"),
        "value_string": src.get("valueString"),
        "value_coded": vcc.get("text")
        or next((c.get("display") for c in coded if c.get("display")), None),
        "value_coded_code": next((c.get("code") for c in coded if c.get("code")), None),
    }


def build_row(obs, code_obj, value_src, source_file, ingested_at, observation_id, parent_id):
    loinc = loinc_coding(code_obj)
    return {
        "observation_id": observation_id,
        "parent_id": parent_id,
        "patient_ref": obs.get("subject", {}).get("reference"),
        "encounter_ref": (obs.get("encounter") or {}).get("reference"),
        "effective_time": obs.get("effectiveDateTime"),
        "status": obs.get("status"),
        "loinc_code": loinc.get("code"),
        "display": loinc.get("display") or code_obj.get("text"),
        "all_codes_json": json.dumps(code_obj.get("coding", [])),
        **value_fields(value_src),
        "source_file": source_file,
        "ingested_at": ingested_at,
    }


def qc_flags(row: dict, is_panel: bool) -> str:
    if is_panel:
        return "panel_container"
    flags = []
    if row["loinc_code"] is None:
        flags.append("unmapped_loinc")
    if row["value_num"] is not None and row["unit_ucum"] is None:
        flags.append("missing_ucum_unit")
    if all(row[k] is None for k in ("value_num", "value_string", "value_coded")):
        flags.append("no_value")
    return ";".join(flags)


def parse_observation(obs: dict, source_file: str, ingested_at: str) -> list:
    obs_id = obs.get("id")
    components = obs.get("component", [])
    has_own_value = any(k in obs for k in VALUE_KEYS)
    is_panel = bool(components) and not has_own_value

    parent = build_row(obs, obs.get("code", {}), obs, source_file, ingested_at, obs_id, None)
    parent["qc_flags"] = qc_flags(parent, is_panel)
    rows = [parent]

    for i, comp in enumerate(components):
        child = build_row(
            obs, comp.get("code", {}), comp, source_file, ingested_at,
            f"{obs_id}#{i}", obs_id,
        )
        child["qc_flags"] = qc_flags(child, False)
        rows.append(child)
    return rows


def iter_observations(bundle: dict):
    for entry in bundle.get("entry", []):
        res = entry.get("resource", {})
        if res.get("resourceType") == "Observation":
            yield res


def flag_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Flag repeat measurements after the first occurrence. Rows are kept."""
    flags = df["qc_flags"].fillna("")
    elig = ~flags.str.contains("panel_container") & df["loinc_code"].notna()
    repeats = df[elig].duplicated(DUP_KEY, keep="first")
    idx = repeats[repeats].index
    df.loc[idx, "qc_flags"] = df.loc[idx, "qc_flags"].fillna("").apply(
        lambda s: ";".join(x for x in [s, "duplicate"] if x)
    )
    return df


def main() -> None:
    ingested_at = datetime.now(timezone.utc).isoformat()
    files = sorted(BRONZE.glob("*.json"))
    if not files:
        raise SystemExit(f"No FHIR bundles found in {BRONZE}. Run Synthea or make_fhir.py first.")

    rows = []
    for f in files:
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for obs in iter_observations(bundle):
            rows.extend(parse_observation(obs, f.name, ingested_at))

    df = flag_duplicates(pd.DataFrame(rows))
    out = SILVER / "observations.parquet"
    df.to_parquet(out, index=False)

    print(f"Bundles read:          {len(files)}")
    print(f"Rows written:          {len(df)}")
    print(f"  parents:             {df.parent_id.isna().sum()}")
    print(f"  components:          {df.parent_id.notna().sum()}")
    print(f"Rows with encounter:   {df.encounter_ref.notna().sum()}")
    print(f"Distinct LOINC codes:  {df.loinc_code.nunique()}")
    print("QC flags:")
    print(df["qc_flags"].replace("", "ok").value_counts().head(10).to_string())
    print(f"Written: {out}")


if __name__ == "__main__":
    main()