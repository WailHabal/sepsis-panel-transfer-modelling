"""Synthetic-data checks of susceptibility-modelling evaluation safeguards.

These tests use no clinical records and do not establish numerical reproduction.
Run from repository root: python -m unittest discover -s tests -v
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from common import F1, load_analytic_data, make_masks, metric_dict  # noqa: E402
from pipeline import run_primary  # noqa: E402


def synthetic_analytic_data(n_patients: int = 24) -> pd.DataFrame:
    """Generate paired labelled/unlabelled rows, including repeated patient groups."""
    rows = []
    all_agents = ("sxt", "cip", "gen", "ctx", "cli", "caz", "tzp", "lvx", "mem")
    for i in range(n_patients):
        for repeat in (0, 1):
            row = {
                "record_id": f"syn_{i:03d}_{repeat}",
                "patient_id": f"synthetic_group_{i:03d}",
                "qsofa_raw": 4 if i == 0 else i % 4,
                "age": 20 + (i % 45),
                "sex_code": "f" if i % 2 else "m",
                "culture_site_code": 1 + i % 2,
                "infection_origin_code": 1 + i % 2,
                "department_code": "a" if i % 2 else "b",
                "gram_code": "-" if i % 2 else "+",
                "organism_code": ("eco", "kpn", "sho")[i % 3],
                "sample_code": "sa" if i % 2 else "se",
                "antibacterial_model_scope_flag": 1,
            }
            row.update({f"ast_{drug}": "NAV" for drug in all_agents})
            # One target-labelled and one target-unobserved record per group.
            row["ast_sxt"] = ("S", "I", "R")[i % 3] if repeat == 0 else "NAV"
            # Other AST statuses deliberately vary independently of the target.
            row["ast_ctx"] = "R" if i % 2 else "S"
            row["ast_gen"] = "I" if i % 4 == 0 else "NAV"
            row["ast_cip"] = "S" if i % 5 == 0 else "NAV"
            rows.append(row)
    d = pd.DataFrame(rows)
    d["qsofa_clean"] = d["qsofa_raw"].where(d["qsofa_raw"].between(0, 3), np.nan)
    return d


class ModellingInvariantTests(unittest.TestCase):
    def test_feature_whitelist_excludes_identifiers_target_and_mics(self):
        blocked = json.loads((ROOT / "config" / "leakage_rules.json").read_text())["global_blocked_predictors"]
        self.assertFalse(set(F1) & set(blocked))
        self.assertFalse(any(c.startswith("mic_") or c.startswith("ast_") for c in F1))
        agents = ["sxt", "cip", "gen", "ctx", "cli", "caz", "tzp", "lvx", "mem"]
        for agent in agents:
            f2 = F1 + [f"ast_{a}" for a in agents if a != agent]
            self.assertNotIn(f"ast_{agent}", f2)
            self.assertFalse(set(f2) & set(blocked))

    def test_data_loader_ast_domains_and_qsofa_rule(self):
        src = synthetic_analytic_data()
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "synthetic.csv"
            src.drop(columns=["qsofa_clean"]).to_csv(p, index=False)
            loaded = load_analytic_data(p)
            self.assertEqual(len(loaded), 48)
            self.assertTrue(pd.isna(loaded.iloc[0]["qsofa_clean"]))
            self.assertEqual(loaded.iloc[2]["qsofa_clean"], 1)
            src.loc[0, "ast_sxt"] = "UNEXPECTED"
            src.drop(columns=["qsofa_clean"]).to_csv(p, index=False)
            with self.assertRaisesRegex(ValueError, "Unexpected AST states"):
                load_analytic_data(p)

    def test_mask_transfer_keeps_recipient_values_only(self):
        rec = pd.DataFrame([{"record_id": "one", "patient_id": "p1", "organism_code": "eco", "gram_code": "-",
                             "ast_ctx": "R", "ast_cip": "I", "y": 1}])
        donor = pd.DataFrame([{"patient_id": "p2", "organism_code": "eco", "gram_code": "-",
                               "ast_ctx": "S", "ast_cip": "NAV"}])
        cfg = {"masking": {"same_organism_min_donors": 1, "same_gram_min_donors": 1}}
        masked, diagnostic = make_masks(rec, donor, ["ast_ctx", "ast_cip"], 3, np.random.default_rng(13), cfg)
        self.assertEqual(masked["ast_ctx"].tolist(), ["R"] * 3)
        self.assertEqual(masked["ast_cip"].tolist(), ["NAV"] * 3)
        self.assertTrue((diagnostic["retained_other_ast"] == 1).all())
        self.assertTrue((diagnostic["match_level"] == "organism").all())

    def test_patient_group_split_keeps_repeated_records_together(self):
        d = synthetic_analytic_data()
        y = (d["patient_id"].str[-3:].astype(int) % 2).to_numpy()
        cv = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=13)
        for train, heldout in cv.split(d, y, groups=d.patient_id):
            self.assertFalse(set(d.iloc[train].patient_id) & set(d.iloc[heldout].patient_id))

    def test_small_end_to_end_primary_evaluation_keeps_predictions_in_memory(self):
        d = synthetic_analytic_data()
        cfg = json.loads((ROOT / "config" / "modelling_config.json").read_text())
        cfg = copy.deepcopy(cfg)
        cfg["core_targets"] = ["SXT"]
        cfg["cv"].update(seeds=[13], n_splits=2)
        cfg["masking"].update(train_masks_per_row=1, test_masks_per_row=2)
        cfg["bootstrap"].update(replicates=12, seed=42)
        # No file output and no CatBoost needed for this diagnostic smoke test.
        result = run_primary(d, cfg, include_catboost=False)
        expected = {"B0", "LR_F1", "LR_F2_masked_random_upper_bound", "LR_F2_panel_primary"}
        self.assertEqual(set(result["seed_metrics"].model), expected)
        self.assertEqual(len(result["splits"]), 2)
        self.assertTrue((result["splits"].patient_overlap == 0).all())
        self.assertTrue((result["splits"].donor_test_patient_overlap == 0).all())
        self.assertTrue((result["mean_predictions"].repetitions == 1).all())
        for _, g in result["mean_predictions"].groupby("model"):
            self.assertEqual(len(g), 24)
            self.assertTrue(g.record_id.is_unique)
            self.assertTrue(((g.p >= 0) & (g.p <= 1)).all())
        self.assertEqual(set(result["panel_info"].target), {"SXT"})


if __name__ == "__main__":
    unittest.main()
