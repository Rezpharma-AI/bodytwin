# Phase 5: BP forecasting with calibrated 90% intervals

> **Superseded.** All numbers below are Run A (Massachusetts, seed 42, 679
> patients, 541,229 Silver rows). The current Silver build is Run B (17,239
> patients, 13,037,314 rows). Not re-run. See phase_closure_0_1.md.

Temporal cutoff: 2023-09-01 11:49:28+00:00. Targets: next visit SBP and DBP (mm[Hg]).
Median days to next visit: 35 (Massachusetts), 91 (California). Horizon is not used as a feature.

| Target | Method | Internal MAE | Internal coverage | Temporal MAE | Temporal coverage | External MAE | External coverage | External 90% width |
|---|---|---|---|---|---|---|---|---|
| next_sbp | persistence | 5.67 | 0.910 | 5.51 | 0.926 | 5.95 | 0.901 | 24.0 |
| next_sbp | history_mean | 5.27 | 0.884 | 4.95 | 0.896 | 5.80 | 0.854 | 20.5 |
| next_sbp | ridge | 4.85 | 0.876 | 4.69 | 0.902 | 5.36 | 0.862 | 18.3 |
| next_dbp | persistence | 3.60 | 0.907 | 3.54 | 0.930 | 3.90 | 0.891 | 15.0 |
| next_dbp | history_mean | 3.60 | 0.857 | 3.21 | 0.927 | 3.63 | 0.850 | 12.7 |
| next_dbp | ridge | 3.27 | 0.883 | 3.12 | 0.913 | 3.43 | 0.869 | 12.6 |

Pass criteria (PROPOSED, pending sign-off): MAE below persistence; coverage in (0.85, 0.95).

- next_sbp, internal: ridge MAE 4.85 vs persistence 5.67 (beats); ridge coverage 0.876 (in (0.85, 0.95) band).
- next_sbp, temporal: ridge MAE 4.69 vs persistence 5.51 (beats); ridge coverage 0.902 (in (0.85, 0.95) band).
- next_sbp, external: ridge MAE 5.36 vs persistence 5.95 (beats); ridge coverage 0.862 (in (0.85, 0.95) band).
- next_dbp, internal: ridge MAE 3.27 vs persistence 3.60 (beats); ridge coverage 0.883 (in (0.85, 0.95) band).
- next_dbp, temporal: ridge MAE 3.12 vs persistence 3.54 (beats); ridge coverage 0.913 (in (0.85, 0.95) band).
- next_dbp, external: ridge MAE 3.43 vs persistence 3.90 (beats); ridge coverage 0.869 (in (0.85, 0.95) band).

## Notes

- Persistence and history_mean have no fitted parameters. Their intervals still come from the calibration split, so the comparison is like for like.
- Interval coverage is the empirical share of test visits inside the interval. A coverage far below 0.90 means the intervals are too narrow; far above means too wide.
- Synthea's BP dynamics are simulated. These results check the pipeline, not clinical forecasting skill.
