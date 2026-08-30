# W4 public robustness protocol

This public deposit contains the susceptibility-modelling robustness component only. Surveillance/deployment-estimate analyses are outside scope and are not included.

Primary model: logistic regression F2 with realistic transferred target-NAV panels.

Robustness:
- five evaluation seeds are summarized from complete patient-grouped cross-validation;
- backup group-shift analysis holds out infection_origin_code 1 and 2 separately;
- every test patient is removed from training;
- target-NAV panel donors are restricted to the training-side origin and exclude test patients;
- training uses 5 transferred masks per labelled training row and held-out evaluation uses 20 masks per row, with probabilities averaged before metrics.

Temporal validation was deferred in the reported analysis.
