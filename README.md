# Sepsis panel-transfer susceptibility modelling

## Scope

This repository contains the **susceptibility modelling component only**: feature definitions, leakage rules, the masked-random/original-observed-panel baseline, the realistic panel-transfer procedure, model fitting/evaluation code, robustness code, and aggregate performance tables.

It does **not** contain data preprocessing, patient-linkage code, the canonical-data build, surveillance/virtual-antibiogram analyses, or any patient-level data.

The modelling question is whether susceptibility inference under realistically transferred incomplete AST panels gives materially different performance from the optimistic masked-random/original-observed-panel condition.

## Data

No dataset is included. No dataset checksum or provenance manifest is included. The analytic dataset is governed separately. See `data/README.md` and `data/schema.json` for the expected input structure.

## Reported execution environment

- Python 3.11.7
- Windows 10, AMD64
- NumPy 1.26.4
- pandas 3.0.2
- scikit-learn 1.8.0
- SciPy 1.10.1
- CatBoost 1.2.10
- CPU: Intel64 Family 6 Model 183 Stepping 1
- logical CPU count: 28
- RAM: approximately 31.82 GB
- GPU present: NVIDIA GeForce RTX 4070 Ti SUPER (the deposited susceptibility pipeline does not require a GPU)

CatBoost results can vary slightly across platform/library builds, which is why exact versions are pinned.

## Install

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the full modelling comparison

Linux/macOS:

```bash
bash run_modelling.sh /path/to/analytic_dataset.csv
```

Windows:

```bat
run_modelling.bat <PATH_TO_ANALYTIC_DATASET.csv>
```

Or directly:

```bash
python src/run_modelling.py --data /path/to/analytic_dataset.csv --config config/modelling_config.json --out outputs/reproduced
```

The data path is supplied once on the command line; **no absolute path is embedded in the code**.

The full run performs:
1. W2 B0/LR-F1/masked-random F2 baselines;
2. patient-grouped 5-fold evaluation across seeds 13, 29, 55, 87 and 101;
3. realistic panel-transfer augmentation/evaluation (5 training masks; 20 test masks);
4. logistic-regression primary analysis and CatBoost model-family sensitivity;
5. locked R-versus-S endpoint sensitivity;
6. leave-one-infection-origin-code-out robustness;
7. aggregate T1-T3 and S1-S3 generation.

The pipeline intentionally **does not write record-level predictions**.

After a full run in the reported environment, compare the regenerated aggregate tables with the deposited reference tables:

```bash
python src/compare_to_reference.py --reproduced outputs/reproduced --reference outputs/reference
```

Exact-version runs are expected to reproduce the aggregate tables within the numerical tolerances defined by that checker.

## Repository structure

- `config/` — feature sets, leakage rules, targets, masking protocol, seeds/hyperparameters.
- `src/` — modelling/evaluation code and stage entry points.
- `protocols/` — written modelling protocols and model-selection memo.
- `outputs/reference/` — aggregate tables from the reported analysis.
- `outputs/reproduced/` — local regenerated outputs; ignored by Git.
- `data/` — schema documentation only; no data.

## Interpretation

The primary endpoint is **recorded S versus recorded I+R**. Because the source interpretation standard/version is not established by this code deposit, the software does not reinterpret AST under a current external breakpoint standard.

The masked-random/original-observed-panel F2 condition is an optimistic upper bound. The realistic panel-transfer condition is the primary incomplete-panel evaluation.

## Licensing

Code: MIT (`LICENSE`). Documentation and deposited aggregate tables: intended CC BY 4.0 (`LICENSE-DOCUMENTATION`). **Institutional code-ownership/licensing confirmation remains a release prerequisite.**

## Citation / release status

`CITATION.cff` is prepared as a draft. Before release, complete the full author list, ORCIDs/affiliations, repository URL, and Zenodo concept DOI. Cite the **concept DOI** in the manuscript.

See `RELEASE_CHECKLIST.md` for items that intentionally remain open until the project team resolves them.
