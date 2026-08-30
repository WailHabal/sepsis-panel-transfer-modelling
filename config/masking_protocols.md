# Masking protocols

## P1 — masked-random / original-observed-panel upper bound

For a target antibiotic, evaluation is restricted to records with an observed target AST label (S/I/R). The target AST itself is removed before feature construction. F1 uses context only. F2 uses context plus the *other* observed AST states exactly as recorded. The target AST, all MIC fields, and target-derived variables are excluded.

This condition is the optimistic baseline referred to in the project as **masked-random / original-observed-panel** evaluation. It asks whether a known target can be reconstructed while leaving the remainder of that record's originally observed panel intact. It is not treated as the primary proxy for genuinely untested cells.

## P2 — realistic transferred target-NAV panel

For each target-known recipient record, impose an empirical testing-panel pattern from a training-side donor record for which the target antibiotic is NAV. The donor determines which *other* AST fields are allowed to remain visible. A donor can hide a recipient's known non-target AST value but can never fabricate a value that was NAV in the recipient.

Donor matching hierarchy:
1. same `organism_code` if at least 3 eligible target-NAV donors exist;
2. otherwise same `gram_code` if at least 5 donors exist;
3. otherwise the global eligible target-NAV donor pool.

Donors must exclude held-out test patients.

Repeated masks:
- training augmentation: 5 masks per labelled training record;
- held-out evaluation: 20 masks per labelled test record;
- probabilities are averaged over the 20 masks before metrics are calculated.

The donor selection uses panel availability only and never the hidden target outcome.

## Comparison

The public pipeline reports the difference between P1 and P2 and the performance of the panel-aware LR model trained and evaluated under P2. This is the modelling comparison supported by the deposit.
