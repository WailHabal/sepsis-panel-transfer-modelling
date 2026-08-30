# Final Analysis B v1.1 — Locked-Split R versus S Sensitivity

This corrects the earlier R-vs-S sensitivity so that the comparison isolates
the endpoint definition rather than changing the evaluation realization.

## Locked design

For each target/seed:
1. Reconstruct the exact Final Analysis A S/I/R population.
2. Reconstruct the exact same 5-fold StratifiedGroupKFold partition using the
   primary endpoint (S=0, I/R=1), seed and patient_id.
3. Construct the exact same target-NAV donor pool as Final Analysis A.
4. Generate panel masks on the complete S/I/R train/test fold using the exact
   same random seeds as Final Analysis A.
5. Only then exclude target-I rows from training and evaluation.
6. Recode the remaining endpoint as S=0, R=1.

Thus:
- S/R records remain in their original primary-analysis folds.
- Panel donor draws/mask streams for those records are inherited from the
  primary analysis.
- The only substantive modelling change is removal of target-I observations.

CTX and CLI contain zero target-I rows. Their v1.1 sensitivity predictions and
metrics must therefore reproduce Final Analysis A exactly. The script hard-stops
if this invariance check fails.

No CatBoost rerun is required; model-family sensitivity is already complete.
