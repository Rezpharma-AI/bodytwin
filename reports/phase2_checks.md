# Phase 2 leakage and point-in-time checks

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Rows checked: 3835. Patients: 138.

| Check | Result | Detail |
|---|---|---|
| bmi_time <= as_of | PASS | 0 violations |
| egfr_time <= as_of | PASS | 0 violations |
| last_antihtn_time <= as_of | PASS | 0 violations |
| label_time > as_of | PASS |  |
| label_time is the next visit | PASS | 0 mismatches |
| label equals next visit's control status | PASS | 0 mismatches |
| current-visit SBP/DBP/status match visit table | PASS | 0 mismatches, 0 unmatched rows |
| history means use visits up to as_of only | PASS | 0 mismatches |
| medication count uses requests authored up to as_of | PASS | 0 mismatches |
| last medication time present iff count > 0 | PASS | 0 inconsistent rows |
| one row per patient and as_of | PASS |  |
| visit_idx >= 1 and days_since_first >= 0 | PASS |  |
| labels are binary | PASS |  |
| no missing sbp, dbp or label | PASS |  |
| dataset hash matches manifest | PASS |  |

Overall: PASS (0 failed)
