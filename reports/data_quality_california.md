# Data quality report: Silver observations

Thresholds are proposed and pending sign-off.

## Coverage, linkage and time

| Check | Value | Threshold | Meets |
|---|---|---|---|
| LOINC coverage, measured rows | 99.9987% | 99% | yes |
| Numeric rows with UCUM unit | 99.9979% | 100% | no |
| Rows with encounter reference | 100.0000% | 100% | yes |
| Orphan component rows (count) | 0 | 0 | yes |
| Rows dated before birth, local date (count) | 0 | 0 | yes |

- Patients without a birth date: 0

## Volume and time

- Rows: 4590697 (parents 3129557, components 1461140, panel containers 153852)
- Patients: 6747
- Distinct LOINC codes: 282
- Effective time (UTC): 1916-10-14 19:19:47+00:00 to 2026-12-23 06:00:26+00:00

## QC flags

```
qc_flags
ok                                  4435383
panel_container                      153852
duplicate                              1404
unmapped_loinc;missing_ucum_unit         58
```

## Duplicates and plausibility

- Repeat measurements (patient, time, code, value, coded value): 1404 rows
- Duplicate groups: 1404; all within one encounter: 1374
- Rows flagged 'duplicate' in Silver: 1404 (kept, not deleted)
- BP readings outside project bounds: 39 of 183878 (0.0212%). Bounds: {'8480-6': (50.0, 260.0), '8462-4': (30.0, 160.0)}

## Unmapped rows for review

58 rows, 3 distinct display names.

| display                                          |   rows |
|:-------------------------------------------------|-------:|
| Position of body and posture (observable entity) |     20 |
| Cobb angle (observable entity)                   |     19 |
| Risser sign (finding)                            |     19 |

First 20 rows:

| observation_id                       | display                                          |   value_num |   unit_ucum | qc_flags                         |
|:-------------------------------------|:-------------------------------------------------|------------:|------------:|:---------------------------------|
| 56cc28fc-2107-7ff6-45c9-f4eb0327b480 | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| 56cc28fc-2107-7ff6-7215-534c05a25cf8 | Cobb angle (observable entity)                   |      42.977 |         nan | unmapped_loinc;missing_ucum_unit |
| 56cc28fc-2107-7ff6-ac29-ad03ff574b5b | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| d0b635fd-1f2c-4dc9-297d-64a3519c17ad | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| d0b635fd-1f2c-4dc9-ae88-57147399958d | Cobb angle (observable entity)                   |      12.855 |         nan | unmapped_loinc;missing_ucum_unit |
| d0b635fd-1f2c-4dc9-70b7-2397d00422a3 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 83cd3e69-4532-6ff2-8331-95718837cedf | Position of body and posture (observable entity) |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 83cd3e69-4532-6ff2-e53f-e65d8987a183 | Cobb angle (observable entity)                   |      49.814 |         nan | unmapped_loinc;missing_ucum_unit |
| 83cd3e69-4532-6ff2-68dd-74766d5923fb | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 22b7baa7-c973-29af-3466-96320d53bda5 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 22b7baa7-c973-29af-c4dc-4687916d7801 | Cobb angle (observable entity)                   |      62.894 |         nan | unmapped_loinc;missing_ucum_unit |
| 22b7baa7-c973-29af-10f0-af58f960ba93 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 4cdc2e54-53d6-2c00-9bf1-965a9832fb49 | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 4cdc2e54-53d6-2c00-9122-d31a0addc8f0 | Cobb angle (observable entity)                   |      49.431 |         nan | unmapped_loinc;missing_ucum_unit |
| 4cdc2e54-53d6-2c00-1575-65cd9aeaacbb | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 3b9da505-e60e-312d-9703-6daa20c79d30 | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 3b9da505-e60e-312d-cfe1-bf5c2247e043 | Cobb angle (observable entity)                   |      16.656 |         nan | unmapped_loinc;missing_ucum_unit |
| 3b9da505-e60e-312d-24e7-9e20e6769617 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 4234d98f-67b6-77c8-d247-292e6463a156 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 4234d98f-67b6-77c8-436b-cc0e1d0e4723 | Cobb angle (observable entity)                   |      14.459 |         nan | unmapped_loinc;missing_ucum_unit |
