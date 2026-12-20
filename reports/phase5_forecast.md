# Phase 5: BP forecasting with calibrated 90% intervals (Run B)

Training cohort: Run B (Massachusetts, seed 2027), 95148 rows, 3997 patients.
External cohort: California (seed 2028), 31774 rows, 1433 patients. No refitting.

Temporal cutoff: 2024-02-22 03:44:15+00:00. Targets: next visit SBP and DBP (mm[Hg]).
Median days to next visit: 49 (Massachusetts), 60 (California). Horizon is not used as a feature.

| Target | Method | Internal MAE | Internal coverage | Temporal MAE | Temporal coverage | External MAE | External coverage | External 90% width |
|---|---|---|---|---|---|---|---|---|
| next_sbp | persistence | 5.88 | 0.915 | 5.84 | 0.916 | 5.94 | 0.909 | 25.0 |
| next_sbp | history_mean | 5.50 | 0.903 | 5.62 | 0.888 | 5.61 | 0.898 | 22.9 |
| next_sbp | ridge | 5.02 | 0.898 | 4.97 | 0.895 | 5.11 | 0.892 | 20.2 |
| next_dbp | persistence | 3.80 | 0.905 | 3.77 | 0.914 | 3.84 | 0.901 | 15.0 |
| next_dbp | history_mean | 3.79 | 0.909 | 3.98 | 0.888 | 3.92 | 0.904 | 16.6 |
| next_dbp | ridge | 3.38 | 0.897 | 3.36 | 0.899 | 3.46 | 0.892 | 13.4 |

Pass criteria (PROPOSED, pending sign-off): MAE below persistence; coverage in (0.85, 0.95).

- next_sbp, internal: ridge MAE 5.02 vs persistence 5.88 (beats); ridge coverage 0.898 (in (0.85, 0.95) band).
- next_sbp, temporal: ridge MAE 4.97 vs persistence 5.84 (beats); ridge coverage 0.895 (in (0.85, 0.95) band).
- next_sbp, external: ridge MAE 5.11 vs persistence 5.94 (beats); ridge coverage 0.892 (in (0.85, 0.95) band).
- next_dbp, internal: ridge MAE 3.38 vs persistence 3.80 (beats); ridge coverage 0.897 (in (0.85, 0.95) band).
- next_dbp, temporal: ridge MAE 3.36 vs persistence 3.77 (beats); ridge coverage 0.899 (in (0.85, 0.95) band).
- next_dbp, external: ridge MAE 3.46 vs persistence 3.84 (beats); ridge coverage 0.892 (in (0.85, 0.95) band).

## Notes

- Persistence and history_mean have no fitted parameters. Their intervals still come from the calibration split, so the comparison is like for like.
- Interval coverage is the empirical share of test visits inside the interval. A coverage far below 0.90 means the intervals are too narrow; far above means too wide.
- Synthea's BP dynamics are simulated. These results check the pipeline, not clinical forecasting skill.
- The feature list (FULL) is inlined in this script for reproducibility; it matches the 11 features used in Phase 3.
