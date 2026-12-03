"""Executable checks for the modelling configuration contract (no clinical data)."""
from __future__ import annotations
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("sepsis_contract", ROOT / "tools/check_config_contract.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class ConfigurationContractTests(unittest.TestCase):
    def test_contract_matches_source_and_manuscript(self):
        problems = module.validate()
        self.assertEqual([], problems, "\n".join(problems))

    def test_contract_catches_modified_core_targets(self):
        config = module.read("config/modelling_config.json")
        self.assertEqual(config["core_targets"], module.EXPECTED_CORE)
        self.assertEqual(len(module.EXPECTED_AST_CODES), 17)


if __name__ == "__main__":
    unittest.main()
