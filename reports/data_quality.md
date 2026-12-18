# Data quality report: Silver observations

Thresholds are proposed and pending sign-off.

## Coverage, linkage and time

| Check | Value | Threshold | Meets |
|---|---|---|---|
| LOINC coverage, measured rows | 99.9994% | 99% | yes |
| Numeric rows with UCUM unit | 99.9991% | 100% | no |
| Rows with encounter reference | 100.0000% | 100% | yes |
| Orphan component rows (count) | 0 | 0 | yes |
| Rows dated before birth, local date (count) | 0 | 0 | yes |

- Patients without a birth date: 0

## Volume and time

- Rows: 541229 (parents 374809, components 166420, panel containers 17397)
- Patients: 679
- Distinct LOINC codes: 273
- Effective time (UTC): 1942-08-19 11:45:03+00:00 to 2026-12-17 12:15:24+00:00

## QC flags

```
qc_flags
ok                                  523730
panel_container                      17397
duplicate                               99
unmapped_loinc;missing_ucum_unit         3
```

## Duplicates and plausibility

- Repeat measurements (patient, time, code, value, coded value): 99 rows
- Duplicate groups: 99; all within one encounter: 99
- Rows flagged 'duplicate' in Silver: 99 (kept, not deleted)
- BP readings outside project bounds: 1 of 20572 (0.0049%). Bounds: {'8480-6': (50.0, 260.0), '8462-4': (30.0, 160.0)}

## Unmapped rows for review

| observation_id                       | display                                          |   value_num |   unit_ucum | qc_flags                         |
|:-------------------------------------|:-------------------------------------------------|------------:|------------:|:---------------------------------|
| 5c39a9da-6fb0-3cbb-e6b2-dbeec73a4bb5 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 5c39a9da-6fb0-3cbb-62bd-1a8f7271f2a4 | Cobb angle (observable entity)                   |      18.394 |         nan | unmapped_loinc;missing_ucum_unit |
| 5c39a9da-6fb0-3cbb-44b5-d6a9e47b7142 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
