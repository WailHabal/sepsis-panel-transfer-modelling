# Final Analysis A — Patient-Safe Cross-Sectional Evaluation

Canonical v2 is the only input. `patient_id` is the definitive grouping variable.

Primary endpoint: recorded susceptible (S) versus recorded non-susceptible (I or R).

Seven core targets are retained irrespective of earlier diagnostic performance:
SXT, CIP, GEN, CTX, CLI, CAZ, TZP.

For each target, use StratifiedGroupKFold with 5 folds, repeated for split seeds
13, 29, 55, 87 and 101. All folds are used. Therefore every eligible record
receives one out-of-fold prediction per seed, and no patient may cross train/test.

Primary virtual-antibiogram model:
- logistic regression, F2, panel-transferred training/evaluation.

Comparators:
- B0 empirical organism antibiogram fitted on training only;
- LR-F1 context only;
- LR-F2 using original observed panel, explicitly labelled optimistic upper bound;
- CatBoost-F1 sensitivity;
- CatBoost-F2 panel sensitivity.

F1 uses age, sex, culture site, infection origin, department, Gram, organism,
sample and qSOFA. qSOFA values outside conventional 0-3 are set to missing for
modelling only and imputed from the training fold. Canonical data are not altered.

F2 adds all non-target AST states. Target AST, all MIC fields, resistance_type,
exit_way, dates, identifiers and process grouping are excluded.

Panel-transfer donors must be target-NAV rows from non-test patient IDs.
Matching hierarchy: same organism if >=3 donors, else same Gram if >=5, else global.
A donor mask can hide an observed recipient AST but can never fabricate an AST value.

Final uncertainty uses patient-cluster bootstrap (1000 replicates) on the mean
of each record's five out-of-fold probabilities.

Temporal validation and MIC analyses remain deferred.
