"""Bronze FHIR Bundles -> Silver observations table.

One row per measurement. A panel parent that has components and no value of its
own is kept as a container (qc_flags='panel_container'). Each component is its
own row, with parent_id pointing at the panel. Raw codes, values, UCUM units,
encounter reference and QC flags are retained. Repeated measurements (same
patient, time, LOINC code and value) are kept and flagged 'duplicate' on every
occurrence after the first, per framework Section 4.5.
"""
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
SILVER.mkdir(parents=True, exist_ok=True)

VALUE_KEYS = ("valueQuantity", "valueCodeableConcept", "valueString")
DUP_KEY = ["patient_ref", "effective_time", "loinc_code", "value_num", "value_coded"]
COLUMNS = [
    "observation_id", "parent_id", "patient_ref", "encounter_ref", "effective_time",
    "status", "loinc_code", "display", "all_codes_json", "value_num", "unit_display",
    "unit_ucum", "value_string", "value_coded", "value_coded_code", "source_file",
    "ingested_at", "qc_flags",
]
# Fixed schema so every batch writes the same column types.
SCHEMA = pa.schema([(c, pa.float64() if c == "value_num" else pa.string()) for c in COLUMNS])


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
    """Flag repeat measurements after the first occurrence. Rows are kept.

    Called once per patient bundle. DUP_KEY includes patient_ref and every bundle
    holds one patient, so no duplicate can span two bundles.
    """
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

    out = SILVER / "observations.parquet"
    n_rows = n_parents = n_components = n_encounter = 0
    loincs: set = set()
    flags: Counter = Counter()

    # Write one patient bundle at a time, so memory does not grow with the cohort.
    with pq.ParquetWriter(out, SCHEMA) as writer:
        for f in files:
            bundle = json.loads(f.read_text(encoding="utf-8"))
            rows = []
            for obs in iter_observations(bundle):
                rows.extend(parse_observation(obs, f.name, ingested_at))
            if not rows:
                continue

            df = pd.DataFrame(rows, columns=COLUMNS)
            df["value_num"] = pd.to_numeric(df["value_num"], errors="coerce").astype("float64")
            df = flag_duplicates(df)
            writer.write_table(pa.Table.from_pandas(df, schema=SCHEMA, preserve_index=False))

            n_rows += len(df)
            n_parents += int(df.parent_id.isna().sum())
            n_components += int(df.parent_id.notna().sum())
            n_encounter += int(df.encounter_ref.notna().sum())
            loincs.update(df.loinc_code.dropna().unique())
            flags.update(df["qc_flags"].replace("", "ok").value_counts().to_dict())

    print(f"Bundles read:          {len(files)}")
    print(f"Rows written:          {n_rows}")
    print(f"  parents:             {n_parents}")
    print(f"  components:          {n_components}")
    print(f"Rows with encounter:   {n_encounter}")
    print(f"Distinct LOINC codes:  {len(loincs)}")
    print("QC flags:")
    for flag, count in flags.most_common(10):
        print(f"  {flag:<40} {count}")
    print(f"Written: {out}")


if __name__ == "__main__":
    main()