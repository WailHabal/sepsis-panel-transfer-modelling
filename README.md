# Sepsis susceptibility modelling under incomplete AST panels

## About this repository

This repository contains the **susceptibility-modelling and panel-transfer evaluation component** of the study:

*Incomplete susceptibility data can resolve empirical coverage questions in suspected sepsis* (manuscript in preparation).

The study uses routine microbiology records from Hospital Central do Lubango Dr António Agostinho Neto, Angola, to examine what can be inferred about empirical antibiotic coverage when antimicrobial susceptibility testing (AST) is incomplete. The wider study also evaluates finite-cohort coverage bounds, coverage criteria, additional-result requirements, joint measurement planning and the offline EUMBO application.

**Scope of this repository:** software, specifications and aggregate reference outputs for the seven-target susceptibility-modelling analysis. It is **not** a complete reproduction archive for every analysis in the manuscript. For a component-by-component explanation, see [`MANUSCRIPT_OUTPUT_MAP.md`](MANUSCRIPT_OUTPUT_MAP.md).

The associated study research package is identified in the manuscript by the Zenodo DOI [`10.5281/zenodo.22863180`](https://doi.org/10.5281/zenodo.22863180). A reserved DOI may not resolve until its Zenodo record is published.

## Modelling question and methods

The modelling analysis evaluates whether non-target susceptibility results contain useful information for predicting a target isolate's recorded AST category, and how measured performance changes when available non-target results follow realistic laboratory panel patterns.

Seven antimicrobial targets are included: co-trimoxazole (SXT), ciprofloxacin (CIP), gentamicin (GEN), cefotaxime (CTX), clindamycin (CLI), ceftazidime (CAZ) and piperacillin–tazobactam (TZP).

- **Primary outcome:** recorded non-susceptibility (I or R) versus susceptibility (S). The R-versus-S sensitivity excludes I labels for the target.
- **Predictors:** an organism-frequency baseline, a clinical/laboratory context feature set, and a context-plus-non-target-AST feature set. The target AST result and prohibited identifier/outcome-derived fields are excluded from predictors.
- **Validation:** patient-grouped five-fold evaluation using seeds 13, 29, 55, 87 and 101.
- **Panel comparison:** the original-available-panel condition retains each recipient's other recorded AST results while withholding the target outcome for evaluation. The transferred-panel condition uses donor testing patterns to determine which of the recipient's non-target results remain visible (five training masks and 20 test masks per record).
- **Models:** penalised logistic regression as the primary estimator and CatBoost as the model-family comparator; sensitivity and infection-origin holdout analyses are also included.

Some historical scripts and output columns refer to the first condition as `masked-random`. This name **does not mean that non-target results were randomly removed**. The original-panel condition is a potentially optimistic comparator, not a mathematically guaranteed upper bound on predictive performance.

## Repository contents

| Path | Purpose |
|---|---|
| `config/` | Targets, feature sets, grouped evaluation, mask settings and leakage rules |
| `src/` | Model fitting, evaluation, robustness analysis and reference-table comparison |
| `protocols/` | Detailed modelling protocols and model-selection documentation |
| `outputs/reference/` | Aggregate reference results (T1–T3, S1–S3 and modelling comparison summaries) |
| `outputs/reproduced/` | Locally regenerated outputs; excluded from version control |
| `data/README.md`, `data/schema.json` | Expected governed input format; no clinical records |
| `run_modelling.sh`, `run_modelling.bat` | Command-line entry points |
| `Zenodo_release/` | Copies of the study's Zenodo upload materials (EUMBO HTML and modelling archive); see its README |

The reference tables use identifiers inherited from the modelling work package; **they are not the numbering scheme of the final manuscript's Supplementary Tables**. The manuscript-to-repository mapping describes the relationship.

The `Zenodo_release/` files are retained as an archive of materials uploaded separately to the Zenodo draft. Updating GitHub does not automatically modify the Zenodo record.

## Data access and governance

**No patient-level clinical data or individual predictions are distributed.** The underlying analytic CSV is held separately under institutional controls. Its absence prevents independent regeneration of numerical results from this repository alone.

The public release must not include raw or canonical hospital datasets, patient-linkage information, individual/out-of-fold predictions, or model-completed patient-level estimates. Access to governed data is subject to institutional approval.

## Environment and installation

The reported modelling environment used Python 3.11.7, scikit-learn 1.8.0 and CatBoost 1.2.10. The other pinned dependencies are recorded in [`requirements.txt`](requirements.txt). Model fitting uses CPU and does not require GPU acceleration.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For Windows, activate the environment with `.venv\Scripts\activate` instead.

## Reproducing the modelling outputs

With authorised access to the expected analytic CSV:

```bash
bash run_modelling.sh /path/to/analytic_dataset.csv
```

On Windows:

```bat
run_modelling.bat C:\path\to\analytic_dataset.csv
```

Or run the Python entry point directly:

```bash
python src/run_modelling.py --data /path/to/analytic_dataset.csv --config config/modelling_config.json --out outputs/reproduced
```

Compare regenerated aggregate tables against the archived references:

```bash
python src/compare_to_reference.py --reproduced outputs/reproduced --reference outputs/reference
```

A static integrity check or execution on synthetic data does **not** establish exact numerical reproduction using the governed clinical dataset. That comparison must be carried out separately in the controlled environment.

The aggregate organism-level reporting rules are specified in `config/modelling_config.json` (at least 20 observations and at least five examples per outcome class). The deposited S1 reference table contains the reportable organism–target combinations under these criteria.

## Interpretation and limitations

These models assess information recoverable from existing laboratory results under different observation patterns. They are **not validated for individual antibiotic treatment selection** and do not replace organism-specific antibiograms or clinical judgement. Apparent discrimination under the original observed panels may not generalise to the limited panels available in routine workflows.

The count-matched panel comparison and the EUMBO coverage-planning analyses are separate research components. `Zenodo_release/` includes the standalone EUMBO application, but the modelling scripts in `src/` do not reproduce the full coverage-bound, joint-allocation or count-matched analyses reported elsewhere in the manuscript.

## Citation and licensing

Software citation information is provided in [`CITATION.cff`](CITATION.cff). The corresponding study record is associated with DOI `10.5281/zenodo.22863180`.

The modelling software is distributed under the MIT licence (`LICENSE`). `LICENSE-DOCUMENTATION` sets out the proposed CC BY 4.0 terms for documentation and aggregate tables; these terms remain subject to confirmation of the relevant rights and permissions before public release.
