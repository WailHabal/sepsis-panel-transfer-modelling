# Aggregate reference outputs

`reference/` contains aggregate susceptibility-modelling reference results. No governed analytic dataset, patient-/isolate-level records, or per-record predictions are included. `reproduced/` is the local output directory for reruns and should remain excluded from version control.

## Population and table interpretation

- **T1** describes source records and coded categories from the 404-row analytic source. Antibiotic-label counts pertain to the 390 bacterial-record population. Clinical meanings are supplied only where confirmed by the hospital; `sa` and `se` denote aerobic and anaerobic blood-culture bottles. T1 omits individual coded-category rows with fewer than five records; the overall totals are unchanged.
- **T2** summarises the organism-frequency baseline, context-only logistic regression, and the primary transferred-panel model across seven susceptibility targets.
- **T3** summarises seed stability and infection-origin robustness.
- **S1** reports organism-specific model performance only where the configured exploratory reporting gate is met: at least 20 labelled observations and at least five in each outcome class. This is a model-performance table, *not* a cumulative antibiogram, and does not supersede organism-agent susceptibility reporting guidance.
- **S2–S3** contain aggregate endpoint-sensitivity and target-feasibility summaries.
- The **W3** tables contain aggregate logistic-regression versus CatBoost comparisons.

The narrower public S1 omits non-reportable strata without modifying model training, the original underlying evaluation, or the headline model-performance results.

After reproducing outputs with the governed source data, run `python src/compare_to_reference.py --reproduced outputs/reproduced --reference outputs/reference`. That check compares tables within tolerance; it does not establish independent clinical validation.

The virtual-antibiogram / model-completed surveillance table T4 is intentionally outside this deposit.
