"""Treatment response, restricted to the period after hypertension onset.

Onset  : earliest Condition (SNOMED 59621000) onsetDateTime, or onsetPeriod.start,
         falling back to recordedDate.
Before : paired visits from onset up to (not including) the first antihypertensive request.
After  : paired visits at or after the first antihypertensive request.
Patients whose first request precedes onset are excluded and counted.
All times are converted to UTC before comparison.

Limitation: prescriptions follow high BP (confounding by indication), so this
comparison is still observational.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from extract_clinical import ANTIHTN_PATTERN

BRONZE = Path("data/bronze/fhir")
SILVER = Path("data/silver")
HTN_SNOMED = "59621000"


def onset_times() -> dict:
    onsets = {}
    for f in sorted(BRONZE.glob("*.json")):
        bundle = json.loads(f.read_text(encoding="utf-8"))
        for entry in bundle.get("entry", []):
            res = entry.get("resource", {})
            if res.get("resourceType") != "Condition":
                continue
            codes = {c.get("code") for c in res.get("code", {}).get("coding", [])}
            if HTN_SNOMED not in codes:
                continue
            raw = (res.get("onsetDateTime")
                   or (res.get("onsetPeriod") or {}).get("start")
                   or res.get("recordedDate"))
            if not raw:
                continue
            ref = res["subject"]["reference"]
            t = pd.to_datetime(raw, utc=True)
            if ref not in onsets or t < onsets[ref]:
                onsets[ref] = t
    return onsets


def main() -> None:
    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    visits["t_utc"] = pd.to_datetime(visits["t_utc"], utc=True)

    meds = pd.read_parquet(SILVER / "medreq.parquet")
    meds = meds[meds["display"].fillna("").str.contains(ANTIHTN_PATTERN)]
    first_request = meds.groupby("patient_ref")["authored_utc"].min().to_dict()
    onset = onset_times()

    print(f"Patients with a hypertension onset date: {len(onset)}")
    print(f"Patients with an antihypertensive request: {len(first_request)}")

    rows = []
    excluded_request_before_onset = 0
    only_before = only_after = 0
    for p, grp in visits.groupby("patient_ref"):
        if p not in first_request or p not in onset:
            continue
        t_on, t0 = onset[p], first_request[p]
        if t0 <= t_on:
            excluded_request_before_onset += 1
            continue
        before = grp[(grp["t_utc"] >= t_on) & (grp["t_utc"] < t0)]
        after = grp[grp["t_utc"] >= t0]
        if len(before) and len(after):
            rows.append({
                "patient_ref": p,
                "n_before": len(before),
                "n_after": len(after),
                "sbp_before": before["sbp"].mean(),
                "sbp_after": after["sbp"].mean(),
                "dbp_before": before["dbp"].mean(),
                "dbp_after": after["dbp"].mean(),
                "ctrl_before": before["controlled"].mean(),
                "ctrl_after": after["controlled"].mean(),
            })
        elif len(before):
            only_before += 1
        else:
            only_after += 1

    rows = pd.DataFrame(rows)
    n = len(rows)
    print(f"Excluded (first request before onset):   {excluded_request_before_onset}")
    print(f"Visits on both sides (onset to request): {n}")
    print(f"  only between onset and request:        {only_before}")
    print(f"  only after request:                    {only_after}")
    if n:
        print(f"  median visits before / after:          "
              f"{rows['n_before'].median():.0f} / {rows['n_after'].median():.0f}")

    if n < 3:
        print("\nToo few patients to test.")
        return

    t_crit = stats.t.ppf(0.975, n - 1)
    print()
    for col in ["sbp", "dbp"]:
        diff = rows[f"{col}_after"] - rows[f"{col}_before"]
        _, p_val = stats.ttest_rel(rows[f"{col}_after"], rows[f"{col}_before"])
        half = t_crit * diff.std(ddof=1) / np.sqrt(n)
        print(f"{col.upper()}: before {rows[col + '_before'].mean():.1f}  "
              f"after {rows[col + '_after'].mean():.1f}  "
              f"change {diff.mean():+.2f} "
              f"(95% CI {diff.mean() - half:+.2f} to {diff.mean() + half:+.2f}), "
              f"paired t p={p_val:.3g}")
    print(f"Control rate: before {rows['ctrl_before'].mean():.1%}  "
          f"after {rows['ctrl_after'].mean():.1%}")

    out = SILVER / "treatment_response_onset.parquet"
    rows.to_parquet(out, index=False)
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()