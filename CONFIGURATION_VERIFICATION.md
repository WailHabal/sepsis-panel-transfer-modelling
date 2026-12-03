# Modelling configuration verification

The configuration corresponds to the panel-transfer modelling component of *Incomplete susceptibility data can resolve empirical coverage questions in suspected sepsis*.

## What is locked

- **Input contract:** the documented schema contains 17 categorical AST fields; model feature sets exclude the target AST and all MICs.
- **Targets:** SXT, CIP, GEN, CTX, CLI, CAZ and TZP (core); LVX and MEM only in the extended baseline feasibility suite.
- **Endpoint:** recorded S versus recorded I+R. The R-versus-S sensitivity excludes target I rows.
- **Context variables:** age, recorded sex, culture site, infection origin, department, Gram, organism, sample code and cleaned qSOFA (source values outside 0–3 set missing).
- **Validation:** patient-grouped, five folds across seeds 13, 29, 55, 87 and 101.
- **Transferred panels:** 5 train masks and 20 test masks per record; same-organism donor minimum 3, otherwise same-Gram minimum 5, otherwise global eligible donors. Donor outcomes do not supply recipient labels.
- **Models:** penalised logistic regression (`liblinear`, maximum 2000 iterations; effective scikit-learn defaults L2 penalty and C=1) and the fixed CatBoost comparator (300 trees, depth 4, learning rate 0.05, L2 leaf regulation 5).
- **Baseline/uncertainty:** organism-frequency baseline requires >=5 training records per organism; grouped bootstrap uses 1000 resamples, seed 20260826.
- **Reporting:** organism-level S1 outputs use >=20 evaluated records and >=5 cases in each outcome class.

## Verification commands

From the repository root with the modelling dependencies installed:

```bash
python tools/check_config_contract.py
python -m unittest discover -s tests -v
python tools/check_public_tables.py
```

`check_config_contract.py` checks the configuration, the public schema and effective feature/model defaults. It does **not** read the governed hospital dataset or reproduce the clinical results. Full numerical reproduction requires an authorised local run and comparison against the reference outputs.

## Deliberate terminology distinction

The historical source/result identifier `masked_random_upper_bound` is retained so archived runs remain traceable. Its scientific meaning is *original available non-target panel reference evaluation*. The available panel is not randomly deleted and its AUROC is not a mathematically proven upper bound.

The updated manuscript's *count-matched random-agent comparator* is not included in the original modelling-only repository. Do not claim it is reproduced by the P1-versus-P2 scripts until the corresponding independently verified code and outputs have been added to the wider study archive.

## Configuration implementation note

`config/modelling_config.json` is read by the executable pipeline. `config/feature_sets.json`, `config/leakage_rules.json`, and `config/masking_protocols.md` also serve as explicit documentation of the locked feature and leakage contract. The contract checker verifies that the executable F1 predictors and effective logistic-regression regularisation match the recorded specification. No estimator hyperparameters, trained weights or aggregate reference results were altered by this update.

## Remaining input-contract check before final release

The repository's `src/common.py` data loader currently requires the nine target/baseline AST fields used by the model, while the documented full schema contains 17 AST fields. The source pipeline constructs the non-target panel from whatever `ast_*` columns are present. A governed input file missing one of the other eight AST columns could therefore change the model feature set silently. The checker in this update validates **the documented schema**, not the columns in an unavailable governed CSV. Enforce the exact 17-column input contract in the loader, with accompanying synthetic-data tests, before claiming full schema-locked reproduction.
