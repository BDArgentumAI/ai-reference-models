# Changelog

All notable changes to the public BDArgentumAI Open Reference Models are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-26

### Added
- **`HOR v1.0.0`:** JSON Schema Draft 2020-12 at `schemas/hor-v1.0.0.schema.json`, normative specification at `specs/HOR-v1.0.0.md`, and five synthetic receipt fixtures under `examples/hor/`.
- **`ODC v1.0.0`:** JSON Schema Draft 2020-12 at `schemas/odc-v1.0.0.schema.json` and normative specification at `specs/ODC-v1.0.0.md`.
- **Illustrative reference desks:** 5 validated `ODC v1.0.0` reference contracts across 5 regulated sectors in `catalog/reference-desks-5.json` and `catalog/reference-desks-5.yaml`. These are illustrative only. Full sector desk libraries are licensed commercially by BDArgentumAI.
- **Starter crosswalk subset:** `schemas/crosswalk-v1.0.0.schema.json` plus 8 primary-sourced starter rows across the 5 reference domains, in JSON and CSV, with `crosswalks/starter-crosswalk.json` and `crosswalks/starter-crosswalk.csv`.
- **Starter conformance pack:** `schemas/eval-fixture-v1.0.0.schema.json`, 5 synthetic evaluation fixtures covering all 5 boundary-trap categories, and 1 starter MyMES synthetic Medicaid governance fixture. No state Medicaid agency runs MyMES in production today.
- **Validation and governance:** `tools/validate_model.py`, `tests/test_validation.py`, `CITATION.cff`, `GOVERNANCE.md`, `SECURITY.md`, `LICENSE`, `LICENSE-CODE` (Apache 2.0), and `LICENSE-DOCS` (CC BY 4.0).

### Open-core boundary
- This public release contains the schemas, specifications, validator, 5 illustrative reference desks, starter crosswalks, and starter evals.
- The full commercial desk library, complete crosswalks, and full evaluation suites are licensed commercially by BDArgentumAI and are not part of this repository.
