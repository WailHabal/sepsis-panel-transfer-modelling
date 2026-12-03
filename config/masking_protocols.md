# Susceptibility-panel evaluation protocols

This document describes the executed procedures in the modelling-only repository. The historical labels `masked_random` and `LR_F2_masked_random_upper_bound` are retained in code and reference-table identifiers for traceability; **they do not denote a formally established upper bound on AUROC**.

## P1 — Original available non-target panel (historical `masked_random` label)

For each antimicrobial target, evaluation uses records whose target AST category was observed (S, I or R). The target AST field itself is excluded from all predictors, as are all MIC and outcome-derived fields. Context-only modelling uses the nine F1 predictors. F2 modelling includes those context features and the *other* available categorical AST results exactly as observed, including explicit `NAV` for tests not recorded.

**The original-panel condition does not randomly delete the non-target AST results.** It is a potentially optimistic reference evaluation because it retains the available panel of each target-known record. It is not an estimate of performance on genuinely untested target results, nor a mathematical upper bound.

## P2 — Transferred panel from target-unobserved donors

For each record with an observed target AST, a testing-availability pattern is transferred from a donor whose target AST is `NAV` and whose patient group is outside the held-out evaluation group. Donor results do **not** become recipient susceptibility values. A non-target result is visible only when (a) the donor had an observed test for that agent and (b) the recipient already had an observed result for that same agent. Other non-target entries are set to `NAV`.

The donor hierarchy is:

1. Same organism (`organism_code`) if at least **3** target-`NAV` donors are available.
2. Otherwise same Gram category (`gram_code`) if at least **5** are available.
3. Otherwise use the eligible global donor pool.

Patient groups are kept intact across training and held-out partitions. Donor choice is based on availability and organism/Gram matching, **not** on the hidden target result. Within each evaluation, the procedure creates **5 masks per labelled training record** and **20 masks per labelled held-out record**. The 20 held-out probabilities are averaged by record before calculating performance metrics.

## Interpretation and scope

P1 and P2 use the same target definitions, patient-grouped folds, and evaluation seeds. Their performance difference reflects a change in information availability under the implemented transfer rule and need not have the same direction for every target.

The updated manuscript additionally includes a **count-matched random-agent panel comparator**. That analysis is **not implemented by the supplied modelling repository snapshot**; its methods and outputs belong in the wider study materials. Do not describe the P1–P2 comparison alone as isolating the composition effect at matched information quantity.

See `config/modelling_config.json` for seeds, masks, estimator settings and bootstrap parameters; see `config/feature_sets.json` and `config/leakage_rules.json` for predictors and exclusions. The configuration files document the procedure, while the executed logic is implemented in `src/`.
