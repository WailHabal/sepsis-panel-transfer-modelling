#!/usr/bin/env python3
"""Check that the documented Sepsis modelling configuration is internally consistent.

No clinical dataset is opened. This is a configuration and source-code contract check,
not numerical reproduction of the hospital analyses.
"""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_F1 = [
    "age", "sex_code", "culture_site_code", "infection_origin_code",
    "department_code", "gram_code", "organism_code", "sample_code", "qsofa_clean"
]
EXPECTED_CORE = ["SXT", "CIP", "GEN", "CTX", "CLI", "CAZ", "TZP"]
EXPECTED_BASELINES = EXPECTED_CORE + ["LVX", "MEM"]
EXPECTED_AST_CODES = {
    "AMK", "AMP", "SAM", "CTX", "CAZ", "CIP", "CLI", "ERY", "GEN",
    "LVX", "LNZ", "MEM", "TZP", "QDA", "SXT", "TGC", "VAN"
}


def read(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def validate() -> list[str]:
    problems: list[str] = []
    def check(ok, message):
        if not ok:
            problems.append(message)

    config = read("config/modelling_config.json")
    targets = read("config/targets.json")
    feature_sets = read("config/feature_sets.json")
    leakage = read("config/leakage_rules.json")
    schema = read("data/schema.json")
    schema_cols = [x["column"] for x in schema]
    schema_ast = {c.removeprefix("ast_").upper() for c in schema_cols if c.startswith("ast_")}
    check(len(schema_ast) == 17 and schema_ast == EXPECTED_AST_CODES, "The input schema must document exactly the 17 study AST columns")
    check(len(schema_cols) == len(set(schema_cols)), "Duplicate columns in data/schema.json")
    check(config["core_targets"] == EXPECTED_CORE == targets["core"], "The seven core targets must match their locked ordering")
    check(config["all_baseline_targets"] == EXPECTED_BASELINES, "Baseline target list differs from the nine-agent specification")
    check(targets["secondary"] == ["LVX"] and targets["exploratory"] == ["MEM"], "Secondary/exploratory target tiers differ")
    check(set(config["all_baseline_targets"]).issubset(EXPECTED_AST_CODES), "Target missing from the 17 study AST agents")
    check(feature_sets["F1_context_only"]["features"] == EXPECTED_F1, "F1 feature list differs from the locked context feature set")
    check(feature_sets["F2_context_plus_observed_AST"]["base"] == "F1_context_only", "F2 base must be F1")
    blocked = set(leakage["global_blocked_predictors"])
    check(not (set(EXPECTED_F1) & blocked), "Blocked predictors are present in F1")
    check(all(not x.startswith(("ast_", "mic_")) for x in EXPECTED_F1), "F1 must exclude AST and MIC predictors")
    check("patient_id" in blocked and "record_id" in blocked, "Identifiers must be blocked as predictors")
    check("target ast_* field" in leakage["per_target_forbidden"], "Target AST exclusion must be documented")
    check("all mic_* fields" in blocked, "MIC exclusion rule is missing")
    cv = config["cv"]
    check(cv["n_splits"] == 5 and cv["seeds"] == [13, 29, 55, 87, 101] and cv["use_all_folds"] is True,
          "Grouped CV folds, seeds, or fold usage differ from the manuscript")
    m = config["masking"]
    check(all(m.get(k) == val for k, val in {
          "train_masks_per_row": 5, "test_masks_per_row": 20,
          "same_organism_min_donors": 3, "same_gram_min_donors": 5}.items()),
          "Transferred-panel mask/donor settings differ from the manuscript")
    check(config["group_variable"] == "patient_id", "Group variable must be patient_id")
    check(config["endpoint"]["primary"] == "recorded S versus recorded I+R", "Primary endpoint differs")
    check(config["endpoint"]["sensitivity"] == "recorded R versus recorded S; target I excluded", "Sensitivity endpoint differs")
    lr = config["models"]["logistic_regression"]
    check(lr["solver"] == "liblinear" and lr["max_iter"] == 2000, "Logistic-regression solver/iteration settings differ")
    cat = config["models"]["catboost"]
    check(all(cat.get(k) == val for k, val in {
          "iterations": 300, "depth": 4, "learning_rate": .05, "l2_leaf_reg": 5.0,
          "loss_function": "Logloss", "allow_writing_files": False}.items()),
          "CatBoost model settings differ from the manuscript")
    check(config["B0"]["minimum_organism_training_n"] == 5, "Organism-frequency baseline minimum n differs")
    check(config["bootstrap"]["unit"] == "patient_id" and
          config["bootstrap"]["replicates"] == 1000 and config["bootstrap"]["seed"] == 20260826,
          "Patient bootstrap settings differ from the reported primary model analysis")
    check(config["robustness"]["held_out_codes"] == [1, 2] and
          config["robustness"]["seed"] == 13,
          "Infection-origin robustness settings differ")
    gate = config["stratified_reporting"]["organism"]
    check(gate["min_n"] == 20 and gate["min_class_n"] == 5,
          "The organism-level reporting criteria must agree with the cleaned S1 reference table")
    mask_text = (ROOT / "config/masking_protocols.md").read_text(encoding="utf-8")
    check("does not randomly delete" in mask_text.lower(), "P1 documentation must clarify the original-panel protocol")
    check("count-matched random-agent panel comparator" in mask_text.lower(),
          "Document that count-matched analysis is outside this repository snapshot")
    # Compare the executable feature list and LR effective defaults against the documentation.
    sys.path.insert(0, str(ROOT / "src"))
    try:
        from common import F1, make_lr
        check(F1 == EXPECTED_F1, "Executable F1 features diverge from feature_sets.json")
        model = make_lr(F1, 13, config).named_steps["model"]
        check(model.get_params()["C"] == 1.0 and (model.get_params()["penalty"] == "l2" or (model.get_params()["penalty"] == "deprecated" and model.get_params().get("l1_ratio") == 0.0)),
              "Effective LR C/penalty differ from reported L2 and C=1")
    except ImportError as exc:
        problems.append(f"Cannot check the executable model without installed dependencies: {exc}")
    return problems


def main() -> int:
    problems = validate()
    if problems:
        print("CONFIGURATION CONTRACT: FAIL")
        for issue in problems:
            print(" - " + issue)
        return 1
    print("CONFIGURATION CONTRACT: PASS")
    print("17 AST columns; 7 core targets; 9 baseline targets; 5 grouped seeds")
    print("5/20 panel masks; donor hierarchy 3/5; logistic regression L2/C=1 effective defaults")
    print("This is a static contract check, not hospital-data numerical reproduction.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
