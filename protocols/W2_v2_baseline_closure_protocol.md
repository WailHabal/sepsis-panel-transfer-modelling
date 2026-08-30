# W2-v2 Baseline Closure — Canonical v2

## Purpose
Formally redo/close W2 on the corrected canonical v2 dataset using the definitive
`patient_id` grouping.

## Target scope
Core:
- SXT
- CIP
- GEN
- CTX
- CLI
- CAZ
- TZP

Secondary:
- LVX

Exploratory:
- MEM

These tiers preserve the previously locked feasibility decision.

## Endpoint
Recorded susceptible (S) versus recorded non-susceptible (I or R).

This is operational wording because the source AST interpretation
standard/version is not documented.

## Models

### B0
Training-fold organism-specific empirical non-susceptibility rate.
If an organism has fewer than 5 labelled training records, fall back to the
global training prevalence.

### LR-F1
Clinical/microbiology context only:
- age
- sex
- culture site
- infection origin
- department
- Gram
- organism
- sample
- qSOFA

### LR-F2
F1 plus all non-target AST states (S/I/R/NAV).

W2-v2 intentionally uses the *original observed panel* here, because this is
the baseline stage. It is not the final clinical virtual-antibiogram estimate.
The structured-missingness/panel-transfer correction is handled in W4 and the
definitive Final Analysis A.

## Exclusions
- target AST from predictors
- all MIC fields
- resistance_type_raw
- exit outcome
- exact dates
- patient/record identifiers
- process_group_pseudo
- unresolved AMX field

## qSOFA
Values outside conventional 0-3 are set to missing for modelling only, then
imputed within the training fold. Canonical values are not altered.

## Evaluation
For every target:
- StratifiedGroupKFold
- grouped by `patient_id`
- 5 folds
- seeds 13, 29, 55, 87, 101
- all five folds used for each seed
- every eligible record receives one out-of-fold prediction per model per seed

Metrics:
- AUROC
- AUPRC
- Brier score
- log loss

## Pass criteria
- 404 rows / 341 patient IDs
- all 225 target-seed-fold splits complete (9 targets x 5 seeds x 5 folds)
- zero patient overlap in every fold
- complete OOF predictions for every target/model/seed
- independently recomputed OOF metrics match saved metrics
- no forbidden features enter F1/F2
