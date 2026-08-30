# W1-v2 Closure — Canonical v2 Patient-Safe Smoke Test

Purpose: formally close W1 after canonical v2 and permanent patient linkage were locked.

This is not a new model-development exercise. It is a technical end-to-end smoke test.

Locked inputs:
- canonical v2 only;
- patient grouping variable = `patient_id`.

Target:
- SXT.

Endpoint:
- recorded S = 0;
- recorded I or R = 1.

Features:
- F1 clinical/microbiology context only:
  age, sex, culture site, infection origin, department, Gram, organism, sample, qSOFA.

qSOFA:
- values outside conventional 0–3 are set to missing for modelling only;
- canonical values remain unchanged.

Split:
- StratifiedGroupKFold;
- 5 folds;
- seed 13;
- fold 0 used for the W1 smoke test;
- no patient may occur in both training and test.

Model:
- logistic regression;
- training-fold preprocessing only;
- no target AST, MIC, identifiers, dates, resistance_type or exit outcome as predictors.

Outputs:
- split audit;
- predictions;
- performance metrics;
- manifest;
- verification report.

Pass criterion:
- canonical hash passes;
- no patient overlap;
- both classes present in train/test;
- predictions complete;
- metrics finite;
- output artifacts written successfully.
