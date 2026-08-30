# Expected analytic input schema

**No patient-level data are included in this repository.** The analytic dataset is governed separately from the modelling-code deposit.

The modelling entry point accepts a CSV supplied by the authorised user:

```bash
bash run_modelling.sh /path/to/analytic_dataset.csv
```

The input must contain the 80 columns listed in `schema.json`. The pipeline validates the required modelling columns and categorical AST domains before fitting.

Important fields used by the modelling code:
- `patient_id`: grouping variable; no patient may cross train/test within a split; never a predictor.
- context predictors: `age`, `sex_code`, `culture_site_code`, `infection_origin_code`, `department_code`, `gram_code`, `organism_code`, `sample_code`, `qsofa_raw`.
- AST predictors/targets: `ast_*`, encoded as S/I/R/NAV.
- `antibacterial_model_scope_flag`: restricts the antibacterial modelling population.

Excluded from predictors include identifiers, exact dates, outcome-derived fields, resistance summaries, all MIC fields, and the target AST itself. See `../config/leakage_rules.json`.

The repository intentionally contains **no dataset file, no dataset checksum, and no provenance manifest**. Data availability is a separate governance matter.


## Column list

| column                            | pandas_dtype_in_reported_file   | permitted_values_or_role                                                         |
|:----------------------------------|:--------------------------------|:---------------------------------------------------------------------------------|
| record_id                         | object                          | pseudonymous identifier; required for grouping/aggregation but never a predictor |
| source_row                        | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
| patient_id                        | object                          | pseudonymous identifier; required for grouping/aggregation but never a predictor |
| patient_record_id                 | object                          | pseudonymous identifier; required for grouping/aggregation but never a predictor |
| patient_linkage_basis             | object                          | see governed analytic-data codebook; not all fields are used as predictors       |
| patient_n_records                 | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
| process_group_pseudo              | object                          | see governed analytic-data codebook; not all fields are used as predictors       |
| process_recorded                  | int64                           | 0 | 1                                                                            |
| admission_date                    | object                          | metadata/QC field; excluded from modelling predictors                            |
| admission_year                    | int64                           | metadata/QC field; excluded from modelling predictors                            |
| admission_precision               | object                          | metadata/QC field; excluded from modelling predictors                            |
| admission_qc                      | object                          | metadata/QC field; excluded from modelling predictors                            |
| culture_date                      | object                          | metadata/QC field; excluded from modelling predictors                            |
| culture_year                      | float64                         | metadata/QC field; excluded from modelling predictors                            |
| culture_precision                 | object                          | metadata/QC field; excluded from modelling predictors                            |
| culture_qc                        | object                          | metadata/QC field; excluded from modelling predictors                            |
| exit_date                         | object                          | metadata/QC field; excluded from modelling predictors                            |
| exit_year                         | int64                           | metadata/QC field; excluded from modelling predictors                            |
| exit_precision                    | object                          | metadata/QC field; excluded from modelling predictors                            |
| exit_qc                           | object                          | metadata/QC field; excluded from modelling predictors                            |
| age                               | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
| sex_code                          | object                          | m | f | nd                                                                       |
| culture_site_code                 | int64                           | coded category; use values as supplied in the governed analytic file             |
| infection_origin_code             | int64                           | coded integer category                                                           |
| department_code                   | object                          | coded category; use values as supplied in the governed analytic file             |
| gram_code                         | object                          | - | + | f                                                                        |
| organism_code                     | object                          | coded category; use values as supplied in the governed analytic file             |
| sample_code                       | object                          | coded category; use values as supplied in the governed analytic file             |
| diagnosis_code                    | int64                           | coded category; use values as supplied in the governed analytic file             |
| resistance_type_raw               | object                          | see governed analytic-data codebook; not all fields are used as predictors       |
| exit_way_code                     | int64                           | coded category; use values as supplied in the governed analytic file             |
| qsofa_raw                         | int64                           | integer source values; modelling maps values outside 0-3 to missing              |
| ast_amk                           | object                          | S | I | R | NAV                                                                  |
| ast_amp                           | object                          | S | I | R | NAV                                                                  |
| ast_sam                           | object                          | S | I | R | NAV                                                                  |
| ast_ctx                           | object                          | S | I | R | NAV                                                                  |
| ast_caz                           | object                          | S | I | R | NAV                                                                  |
| ast_cip                           | object                          | S | I | R | NAV                                                                  |
| ast_cli                           | object                          | S | I | R | NAV                                                                  |
| ast_ery                           | object                          | S | I | R | NAV                                                                  |
| ast_gen                           | object                          | S | I | R | NAV                                                                  |
| ast_lvx                           | object                          | S | I | R | NAV                                                                  |
| ast_lnz                           | object                          | S | I | R | NAV                                                                  |
| ast_mem                           | object                          | S | I | R | NAV                                                                  |
| ast_tzp                           | object                          | S | I | R | NAV                                                                  |
| ast_qda                           | object                          | S | I | R | NAV                                                                  |
| ast_sxt                           | object                          | S | I | R | NAV                                                                  |
| ast_tgc                           | object                          | S | I | R | NAV                                                                  |
| ast_van                           | object                          | S | I | R | NAV                                                                  |
| mic_amp_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_caz_raw                       | int64                           | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_ctx_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_cli_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_ery_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_gen_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_amk_raw                       | int64                           | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_cip_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_lvx_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_sxt_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_tzp_raw                       | int64                           | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_sam_raw                       | int64                           | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_mem_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_van_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_qda_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_lnz_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| mic_tgc_raw                       | float64                         | numeric/raw; excluded from deposited modelling pipeline                          |
| amx_raw_unresolved                | object                          | see governed analytic-data codebook; not all fields are used as predictors       |
| n_ast_known                       | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
| n_ast_nav                         | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
| has_any_ast_result                | int64                           | 0 | 1                                                                            |
| qc_qsofa_out_of_range             | int64                           | 0 | 1                                                                            |
| qc_admission_after_exit           | int64                           | 0 | 1                                                                            |
| qc_culture_before_admission       | int64                           | 0 | 1                                                                            |
| qc_culture_after_exit             | int64                           | 0 | 1                                                                            |
| qc_any_date_issue                 | int64                           | metadata/QC field; excluded from modelling predictors                            |
| antibacterial_model_scope_flag    | int64                           | 0 | 1                                                                            |
| resistance_type_model_use_allowed | int64                           | 0 | 1                                                                            |
| mic_model_use_allowed             | int64                           | numeric/raw; excluded from deposited modelling pipeline                          |
| duplicate_content_group           | float64                         | see governed analytic-data codebook; not all fields are used as predictors       |
| duplicate_content_group_size      | int64                           | see governed analytic-data codebook; not all fields are used as predictors       |
