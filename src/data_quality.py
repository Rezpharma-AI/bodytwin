"""Data quality report for the Silver layer (framework Section 4.5, Phase 1 exit).

Writes reports/data_quality.md. Thresholds are PROPOSED and need sign-off.
The pre-birth check compares the local calendar date in each timestamp with the
birth date, so the UTC conversion cannot shift birth-day measurements.
"""
from pathlib import Path

import pandas as pd

SILVER = Path("data/silver")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

BP_BOUNDS = {"8480-6": (50.0, 260.0), "8462-4": (30.0, 160.0)}
DUP_KEY = ["patient_ref", "effective_time", "loinc_code", "value_num", "value_coded"]


def pct(n: int, d: int) -> str:
    return f"{n / d:.4%}" if d else "n/a"


def main() -> None:
    df = pd.read_parquet(SILVER / "observations.parquet")
    df["t_utc"] = pd.to_datetime(df["effective_time"], utc=True)
    flags = df["qc_flags"].fillna("")

    is_panel = flags.str.contains("panel_container")
    measured = df[~is_panel]
    numeric = measured[measured["value_num"].notna()]
    children = df[df["parent_id"].notna()]
    ids = set(df["observation_id"])

    # Coverage and linkage
    loinc_cov = measured["loinc_code"].notna().mean()
    ucum_cov = numeric["unit_ucum"].notna().mean() if len(numeric) else 1.0
    enc_cov = df["encounter_ref"].notna().mean()
    orphans = int((~children["parent_id"].isin(ids)).sum())

    # Duplicates (flagged in Silver; counted here)
    elig = measured[measured["loinc_code"].notna()]
    dup_all = elig.duplicated(DUP_KEY, keep=False)
    dup_rows = int(elig.duplicated(DUP_KEY, keep="first").sum())
    dup_groups = elig[dup_all].groupby(DUP_KEY, dropna=False)
    n_groups = dup_groups.ngroups
    same_encounter = int((dup_groups["encounter_ref"].nunique() == 1).sum())
    flagged = int(flags.str.contains("duplicate").sum())

    # Temporal consistency: local calendar date vs birth date
    local_date = pd.to_datetime(df["effective_time"].str[:10])
    pts = pd.read_parquet(SILVER / "patients.parquet")[["patient_ref", "birth_date"]]
    x = df.assign(local_date=local_date).merge(pts, on="patient_ref", how="left")
    pre_birth = int((x["local_date"] < x["birth_date"]).sum())
    no_birth = int(x["birth_date"].isna().sum())

    # Plausibility
    bp = measured[measured["loinc_code"].isin(BP_BOUNDS)]
    bp_bad = int(sum(
        ((bp["loinc_code"] == c) & ~bp["value_num"].between(lo, hi)).sum()
        for c, (lo, hi) in BP_BOUNDS.items()
    ))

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
        f"- Patients without a birth date: {no_birth}",
        "",
        "## Volume and time",
        "",
        f"- Rows: {len(df)} (parents {int(df['parent_id'].isna().sum())}, "
        f"components {len(children)}, panel containers {int(is_panel.sum())})",
        f"- Patients: {df['patient_ref'].nunique()}",
        f"- Distinct LOINC codes: {df['loinc_code'].nunique()}",
        f"- Effective time (UTC): {df['t_utc'].min()} to {df['t_utc'].max()}",
        "",
        "## QC flags",
        "",
        "```",
        flags.replace("", "ok").value_counts().to_string(),
        "```",
        "",
        "## Duplicates and plausibility",
        "",
        f"- Repeat measurements (patient, time, code, value, coded value): {dup_rows} rows",
        f"- Duplicate groups: {n_groups}; all within one encounter: {same_encounter}",
        f"- Rows flagged 'duplicate' in Silver: {flagged} (kept, not deleted)",
        f"- BP readings outside project bounds: {bp_bad} of {len(bp)} "
        f"({pct(bp_bad, len(bp))}). Bounds: {BP_BOUNDS}",
        "",
        "## Unmapped rows for review",
        "",
    ]
    unmapped = df[flags.str.contains("unmapped_loinc")]
    if len(unmapped):
        lines.append(unmapped[["observation_id", "display", "value_num",
                               "unit_ucum", "qc_flags"]].to_markdown(index=False))
    else:
        lines.append("None.")

    out = REPORTS / "data_quality.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()