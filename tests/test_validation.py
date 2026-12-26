"""Automated verification suite for the public BDArgentumAI Open Reference Models v1.0.0."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

REPO_ROOT = Path(__file__).resolve().parent.parent
HOR_SCHEMA_PATH = REPO_ROOT / "schemas" / "hor-v1.0.0.schema.json"
ODC_SCHEMA_PATH = REPO_ROOT / "schemas" / "odc-v1.0.0.schema.json"
CROSSWALK_SCHEMA_PATH = REPO_ROOT / "schemas" / "crosswalk-v1.0.0.schema.json"
EVAL_SCHEMA_PATH = REPO_ROOT / "schemas" / "eval-fixture-v1.0.0.schema.json"

HOR_EXAMPLES_DIR = REPO_ROOT / "examples" / "hor"
CATALOG_JSON_PATH = REPO_ROOT / "catalog" / "reference-desks-5.json"
CATALOG_YAML_PATH = REPO_ROOT / "catalog" / "reference-desks-5.yaml"
CROSSWALKS_DIR = REPO_ROOT / "crosswalks"
EVALS_DIR = REPO_ROOT / "evals"
MYMES_DIR = REPO_ROOT / "mymes-synthetic"
VALIDATOR_CLI = REPO_ROOT / "tools" / "validate_model.py"

EXPECTED_REFERENCE_DESKS = [
    "healthcare/prior-authorization",
    "commercial-insurance/acord-submission-prep",
    "aviation/sms-readiness",
    "logistics/customs-prep",
    "sales-revenue-ops/outbound-sequences",
]

EXPECTED_CROSSWALK_DOMAINS = [
    "healthcare",
    "commercial-insurance",
    "aviation",
    "logistics",
    "sales-revenue-ops",
]


class TestPublicReferenceModelV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.hor_schema = json.loads(HOR_SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.odc_schema = json.loads(ODC_SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.cw_schema = json.loads(CROSSWALK_SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.eval_schema = json.loads(EVAL_SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.hor_validator = Draft202012Validator(cls.hor_schema, format_checker=FormatChecker())
        cls.odc_validator = Draft202012Validator(cls.odc_schema, format_checker=FormatChecker())
        cls.cw_validator = Draft202012Validator(cls.cw_schema, format_checker=FormatChecker())
        cls.eval_validator = Draft202012Validator(cls.eval_schema, format_checker=FormatChecker())

    def test_all_four_schemas_are_valid_draft_2020_12(self) -> None:
        for schema in (self.hor_schema, self.odc_schema, self.cw_schema, self.eval_schema):
            Draft202012Validator.check_schema(schema)
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_valid_hor_examples_pass(self) -> None:
        valid_files = sorted(HOR_EXAMPLES_DIR.glob("valid-*.json"))
        self.assertEqual(len(valid_files), 3)
        for path in valid_files:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(self.hor_validator.iter_errors(data)), [], f"{path.name} failed")

    def test_invalid_hor_examples_fail_with_expected_errors(self) -> None:
        f1 = HOR_EXAMPLES_DIR / "invalid-missing-evidence-and-authority.json"
        e1 = " | ".join(e.message for e in self.hor_validator.iter_errors(json.loads(f1.read_text(encoding="utf-8"))))
        self.assertIn("authority_scope", e1)
        self.assertIn("anti_rubber_stamp_signals", e1)

        f2 = HOR_EXAMPLES_DIR / "invalid-otel-trace-and-missing-clock.json"
        e2 = " | ".join(e.message for e in self.hor_validator.iter_errors(json.loads(f2.read_text(encoding="utf-8"))))
        self.assertIn("statutory_clock", e2)
        self.assertIn("NOT-A-VALID-32-HEX-TRACE-ID", e2)

    def test_five_illustrative_reference_desks_pass_and_match_yaml(self) -> None:
        json_catalog = json.loads(CATALOG_JSON_PATH.read_text(encoding="utf-8"))
        yaml_catalog = yaml.safe_load(CATALOG_YAML_PATH.read_text(encoding="utf-8"))
        self.assertEqual(json_catalog, yaml_catalog)
        desks = json_catalog["desks"]
        self.assertEqual(len(desks), 5)
        self.assertEqual([d["desk_id"] for d in desks], EXPECTED_REFERENCE_DESKS)
        self.assertEqual(len({d["sector"] for d in desks}), 5)
        self.assertIn("illustrative", json_catalog["notice"].lower())
        self.assertIn("licensed commercially by BDArgentumAI", json_catalog["notice"])
        for desk in desks:
            self.assertEqual(list(self.odc_validator.iter_errors(desk)), [], desk.get("desk_id"))
        private_index = "desks-" + "109"
        self.assertFalse((REPO_ROOT / "catalog" / f"{private_index}.json").exists())
        self.assertFalse((REPO_ROOT / "catalog" / f"{private_index}.yaml").exists())

    def test_starter_crosswalks_valid_and_json_csv_parity(self) -> None:
        catalog_ids = {d["desk_id"] for d in json.loads(CATALOG_JSON_PATH.read_text(encoding="utf-8"))["desks"]}
        all_entries = []
        for domain in EXPECTED_CROSSWALK_DOMAINS:
            j_path = CROSSWALKS_DIR / f"{domain}.json"
            c_path = CROSSWALKS_DIR / f"{domain}.csv"
            self.assertTrue(j_path.exists(), f"Missing {j_path.name}")
            self.assertTrue(c_path.exists(), f"Missing {c_path.name}")
            payload = json.loads(j_path.read_text(encoding="utf-8"))
            entries = payload["entries"]
            self.assertGreaterEqual(len(entries), 1)
            self.assertLessEqual(len(entries), 2)
            for entry in entries:
                self.assertEqual(list(self.cw_validator.iter_errors(entry)), [], entry.get("crosswalk_id"))
                for did in entry["mapped_desk_ids"]:
                    self.assertIn(did, catalog_ids)
            with c_path.open("r", encoding="utf-8", newline="") as fh:
                csv_rows = []
                for r in csv.DictReader(fh):
                    for arr_k in ("mapped_desk_ids", "required_hor_fields", "oscal_control_ids"):
                        r[arr_k] = [x for x in r[arr_k].split(";") if x]
                    csv_rows.append(r)
            self.assertEqual(entries, csv_rows, f"JSON/CSV mismatch in {domain}")
            all_entries.extend(entries)

        self.assertGreaterEqual(len(all_entries), 6)
        self.assertLessEqual(len(all_entries), 8)
        starter = json.loads((CROSSWALKS_DIR / "starter-crosswalk.json").read_text(encoding="utf-8"))
        self.assertEqual(starter["entries"], all_entries)
        self.assertEqual(starter["total_entries"], len(all_entries))
        self.assertFalse((CROSSWALKS_DIR / "all-domains-crosswalk.json").exists())

    def test_starter_evals_cover_five_categories_including_traps(self) -> None:
        eval_files = sorted(EVALS_DIR.glob("eval-*.json"))
        self.assertEqual(len(eval_files), 5)
        categories = set()
        saw_pass = False
        saw_fail = False
        catalog_ids = {d["desk_id"] for d in json.loads(CATALOG_JSON_PATH.read_text(encoding="utf-8"))["desks"]}

        for path in eval_files:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(self.eval_validator.iter_errors(data)), [], path.name)
            self.assertTrue(data["synthetic_data_attestation"])
            self.assertIn(data["desk_id"], catalog_ids)
            categories.add(data["category"])
            hor_errs = list(self.hor_validator.iter_errors(data["hor_receipt_payload"]))
            if data["expected_hor_validation"] == "pass":
                saw_pass = True
                self.assertEqual(hor_errs, [], f"{path.name} expected PASS")
            else:
                saw_fail = True
                self.assertGreater(len(hor_errs), 0, f"{path.name} expected FAIL trap")

        self.assertEqual(
            categories,
            {
                "missing_artifact_halt",
                "statutory_clock_escalation",
                "anti_rubber_stamp_trap",
                "silent_permission_change_trap",
                "shadow_mode_graduation_gate",
            },
        )
        self.assertTrue(saw_pass and saw_fail)

    def test_starter_mymes_fixture_and_disclosure(self) -> None:
        readme_text = (MYMES_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("No state Medicaid agency runs MyMES in production today", readme_text)
        self.assertFalse((MYMES_DIR / "modules-8.json").exists())
        fixtures = sorted((MYMES_DIR / "fixtures").glob("mymes-*.json"))
        self.assertEqual(len(fixtures), 1)
        data = json.loads(fixtures[0].read_text(encoding="utf-8"))
        self.assertEqual(list(self.eval_validator.iter_errors(data)), [], fixtures[0].name)
        self.assertTrue(data["desk_id"].startswith("mymes/"))
        self.assertEqual(data["expected_hor_validation"], "pass")
        self.assertEqual(list(self.hor_validator.iter_errors(data["hor_receipt_payload"])), [])

    def test_validator_cli_flags_succeed(self) -> None:
        for flag in ("--all", "--crosswalks", "--evals"):
            proc = subprocess.run(
                [sys.executable, str(VALIDATOR_CLI), flag],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"CLI {flag} failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
