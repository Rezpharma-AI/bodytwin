"""Data quality report for the Silver layer (framework Section 4.5, Phase 1 exit).

Writes reports/data_quality.md. Thresholds are PROPOSED and need sign-off.
The pre-birth check compares the local calendar date in each timestamp with the
birth date, so the UTC conversion cannot shift birth-day measurements.
"""
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

SILVER = Path("data/silver")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

BP_BOUNDS = {"8480-6": (50.0, 260.0), "8462-4": (30.0, 160.0)}
DUP_KEY = ["patient_ref", "effective_time", "loinc_code", "value_num", "value_coded"]


def pct(n: int, d: int) -> str:
    return f"{n / d:.4%}" if d else "n/a"


CHUNK_ROWS = 400_000
UNMAPPED_SHOWN = 20
COLS = ["observation_id", "parent_id", "patient_ref", "encounter_ref", "effective_time",
        "loinc_code", "value_num", "value_coded", "unit_ucum", "qc_flags", "display"]


def chunks():
    """Yield DataFrames of whole row groups (about CHUNK_ROWS rows each).

    parse_fhir.py writes one patient bundle per row group, and every check below is
    patient-local (duplicates key on patient_ref, parent ids stay inside a bundle), so
    per-chunk counts add up to the full-file counts without loading 13M rows at once.
    """
    pf = pq.ParquetFile(SILVER / "observations.parquet")
    batch, rows = [], 0
    for i in range(pf.num_row_groups):
        t = pf.read_row_group(i, columns=COLS)
        batch.append(t)
        rows += t.num_rows
        if rows >= CHUNK_ROWS:
            yield pa.concat_tables(batch).to_pandas()
            batch, rows = [], 0
    if batch:
        yield pa.concat_tables(batch).to_pandas()


def main() -> None:
    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    n = dict.fromkeys(["rows", "parents", "children", "panels", "measured", "loinc_ok",
                       "numeric", "ucum_ok", "enc_ok", "orphans", "dup_rows", "n_groups",
                       "same_encounter", "flagged", "pre_birth", "no_birth", "bp_n", "bp_bad"], 0)
    patients, loincs = set(), set()
    t_min = t_max = None
    flag_counts: dict = {}
    unmapped_parts = []
    seen_ids = 0

    for df in chunks():
        seen_ids += len(df)
        t = pd.to_datetime(df["effective_time"], utc=True)
        t_min = t.min() if t_min is None else min(t_min, t.min())
        t_max = t.max() if t_max is None else max(t_max, t.max())
        flags = df["qc_flags"].fillna("")
        is_panel = flags.str.contains("panel_container")
        measured = df[~is_panel]
        numeric = measured[measured["value_num"].notna()]
        children = df[df["parent_id"].notna()]
        ids = set(df["observation_id"])

        n["rows"] += len(df)
        n["parents"] += int(df["parent_id"].isna().sum())
        n["children"] += len(children)
        n["panels"] += int(is_panel.sum())
        n["measured"] += len(measured)
        n["loinc_ok"] += int(measured["loinc_code"].notna().sum())
        n["numeric"] += len(numeric)
        n["ucum_ok"] += int(numeric["unit_ucum"].notna().sum())
        n["enc_ok"] += int(df["encounter_ref"].notna().sum())
        n["orphans"] += int((~children["parent_id"].isin(ids)).sum())

        elig = measured[measured["loinc_code"].notna()]
        dup_all = elig.duplicated(DUP_KEY, keep=False)
        n["dup_rows"] += int(elig.duplicated(DUP_KEY, keep="first").sum())
        groups = elig[dup_all].groupby(DUP_KEY, dropna=False)
        n["n_groups"] += groups.ngroups
        n["same_encounter"] += int((groups["encounter_ref"].nunique() == 1).sum())
        n["flagged"] += int(flags.str.contains("duplicate").sum())

        local_date = pd.to_datetime(df["effective_time"].str[:10])
        x = df.assign(local_date=local_date).merge(pts, on="patient_ref", how="left")
        n["pre_birth"] += int((x["local_date"] < x["birth_date"]).sum())
        n["no_birth"] += int(x["birth_date"].isna().sum())

        bp = measured[measured["loinc_code"].isin(BP_BOUNDS)]
        n["bp_n"] += len(bp)
        n["bp_bad"] += int(sum(
            ((bp["loinc_code"] == c) & ~bp["value_num"].between(lo, hi)).sum()
            for c, (lo, hi) in BP_BOUNDS.items()
        ))

        patients.update(df["patient_ref"].unique())
        loincs.update(df["loinc_code"].dropna().unique())
        for k, v in flags.replace("", "ok").value_counts().items():
            flag_counts[k] = flag_counts.get(k, 0) + int(v)
        um = df[flags.str.contains("unmapped_loinc")]
        if len(um):
            unmapped_parts.append(um[["observation_id", "display", "value_num",
                                      "unit_ucum", "qc_flags"]])

    loinc_cov = n["loinc_ok"] / n["measured"]
    ucum_cov = n["ucum_ok"] / n["numeric"] if n["numeric"] else 1.0
    enc_cov = n["enc_ok"] / n["rows"]
    orphans, pre_birth = n["orphans"], n["pre_birth"]

    checks = [
        ("LOINC coverage, measured rows", loinc_cov, 0.99, loinc_cov >= 0.99),
        ("Numeric rows with UCUM unit", ucum_cov, 1.0, ucum_cov >= 1.0),
        ("Rows with encounter reference", enc_cov, 1.0, enc_cov >= 1.0),
        ("Orphan component rows (count)", orphans, 0, orphans == 0),
        ("Rows dated before birth, local date (count)", pre_birth, 0, pre_birth == 0),
    ]

    lines = [
        "# Data quality report: Silver observations",
        "",
        "Thresholds are proposed and pending sign-off.",
        "",
        "## Coverage, linkage and time",
        "",
        "| Check | Value | Threshold | Meets |",
        "|---|---|---|---|",
    ]
    for name, value, thr, ok in checks:
        shown = f"{value:.4%}" if isinstance(value, float) else str(value)
        thr_s = f"{thr:.0%}" if isinstance(thr, float) else str(thr)
        lines.append(f"| {name} | {shown} | {thr_s} | {'yes' if ok else 'no'} |")

    lines += [
        "",
        f"- Patients without a birth date: {n['no_birth']}",
        "",
        "## Volume and time",
        "",
        f"- Rows: {n['rows']} (parents {n['parents']}, "
        f"components {n['children']}, panel containers {n['panels']})",
        f"- Patients: {len(patients)}",
        f"- Distinct LOINC codes: {len(loincs)}",
        f"- Effective time (UTC): {t_min} to {t_max}",
        "",
        "## QC flags",
        "",
        "```",
        pd.Series(flag_counts).rename_axis("qc_flags").sort_values(ascending=False, kind="stable").to_string(),
        "```",
        "",
        "## Duplicates and plausibility",
        "",
        f"- Repeat measurements (patient, time, code, value, coded value): {n['dup_rows']} rows",
        f"- Duplicate groups: {n['n_groups']}; all within one encounter: {n['same_encounter']}",
        f"- Rows flagged 'duplicate' in Silver: {n['flagged']} (kept, not deleted)",
        f"- BP readings outside project bounds: {n['bp_bad']} of {n['bp_n']} "
        f"({pct(n['bp_bad'], n['bp_n'])}). Bounds: {BP_BOUNDS}",
        "",
        "## Unmapped rows for review",
        "",
    ]
    if unmapped_parts:
        um_all = pd.concat(unmapped_parts)
        by_name = (um_all.groupby("display").size().sort_values(ascending=False, kind="stable")
                   .rename("rows").reset_index())
        lines += [f"{len(um_all)} rows, {len(by_name)} distinct display names.", "",
                  by_name.to_markdown(index=False), "",
                  f"First {min(UNMAPPED_SHOWN, len(um_all))} rows:", "",
                  um_all.head(UNMAPPED_SHOWN).to_markdown(index=False)]
    else:
        lines.append("None.")

    out = REPORTS / "data_quality.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
