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
| a07b62fa-9a30-cec6-5594-89e2979f43d2 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 91cce2ac-ce8b-ead4-d11b-0bd41d4a7979 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 91cce2ac-ce8b-ead4-3296-d800b5a87355 | Cobb angle (observable entity)                   |      19.996 |         nan | unmapped_loinc;missing_ucum_unit |
| 91cce2ac-ce8b-ead4-e722-be54b98b6743 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| acbe9fca-9139-a873-2621-71364ff80d6a | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| acbe9fca-9139-a873-54fa-00af6eeb051f | Cobb angle (observable entity)                   |      19.298 |         nan | unmapped_loinc;missing_ucum_unit |
| acbe9fca-9139-a873-4dc5-d9764edc37b5 | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| f151c5dd-5ba7-42d9-331f-2026ef3f7c81 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| f151c5dd-5ba7-42d9-a8f9-7c095ed1d27a | Cobb angle (observable entity)                   |      22.488 |         nan | unmapped_loinc;missing_ucum_unit |
| f151c5dd-5ba7-42d9-09c1-8e1316756cdd | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| d5cae3ee-b6f2-02b5-35ac-dc2c885fb4d7 | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| d5cae3ee-b6f2-02b5-c4a9-a6211adaae77 | Cobb angle (observable entity)                   |      41.338 |         nan | unmapped_loinc;missing_ucum_unit |
| d5cae3ee-b6f2-02b5-a032-4296e772d813 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 0e0e0389-fea8-1213-56f8-f5ce10f2a602 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 0e0e0389-fea8-1213-0814-79149ed7a750 | Cobb angle (observable entity)                   |      32.168 |         nan | unmapped_loinc;missing_ucum_unit |
| 0e0e0389-fea8-1213-6b52-9202769c9a7b | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 2a58ef84-edfd-477d-93aa-0cffe77808a7 | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 2a58ef84-edfd-477d-ab9e-9f9deb5af033 | Cobb angle (observable entity)                   |      44.69  |         nan | unmapped_loinc;missing_ucum_unit |
| 2a58ef84-edfd-477d-9744-1da26c12cdc2 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 060d441e-0b78-2222-b9fa-bce0298e706b | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 060d441e-0b78-2222-0568-cbc24d1224eb | Cobb angle (observable entity)                   |      16.766 |         nan | unmapped_loinc;missing_ucum_unit |
| 060d441e-0b78-2222-ff2e-f8acdd12dba1 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 1ed21246-e336-1dbd-ad22-74f52bc85d3a | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 1ed21246-e336-1dbd-c07b-5de8e64ba158 | Cobb angle (observable entity)                   |      56.505 |         nan | unmapped_loinc;missing_ucum_unit |
| 1ed21246-e336-1dbd-897d-d3d6a56e8ab2 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 5da0222b-6098-f491-3225-3d93c4206ea1 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 5da0222b-6098-f491-a06c-aa7afd4cb4ad | Cobb angle (observable entity)                   |      37.176 |         nan | unmapped_loinc;missing_ucum_unit |
| 5da0222b-6098-f491-5da2-ee3fceeecbc3 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| ce9271ec-72fc-3efd-04e8-13bc3ba51603 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| ce9271ec-72fc-3efd-3c09-3a1fcdcb5142 | Cobb angle (observable entity)                   |      17.655 |         nan | unmapped_loinc;missing_ucum_unit |
| ce9271ec-72fc-3efd-7c57-06fa9ff71278 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 92224f82-d1a5-ab14-abe2-65b4399850a0 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 92224f82-d1a5-ab14-1947-4df2a9aa438c | Cobb angle (observable entity)                   |      46.006 |         nan | unmapped_loinc;missing_ucum_unit |
| 92224f82-d1a5-ab14-6279-cd64af0d69af | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| d7d87448-9b02-161f-b55c-8c4fc158c8d2 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| d7d87448-9b02-161f-1f3f-cb2a88c5f6e0 | Cobb angle (observable entity)                   |      58.117 |         nan | unmapped_loinc;missing_ucum_unit |
| d7d87448-9b02-161f-f711-2a794d21f90e | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 1a4c91b6-732c-198a-f79c-cd59bc1417fd | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 2f709336-58f4-ffc7-c82e-8962ff0fa1c2 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 2f709336-58f4-ffc7-3f37-90d451addfe6 | Cobb angle (observable entity)                   |      47.732 |         nan | unmapped_loinc;missing_ucum_unit |
| 2f709336-58f4-ffc7-550a-6fa635b2dfb3 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| e6edeccb-855e-16c4-8b31-70898c83a691 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| e6edeccb-855e-16c4-7dbc-436eecbb650b | Cobb angle (observable entity)                   |      19.103 |         nan | unmapped_loinc;missing_ucum_unit |
| e6edeccb-855e-16c4-1a93-012465497c65 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 4820dad3-3a98-b8a5-c0ff-cd9881da05db | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 4820dad3-3a98-b8a5-f301-ac38fdc9b89a | Cobb angle (observable entity)                   |      11.02  |         nan | unmapped_loinc;missing_ucum_unit |
| 4820dad3-3a98-b8a5-c04e-b797bdeae262 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 8ed65ed6-ef17-53ab-9596-857f08e4c123 | Cobb angle (observable entity)                   |      47.392 |         nan | unmapped_loinc;missing_ucum_unit |
| 8ed65ed6-ef17-53ab-2e18-c620fb4f10aa | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 5a51260b-e6f9-c023-7e9e-cf1af6311401 | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 5a51260b-e6f9-c023-658b-3f3c2f42eb9d | Cobb angle (observable entity)                   |      24.769 |         nan | unmapped_loinc;missing_ucum_unit |
| 5a51260b-e6f9-c023-5fbd-e57e5ed87093 | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| b219dd53-9232-8f5c-d359-600d43a09372 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| b219dd53-9232-8f5c-8d1e-b72aeedca5fa | Cobb angle (observable entity)                   |      42.067 |         nan | unmapped_loinc;missing_ucum_unit |
| b219dd53-9232-8f5c-543d-b8574f6be522 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 1eb5a415-63f1-08b9-220f-23ec32551f17 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 1eb5a415-63f1-08b9-1483-b316ed4c4a15 | Cobb angle (observable entity)                   |      31.255 |         nan | unmapped_loinc;missing_ucum_unit |
| 1eb5a415-63f1-08b9-6386-12c37908daf0 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 73feaf0c-b596-15f3-c3bf-83ef2753f5d2 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 73feaf0c-b596-15f3-a4c7-fe812da72e33 | Cobb angle (observable entity)                   |      60.747 |         nan | unmapped_loinc;missing_ucum_unit |
| 73feaf0c-b596-15f3-7d62-95d1b5db3783 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 844974bf-6ef9-521f-1cf7-d163da2a226e | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 844974bf-6ef9-521f-73cd-fc5653a5b36a | Cobb angle (observable entity)                   |      17.183 |         nan | unmapped_loinc;missing_ucum_unit |
| 844974bf-6ef9-521f-c4bf-732d232945cd | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 68df75f1-35c9-02af-f0d5-2ad1634a51f2 | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 68df75f1-35c9-02af-684b-e5c28d19ddd6 | Cobb angle (observable entity)                   |      26.118 |         nan | unmapped_loinc;missing_ucum_unit |
| 68df75f1-35c9-02af-0f26-5c75a26059e0 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 2a832954-4063-71b7-bb68-e967bece1455 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 2a832954-4063-71b7-c799-e873b597cbee | Cobb angle (observable entity)                   |      12.866 |         nan | unmapped_loinc;missing_ucum_unit |
| 2a832954-4063-71b7-1664-8d9445bfbe54 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 474d9b7a-1adb-a494-8c09-b05eafbc8ab0 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 474d9b7a-1adb-a494-7793-20e8a27ddc10 | Cobb angle (observable entity)                   |      17.801 |         nan | unmapped_loinc;missing_ucum_unit |
| 474d9b7a-1adb-a494-a9f8-2e564f35d862 | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| ffb3eeeb-2ede-4033-0409-47e01d42576b | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| ffb3eeeb-2ede-4033-ac3c-657e873d0090 | Cobb angle (observable entity)                   |      23.782 |         nan | unmapped_loinc;missing_ucum_unit |
| ffb3eeeb-2ede-4033-3d9f-71be5488b7df | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 11c0b169-b30f-c181-dd60-866d99617823 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| 11c0b169-b30f-c181-74b2-8ca6a64153e2 | Cobb angle (observable entity)                   |      17.68  |         nan | unmapped_loinc;missing_ucum_unit |
| 11c0b169-b30f-c181-8da5-457a92d89d8d | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| b59d8f85-bfad-bc8b-90fa-82e83d2ba79a | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| b59d8f85-bfad-bc8b-a062-4f6a3944d7a7 | Cobb angle (observable entity)                   |      41.452 |         nan | unmapped_loinc;missing_ucum_unit |
| b59d8f85-bfad-bc8b-ead7-0cd5716171ba | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 798819ff-a5da-eb0b-ca06-df6f0c703bc9 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 798819ff-a5da-eb0b-5497-2cfb382117ed | Cobb angle (observable entity)                   |      37.91  |         nan | unmapped_loinc;missing_ucum_unit |
| 798819ff-a5da-eb0b-6df6-87abf116b5e8 | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 1f7ce82e-6bc6-f733-e967-e324a6bec0d3 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 1f7ce82e-6bc6-f733-6c54-4b933fa29f15 | Cobb angle (observable entity)                   |      42.683 |         nan | unmapped_loinc;missing_ucum_unit |
| 1f7ce82e-6bc6-f733-5c47-864b14c1f55e | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| cf6be6e9-6cae-462e-6807-192fd66f6633 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| cf6be6e9-6cae-462e-3d9d-ddf94ff623b4 | Cobb angle (observable entity)                   |      49.05  |         nan | unmapped_loinc;missing_ucum_unit |
| cf6be6e9-6cae-462e-5ebd-8be1c3396afd | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 5d55e3bd-b946-8c84-4ee2-6388524d2c6b | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 5d55e3bd-b946-8c84-ce41-22d41178e2f2 | Cobb angle (observable entity)                   |      41.884 |         nan | unmapped_loinc;missing_ucum_unit |
| 5d55e3bd-b946-8c84-0f67-d5cba7c577dd | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 498e0fbf-1c1e-45c5-1458-2c0a64c00f2c | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 498e0fbf-1c1e-45c5-e9b1-1b6fe6703413 | Cobb angle (observable entity)                   |      37.283 |         nan | unmapped_loinc;missing_ucum_unit |
| 498e0fbf-1c1e-45c5-03c9-ce4a9c782f12 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| d9ae1ee6-4efa-7ad3-1d28-9f2374089e8c | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| d9ae1ee6-4efa-7ad3-46b6-d8e988d818eb | Cobb angle (observable entity)                   |      29.428 |         nan | unmapped_loinc;missing_ucum_unit |
| d9ae1ee6-4efa-7ad3-6007-97c0348ccbc7 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| dfad6b33-7dc7-fd1f-6e32-a97187de9747 | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| dfad6b33-7dc7-fd1f-ed35-516c31994648 | Cobb angle (observable entity)                   |      13.489 |         nan | unmapped_loinc;missing_ucum_unit |
| dfad6b33-7dc7-fd1f-de51-422cfc05453f | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 42cb4e12-7c32-16f6-574c-92ff6f9db78b | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| 42cb4e12-7c32-16f6-9a8c-bab717ea3d12 | Cobb angle (observable entity)                   |      27.889 |         nan | unmapped_loinc;missing_ucum_unit |
| 42cb4e12-7c32-16f6-2ad6-f61cb5a005c8 | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 463c6bb4-7ea2-2396-a07f-9aff42398cf7 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 463c6bb4-7ea2-2396-e378-f86844dfdc4f | Cobb angle (observable entity)                   |      21.781 |         nan | unmapped_loinc;missing_ucum_unit |
| 463c6bb4-7ea2-2396-532f-cc4b44413b2d | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| e81616e8-fcf7-8243-cca3-34b7906ca83e | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| e81616e8-fcf7-8243-270f-6c980ac5a063 | Cobb angle (observable entity)                   |      16.923 |         nan | unmapped_loinc;missing_ucum_unit |
| e81616e8-fcf7-8243-1650-576ca7945c7a | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| db2692aa-cba3-239a-7de2-52b420e38b3a | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| db2692aa-cba3-239a-4327-661e8968d6c6 | Cobb angle (observable entity)                   |      38.215 |         nan | unmapped_loinc;missing_ucum_unit |
| db2692aa-cba3-239a-37f4-07092916b82d | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 14184634-e808-f0de-b5b2-a9f9152c3593 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 14184634-e808-f0de-c6c6-e046bd09e5b4 | Cobb angle (observable entity)                   |      11.891 |         nan | unmapped_loinc;missing_ucum_unit |
| 14184634-e808-f0de-7f91-195bcd5c4b0d | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| 07377c81-9978-53ec-ea78-a7fc4b04ed6f | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| 07377c81-9978-53ec-5fc4-ded231429db0 | Cobb angle (observable entity)                   |      22.276 |         nan | unmapped_loinc;missing_ucum_unit |
| 07377c81-9978-53ec-078b-8165d2ad2047 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| e4a5d8e4-4b4f-59c5-71e2-d389d62bb15b | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| e4a5d8e4-4b4f-59c5-63b2-e86d2ff55e8f | Cobb angle (observable entity)                   |      28.585 |         nan | unmapped_loinc;missing_ucum_unit |
| e4a5d8e4-4b4f-59c5-089d-8a088166463a | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| e487d328-af71-a083-7ddd-01de208313ee | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| e487d328-af71-a083-f72e-199107a5af3d | Cobb angle (observable entity)                   |      47.617 |         nan | unmapped_loinc;missing_ucum_unit |
| e487d328-af71-a083-f891-0ebd67223eef | Risser sign (finding)                            |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| a3570656-4523-53a7-6502-79fb03c4661b | Position of body and posture (observable entity) |       6     |         nan | unmapped_loinc;missing_ucum_unit |
| a3570656-4523-53a7-1041-7a64959c7d47 | Cobb angle (observable entity)                   |      27.11  |         nan | unmapped_loinc;missing_ucum_unit |
| a3570656-4523-53a7-6972-6a46e71bc738 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 5862d0b4-fcb9-33bf-fde9-661132d89a3c | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 6f0e8365-be71-dd48-1a2e-928c1993ddcf | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 6f0e8365-be71-dd48-839f-63a48d77e6ca | Cobb angle (observable entity)                   |      16.805 |         nan | unmapped_loinc;missing_ucum_unit |
| 6f0e8365-be71-dd48-40f5-8562a0302c08 | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 1f3cf1dd-ce07-56b3-1fc2-5bb39d64cab2 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 1f3cf1dd-ce07-56b3-4660-d5518d8d5d36 | Cobb angle (observable entity)                   |      33.85  |         nan | unmapped_loinc;missing_ucum_unit |
| 1f3cf1dd-ce07-56b3-4aa0-b37ff2b02a8a | Risser sign (finding)                            |       0     |         nan | unmapped_loinc;missing_ucum_unit |
| f09c9345-7fd3-8698-7194-1c5772007044 | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| f09c9345-7fd3-8698-b151-66579e5202f0 | Cobb angle (observable entity)                   |      43.967 |         nan | unmapped_loinc;missing_ucum_unit |
| f09c9345-7fd3-8698-cf1b-8de2696d412f | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| daa3ef5b-62f7-ad07-fa53-956f2ccb109b | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| daa3ef5b-62f7-ad07-1ec9-498790564ce5 | Cobb angle (observable entity)                   |      28.621 |         nan | unmapped_loinc;missing_ucum_unit |
| daa3ef5b-62f7-ad07-b62a-53c4e5102bc0 | Risser sign (finding)                            |       1     |         nan | unmapped_loinc;missing_ucum_unit |
| 5d024f1a-e04d-8b23-746f-c8688c3df727 | Position of body and posture (observable entity) |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| 5d024f1a-e04d-8b23-9904-bfc7b7aed36f | Cobb angle (observable entity)                   |      34.521 |         nan | unmapped_loinc;missing_ucum_unit |
| 5d024f1a-e04d-8b23-6e57-1785d7b54654 | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| d6304711-60a7-5106-e946-f834756566df | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| d6304711-60a7-5106-f214-cde1c65aeef1 | Cobb angle (observable entity)                   |      28.586 |         nan | unmapped_loinc;missing_ucum_unit |
| d6304711-60a7-5106-0959-047f87522898 | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 9cd1b714-695d-3f99-58e5-8f71c4a9e5dd | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 9cd1b714-695d-3f99-1b4f-add6af5d6fd9 | Cobb angle (observable entity)                   |      53.696 |         nan | unmapped_loinc;missing_ucum_unit |
| 9cd1b714-695d-3f99-33d2-20a2a7ea5dba | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| b7148988-3dc8-5381-8954-f124591d1afc | Position of body and posture (observable entity) |       4     |         nan | unmapped_loinc;missing_ucum_unit |
| b7148988-3dc8-5381-ec1b-cee57c263528 | Cobb angle (observable entity)                   |      14.752 |         nan | unmapped_loinc;missing_ucum_unit |
| b7148988-3dc8-5381-65f8-9c8f40096d24 | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
| be87cc28-f739-d792-08c8-afc9f0d1bdfa | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| be87cc28-f739-d792-aa34-2eb831b4e36e | Cobb angle (observable entity)                   |      46.84  |         nan | unmapped_loinc;missing_ucum_unit |
| be87cc28-f739-d792-f9e6-a2ccbc1f4cac | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 81c1b8e5-7398-8090-6675-3e570d3700c8 | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| 81c1b8e5-7398-8090-57c2-32193d79d48b | Cobb angle (observable entity)                   |      43.314 |         nan | unmapped_loinc;missing_ucum_unit |
| 81c1b8e5-7398-8090-ed3e-f96c0daf4e05 | Risser sign (finding)                            |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| 89d954f2-456d-1843-cb0b-d1a6a57e8374 | Position of body and posture (observable entity) |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 89d954f2-456d-1843-45b9-f73832022736 | Cobb angle (observable entity)                   |      64.165 |         nan | unmapped_loinc;missing_ucum_unit |
| 89d954f2-456d-1843-cb2c-27712cf4b412 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| 54049432-9ab8-54c3-e85e-5d35238106bf | Position of body and posture (observable entity) |       7     |         nan | unmapped_loinc;missing_ucum_unit |
| 54049432-9ab8-54c3-cf68-49a1f1e64603 | Cobb angle (observable entity)                   |      33.765 |         nan | unmapped_loinc;missing_ucum_unit |
| 54049432-9ab8-54c3-5b51-aa3605e820d1 | Risser sign (finding)                            |       5     |         nan | unmapped_loinc;missing_ucum_unit |
| b1e72825-e368-72ed-300f-39b9e5afa52e | Position of body and posture (observable entity) |       2     |         nan | unmapped_loinc;missing_ucum_unit |
| b1e72825-e368-72ed-4430-3f1649e89de0 | Cobb angle (observable entity)                   |      36.682 |         nan | unmapped_loinc;missing_ucum_unit |
| b1e72825-e368-72ed-3154-6ac9a0d6a4eb | Risser sign (finding)                            |       3     |         nan | unmapped_loinc;missing_ucum_unit |
