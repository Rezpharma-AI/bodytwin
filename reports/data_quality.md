# Data quality report: Silver observations

Thresholds are proposed and pending sign-off.

## Coverage, linkage and time

| Check | Value | Threshold | Meets |
|---|---|---|---|
| LOINC coverage, measured rows | 99.9985% | 99% | yes |
| Numeric rows with UCUM unit | 99.9976% | 100% | no |
| Rows with encounter reference | 100.0000% | 100% | yes |
| Orphan component rows (count) | 0 | 0 | yes |
| Rows dated before birth, local date (count) | 0 | 0 | yes |

- Patients without a birth date: 0

## Volume and time

- Rows: 13037314 (parents 8946303, components 4091011, panel containers 421494)
- Patients: 17239
- Distinct LOINC codes: 302
- Effective time (UTC): 1916-07-23 06:00:11+00:00 to 2026-12-19 14:35:36+00:00

## QC flags

```
qc_flags
ok                                  12611752
panel_container                       421494
duplicate                               3878
unmapped_loinc;missing_ucum_unit         190
```

## Duplicates and plausibility

- Repeat measurements (patient, time, code, value, coded value): 3878 rows
- Duplicate groups: 3878; all within one encounter: 3739
- Rows flagged 'duplicate' in Silver: 3878 (kept, not deleted)
- BP readings outside project bounds: 169 of 494550 (0.0342%). Bounds: {'8480-6': (50.0, 260.0), '8462-4': (30.0, 160.0)}

## Unmapped rows for review

190 rows, 3 distinct display names.

| display                                          |   rows |
|:-------------------------------------------------|-------:|
| Position of body and posture (observable entity) |     64 |
| Cobb angle (observable entity)                   |     63 |
| Risser sign (finding)                            |     63 |

First 20 rows:

| observation_id                       | display                                          |   value_num |   unit_ucum | qc_flags                         |
|:-------------------------------------|:-------------------------------------------------|------------:|------------:|:---------------------------------|
| 6c53cf50-86d2-3ed2-8036-0895c8ef5f10 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 6c53cf50-86d2-3ed2-c34b-865564820aab | Cobb angle (observable entity)                   |      27.989 |         nan | unmapped_loinc;missing_ucum_unit |
| 6c53cf50-86d2-3ed2-7307-404f4b488658 | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| f39e23ad-5757-0287-b446-2c87fa451fa8 | Position of body and posture (observable entity) |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| f39e23ad-5757-0287-0f90-c827edf44198 | Cobb angle (observable entity)                   |      27.578 |         nan | unmapped_loinc;missing_ucum_unit |
| f39e23ad-5757-0287-7033-97992aff5e53 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| a24a49ac-4fbd-ad29-55a3-b4590910cab1 | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| a24a49ac-4fbd-ad29-bb1a-3ac71c01ad22 | Cobb angle (observable entity)                   |      44.075 |         nan | unmapped_loinc;missing_ucum_unit |
| a24a49ac-4fbd-ad29-371b-d57c26a2adfc | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 8f6b6c8f-185b-d096-874b-4bc80df71569 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 8f6b6c8f-185b-d096-aa90-a98e1458fc32 | Cobb angle (observable entity)                   |      48.828 |         nan | unmapped_loinc;missing_ucum_unit |
| 8f6b6c8f-185b-d096-c9c9-a44b61252ae9 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 04cd0baf-fae4-3638-5778-677f3b42dd5b | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 04cd0baf-fae4-3638-6bc5-1abe1d0ea474 | Cobb angle (observable entity)                   |      47.112 |         nan | unmapped_loinc;missing_ucum_unit |
| 04cd0baf-fae4-3638-5424-60ec017a6717 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| b7a66425-18dd-a641-a1bf-4dce9142a2e5 | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| b7a66425-18dd-a641-7d7d-738c9e04c122 | Cobb angle (observable entity)                   |      14.225 |         nan | unmapped_loinc;missing_ucum_unit |
| b7a66425-18dd-a641-7f12-111956a7cb4a | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| a07b62fa-9a30-cec6-8ddd-fa9f8e358663 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| a07b62fa-9a30-cec6-4d1c-a0b5998c4319 | Cobb angle (observable entity)                   |      19.158 |         nan | unmapped_loinc;missing_ucum_unit |
