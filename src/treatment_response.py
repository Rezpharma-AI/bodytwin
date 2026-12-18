"""Does simulated blood pressure change after the first antihypertensive request?

Population: hypertensive patients with an antihypertensive request.
Before : paired visits before the first request.
After  : paired visits at or after the first request (all remaining visits).
Within-patient change is tested across patients. Only patients with at least
one visit on each side are included.

Limitation: prescriptions follow high BP (confounding by indication), so a
null here is not proof of no treatment effect. A clear drop is informative.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from extract_clinical import ANTIHTN_PATTERN

SILVER = Path("data/silver")


def main() -> None:
    visits = pd.read_parquet(SILVER / "htn_visits.parquet")
    visits["t_utc"] = pd.to_datetime(visits["t_utc"], utc=True)

    meds = pd.read_parquet(SILVER / "medreq.parquet")
    meds = meds[meds["display"].fillna("").str.contains(ANTIHTN_PATTERN)]
    first_request = meds.groupby("patient_ref")["authored_utc"].min().to_dict()

    cohort = visits["patient_ref"].unique()
    with_meds = [p for p in cohort if p in first_request]
    print(f"Cohort:                                  {len(cohort)}")
    print(f"With an antihypertensive request:        {len(with_meds)}")
    print(f"Without one:                             {len(cohort) - len(with_meds)}")

    rows, only_before, only_after = [], 0, 0
    for p, grp in visits.groupby("patient_ref"):
        if p not in first_request:
            continue
        t0 = first_request[p]
        before = grp[grp["t_utc"] < t0]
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
    print(f"Visits on both sides of first request:   {n}")
    print(f"  only before (no post-treatment visit): {only_before}")
    print(f"  only after (no pre-treatment visit):   {only_after}")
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

    out = SILVER / "treatment_response.parquet"
    rows.to_parquet(out, index=False)
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()