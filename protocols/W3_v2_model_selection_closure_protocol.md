# W3-v2 Model-Selection Closure — Canonical v2

## Purpose
Formally close W3 on the corrected canonical v2 evidence without launching
another training programme.

The candidate family remains CatBoost and the reference family remains
logistic regression.

## Inputs
- W2-v2 baseline closure outputs.
- Final Analysis A patient-safe canonical-v2 outputs.

## Core targets
SXT, CIP, GEN, CTX, CLI, CAZ, TZP.

## Continuity check
For B0 and LR-F1, W2-v2 and Final Analysis A used the same canonical v2,
patient_id grouping, seeds and 5-fold grouped CV.

The W3 closure therefore requires the complete seed-level B0 and LR-F1 metrics
for all seven core targets to reproduce exactly between W2-v2 and Final Analysis A.

## Candidate comparison

### F1
- LR_F1
- CatBoost_F1_sensitivity

### Realistic-panel F2
- LR_F2_panel_primary
- CatBoost_F2_panel_sensitivity

The realistic-panel F2 comparison is the main model-family comparison because
the original observed AST panel was shown to be optimistic under structured
testing missingness.

## Metrics
For every target x seed comparison:
- AUROC
- AUPRC
- Brier score
- log loss

Positive AUROC/AUPRC delta means CatBoost performs better.
Negative Brier/log-loss delta means CatBoost performs better.

## Model-selection principle
W3 asks whether the single candidate model family materially improves over the
transparent baseline family.

No additional tuning or post-hoc model search is permitted here.

If CatBoost does not show a consistent overall advantage under realistic-panel
evaluation, logistic regression remains the primary modelling family and
CatBoost is retained only as a sensitivity analysis.

## Expected final decision
Logistic regression primary; CatBoost sensitivity.

This decision is based on canonical-v2 patient-safe evidence, not on the earlier
provisional-identity development runs.
