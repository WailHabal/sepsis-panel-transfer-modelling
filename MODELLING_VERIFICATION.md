# Modelling evaluation checks

This repository contains the susceptibility-modelling component of *Incomplete susceptibility data can resolve empirical coverage questions in suspected sepsis*.

## Evaluation contract

The modelling scripts use the recorded I+R versus S endpoint, patient-grouped evaluation partitions, an organism-frequency baseline, context-only logistic regression, context-plus-non-target-AST logistic regression, and a CatBoost comparison. Panel-transfer masks use observation patterns from an eligible donor pool outside the held-out patient groups; any retained susceptibility value remains the recipient's own recorded result, not a donor's value.

The script and reference-output identifiers that include `masked_random_upper_bound` are inherited from the archived modelling pipeline. The associated condition retains originally observed non-target AST values; it is **not** a mathematical upper bound on accuracy and is **not** a random deletion of those values.

## Test the implementation

From the repository root, in the configured Python environment:

```bash
python -m unittest discover -s tests -v
python tools/check_public_tables.py
python -m compileall -q src tools tests
```

The new `tests/test_modelling_invariants.py` uses synthetic records only. It checks the feature whitelist, exclusion of target results and MICs, source-domain validation, qSOFA cleaning, retention of recipient AST values during mask transfer, patient-grouped partitioning, and a small end-to-end evaluation without writing individual predictions to files. The smoke test runs logistic regression only; it is not a CatBoost benchmark.

## Scientific scope and remaining verification

These are *structural and synthetic-data tests*, not clinical-data validation. Numerical reproduction of the published aggregate tables requires the authorised 80-column analytic dataset, the corresponding dependency environment, and successful execution of the full workflow:

```bash
python src/run_modelling.py --data /path/to/governed_analytic.csv --config config/modelling_config.json --out outputs/reproduced
python src/compare_to_reference.py --reproduced outputs/reproduced --reference outputs/reference
```

The current modelling repository does **not** include the newer matched-visible-count comparator shown in the latest study manuscript. Its code and result provenance must be verified separately before the repository is described as reproducing that component. EUMBO, criterion/coverage-bound analysis, and joint measurement allocation belong to the wider study deposit, not this modelling-only repository.

No governed clinical data, identifiers, patient-level predictions or out-of-fold prediction files should be committed.
