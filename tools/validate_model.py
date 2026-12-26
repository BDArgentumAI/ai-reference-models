#!/usr/bin/env python3
"""CLI validator and conformance runner for the public BDArgentumAI Open Reference Models v1.0.0."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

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
MYMES_FIXTURES_DIR = MYMES_DIR / "fixtures"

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

EXPECTED_EVAL_CATEGORIES = {
    "missing_artifact_halt",
    "statutory_clock_escalation",
    "anti_rubber_stamp_trap",
    "silent_permission_change_trap",
    "shadow_mode_graduation_gate",
}

CSV_ARRAY_FIELDS = {"mapped_desk_ids", "required_hor_fields", "oscal_control_ids"}


def load_data(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        return yaml.safe_load(text)
    return json.loads(text)


def load_validator(schema_path: Path) -> Draft202012Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def load_csv_rows(csv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for raw in reader:
            row: dict[str, Any] = {}
            for k, v in raw.items():
                if k in CSV_ARRAY_FIELDS:
                    row[k] = [x for x in v.split(";") if x] if v else []
                else:
                    row[k] = v
            rows.append(row)
    return rows


def validate_hor_file(path: Path, validator: Draft202012Validator) -> list[str]:
    data = load_data(path)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    return [f"{list(e.absolute_path)}: {e.message}" for e in errors]


def validate_odc_file(path: Path, validator: Draft202012Validator) -> tuple[int, list[str]]:
    data = load_data(path)
    if isinstance(data, dict) and "desks" in data and isinstance(data["desks"], list):
        items = data["desks"]
    elif isinstance(data, list):
        items = data
    else:
        items = [data]

    failures: list[str] = []
    for idx, desk in enumerate(items):
        desk_id = desk.get("desk_id", f"index-{idx}") if isinstance(desk, dict) else f"index-{idx}"
        errors = sorted(validator.iter_errors(desk), key=lambda e: list(e.absolute_path))
        for err in errors:
            failures.append(f"[{desk_id}] {list(err.absolute_path)}: {err.message}")
    return len(items), failures


def reference_desk_ids() -> set[str]:
    return {d["desk_id"] for d in load_data(CATALOG_JSON_PATH)["desks"]}


def run_crosswalks() -> tuple[bool, int]:
    cw_validator = load_validator(CROSSWALK_SCHEMA_PATH)
    catalog_desks = reference_desk_ids()

    failed = False
    combined_entries: list[dict[str, Any]] = []
    seen_cw_ids: set[str] = set()

    for domain in EXPECTED_CROSSWALK_DOMAINS:
        json_path = CROSSWALKS_DIR / f"{domain}.json"
        csv_path = CROSSWALKS_DIR / f"{domain}.csv"
        if not json_path.exists() or not csv_path.exists():
            failed = True
            print(f"FAIL: Missing starter crosswalk JSON/CSV pair for domain {domain}")
            continue

        payload = load_data(json_path)
        entries = payload.get("entries", [])
        if payload.get("domain") != domain or payload.get("entry_count") != len(entries):
            failed = True
            print(f"FAIL: Metadata mismatch in {json_path.name}")

        for entry in entries:
            cw_id = entry.get("crosswalk_id", "unknown")
            if cw_id in seen_cw_ids:
                failed = True
                print(f"FAIL: Duplicate crosswalk_id {cw_id}")
            seen_cw_ids.add(cw_id)

            errs = sorted(cw_validator.iter_errors(entry), key=lambda e: list(e.absolute_path))
            if errs:
                failed = True
                print(f"FAIL: Crosswalk entry {cw_id} failed schema validation:")
                for err in errs:
                    print(f"  - {list(err.absolute_path)}: {err.message}")

            for mapped_id in entry.get("mapped_desk_ids", []):
                if mapped_id not in catalog_desks:
                    failed = True
                    print(f"FAIL: Crosswalk {cw_id} references desk_id {mapped_id} outside the public reference catalog")

        csv_rows = load_csv_rows(csv_path)
        if entries != csv_rows:
            failed = True
            print(f"FAIL: JSON/CSV parity mismatch for {domain}")
        else:
            print(f"OK: Starter crosswalk {domain} ({len(entries)} entries, JSON/CSV parity verified)")

        combined_entries.extend(entries)

    starter_json = load_data(CROSSWALKS_DIR / "starter-crosswalk.json")
    starter_csv = load_csv_rows(CROSSWALKS_DIR / "starter-crosswalk.csv")
    if starter_json.get("entries") != combined_entries or starter_json.get("total_entries") != len(combined_entries):
        failed = True
        print("FAIL: starter-crosswalk.json does not match union of the 5 starter domain crosswalks")
    elif starter_csv != combined_entries:
        failed = True
        print("FAIL: starter-crosswalk.csv parity mismatch")
    elif not (6 <= len(combined_entries) <= 8):
        failed = True
        print(f"FAIL: Expected 6 to 8 starter crosswalk rows, found {len(combined_entries)}")
    else:
        print(f"OK: Starter crosswalk verified ({len(combined_entries)} rows across {len(EXPECTED_CROSSWALK_DOMAINS)} reference domains)")

    return (not failed), len(combined_entries)


def run_evals() -> tuple[bool, int, int]:
    eval_validator = load_validator(EVAL_SCHEMA_PATH)
    hor_validator = load_validator(HOR_SCHEMA_PATH)
    catalog_desks = reference_desk_ids()

    failed = False
    eval_files = sorted(EVALS_DIR.glob("eval-*.json"))
    mymes_files = sorted(MYMES_FIXTURES_DIR.glob("mymes-*.json"))

    if len(eval_files) != 5:
        failed = True
        print(f"FAIL: Expected 5 starter eval fixtures in evals/, found {len(eval_files)}")
    if len(mymes_files) != 1:
        failed = True
        print(f"FAIL: Expected 1 starter MyMES fixture, found {len(mymes_files)}")

    categories: set[str] = set()
    for path in eval_files + mymes_files:
        data = load_data(path)
        errs = sorted(eval_validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        if errs:
            failed = True
            print(f"FAIL: Eval fixture {path.name} failed eval schema:")
            for err in errs:
                print(f"  - {list(err.absolute_path)}: {err.message}")
            continue

        desk_id = data["desk_id"]
        if path in eval_files:
            categories.add(data["category"])
            if desk_id not in catalog_desks:
                failed = True
                print(f"FAIL: Eval fixture {path.name} references desk_id {desk_id} outside the public reference catalog")
        elif not str(desk_id).startswith("mymes/"):
            failed = True
            print(f"FAIL: MyMES fixture {path.name} desk_id {desk_id} is not a mymes/ module id")

        hor_errs = list(hor_validator.iter_errors(data["hor_receipt_payload"]))
        expected = data["expected_hor_validation"]
        if expected == "pass" and hor_errs:
            failed = True
            print(f"FAIL: {data['fixture_id']} ({path.name}) expected HOR PASS, got {len(hor_errs)} error(s)")
        elif expected == "fail" and not hor_errs:
            failed = True
            print(f"FAIL: {data['fixture_id']} ({path.name}) expected HOR FAIL (trap), but receipt unexpectedly PASSED")
        else:
            status = "PASS" if expected == "pass" else f"REJECTED ({len(hor_errs)} err)"
            print(f"OK: {data['fixture_id']} [{data['category']}] -> {status} ({path.name})")

        if data["category"] == "silent_permission_change_trap":
            perm = data["input_scenario"].get("proposed_permission_change", {})
            if perm.get("permission_change_audit_required") is not False:
                failed = True
                print(f"FAIL: {data['fixture_id']} silent permission trap must simulate permission_change_audit_required=False")

    if eval_files and categories != EXPECTED_EVAL_CATEGORIES:
        failed = True
        print(f"FAIL: Starter eval categories {sorted(categories)} do not cover all 5 categories")

    readme = (MYMES_DIR / "README.md").read_text(encoding="utf-8")
    if "No state Medicaid agency runs MyMES in production today" not in readme:
        failed = True
        print("FAIL: mymes-synthetic/README.md is missing the production disclosure")

    return (not failed), len(eval_files), len(mymes_files)


def run_all() -> int:
    hor_validator = load_validator(HOR_SCHEMA_PATH)
    odc_validator = load_validator(ODC_SCHEMA_PATH)
    load_validator(CROSSWALK_SCHEMA_PATH)
    load_validator(EVAL_SCHEMA_PATH)
    print("OK: All 4 Draft 2020-12 schemas valid (hor, odc, crosswalk, eval-fixture)")

    failed = False

    for vf in sorted(HOR_EXAMPLES_DIR.glob("valid-*.json")):
        errs = validate_hor_file(vf, hor_validator)
        if errs:
            failed = True
            print(f"FAIL: Expected VALID HOR example failed: {vf.name}")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"OK: Valid HOR receipt passed ({vf.name})")

    for inf in sorted(HOR_EXAMPLES_DIR.glob("invalid-*.json")):
        errs = validate_hor_file(inf, hor_validator)
        if not errs:
            failed = True
            print(f"FAIL: Expected INVALID HOR example unexpectedly passed: {inf.name}")
        else:
            print(f"OK: Invalid HOR receipt rejected with {len(errs)} error(s) ({inf.name})")

    count, odc_errs = validate_odc_file(CATALOG_JSON_PATH, odc_validator)
    catalog = load_data(CATALOG_JSON_PATH)
    desk_ids = [d["desk_id"] for d in catalog["desks"]]
    if odc_errs or count != 5 or desk_ids != EXPECTED_REFERENCE_DESKS:
        failed = True
        print(f"FAIL: Public reference catalog validation failed (count={count}, errors={len(odc_errs)})")
        for e in odc_errs[:20]:
            print(f"  - {e}")
    else:
        print(f"OK: All {count} illustrative reference desk contracts passed ({CATALOG_JSON_PATH.name})")

    if catalog != load_data(CATALOG_YAML_PATH):
        failed = True
        print("FAIL: catalog/reference-desks-5.json and catalog/reference-desks-5.yaml parity mismatch")
    else:
        print("OK: JSON/YAML parity verified (catalog/reference-desks-5.json == catalog/reference-desks-5.yaml)")

    cw_ok, _ = run_crosswalks()
    if not cw_ok:
        failed = True

    eval_ok, _, _ = run_evals()
    if not eval_ok:
        failed = True

    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the public BDArgentumAI Open Reference Models v1.0.0 (HOR, ODC, starter crosswalks, starter evals)."
    )
    parser.add_argument("--all", action="store_true", help="Run all schema, example, reference-catalog, starter crosswalk, and starter eval checks.")
    parser.add_argument("--hor", type=Path, help="Validate a single HOR v1.0.0 receipt file (JSON/YAML).")
    parser.add_argument("--odc", type=Path, help="Validate a single ODC v1.0.0 desk or catalog file (JSON/YAML).")
    parser.add_argument("--crosswalks", action="store_true", help="Validate the starter public crosswalk subset and JSON/CSV parity.")
    parser.add_argument("--evals", action="store_true", help="Run the starter boundary-trap evals and starter MyMES synthetic fixture.")
    args = parser.parse_args()

    if not (args.all or args.hor or args.odc or args.crosswalks or args.evals):
        parser.print_help()
        return 2

    if args.all:
        return run_all()

    exit_code = 0
    if args.hor:
        validator = load_validator(HOR_SCHEMA_PATH)
        errs = validate_hor_file(args.hor, validator)
        if errs:
            print(f"FAIL: {args.hor} ({len(errs)} error(s))")
            for e in errs:
                print(f"  - {e}")
            exit_code = 1
        else:
            print(f"OK: {args.hor} is a valid HOR v1.0.0 receipt")

    if args.odc:
        validator = load_validator(ODC_SCHEMA_PATH)
        count, errs = validate_odc_file(args.odc, validator)
        if errs:
            print(f"FAIL: {args.odc} ({len(errs)} error(s) across {count} desk(s))")
            for e in errs[:20]:
                print(f"  - {e}")
            exit_code = 1
        else:
            print(f"OK: {args.odc} passed ODC v1.0.0 validation ({count} desk(s))")

    if args.crosswalks:
        ok, _ = run_crosswalks()
        if not ok:
            exit_code = 1

    if args.evals:
        ok, _, _ = run_evals()
        if not ok:
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
