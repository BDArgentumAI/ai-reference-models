# Governance & Maintenance Policy

This document describes how **BDArgentumAI** maintains, versions, and updates the BDArgentumAI Open Reference Models (`HOR` and `ODC`).

## 1. Stewardship

The BDArgentumAI Open Reference Models are stewarded by **BDArgentumAI** (`https://bdargentumai.com/standards/`). All specifications, schemas, and catalogs in this repository are published under open licenses (`Apache-2.0` for code, schemas, and data artifacts; `CC-BY-4.0` for specifications and prose) so enterprises, auditors, and vendors can implement and cite them without royalty barriers.

## 2. RFC-Lite Change Process

Proposed changes to normative schemas or specifications follow a lightweight three-stage process:

1. **Proposal:** Open a written proposal describing the regulatory driver, operational gap, exact JSON Schema diff, and backward-compatibility impact.
2. **Review & Test:** Every proposed schema change MUST include at least one valid synthetic fixture and one invalid synthetic fixture demonstrating the new constraint, and MUST pass `python3 tools/validate_model.py --all` and `python3 -m unittest discover -s tests -v`.
3. **Release:** Accepted changes are merged to `main`, tagged with a Semantic Version, recorded in `CHANGELOG.md`, and archived with a versioned DOI upon public release.

## 3. Semantic Versioning & Backward-Compatibility Rules

This project adheres strictly to Semantic Versioning 2.0.0 (`MAJOR.MINOR.PATCH`):

- **PATCH (`1.0.x`):** Typographical fixes, clarifications in normative prose that do not alter validation behavior, additional examples, or catalog metadata corrections that remain 100% valid against the existing schema.
- **MINOR (`1.x.0`):** Backward-compatible schema additions (new optional fields, new enum values where consumers ignore unknown extensions, new desks added to the catalog, or new sector crosswalks). Existing valid `1.0.0` receipts and desk contracts MUST continue to validate without modification.
- **MAJOR (`x.0.0`):** Breaking schema changes (removing or renaming required properties, tightening existing constraints in a way that invalidates previously valid receipts, or changing the `in-toto` predicate URI version). Major versions receive a new schema filename (for example, `schemas/hor-v2.0.0.schema.json`) and a new `predicateType` URI; previous major schema files remain frozen and available for historical audit verification.

## 4. Quarterly Regulatory Update Cadence

BDArgentumAI reviews all normative references, statutory clocks, and interoperability mappings on a **quarterly cadence** (Q1, Q2, Q3, Q4) and publishes out-of-band minor or patch updates when major statutory milestones take effect (such as CMS-0057-F API deadlines, FAA 14 CFR Part 5 SMS milestones, or CEN-CENELEC JTC 21 WG4 harmonized EU AI Act standards publication).

When an official harmonized standard supersedes or refines an aspect of `HOR` or `ODC`, BDArgentumAI publishes an alignment mapping rather than silently mutating released schema versions.

## 5. Security & Vulnerability Disclosure

If you identify a security weakness in the reference schemas, validator CLI, or signing/hash-chain guidance (for example, a schema bypass that allows an empty anti-rubber-stamp receipt to pass validation, or a parser vulnerability in `tools/validate_model.py`), report it privately to:

- **Email:** `hello@bdargentumai.com`
- **Subject line:** `[Security Disclosure] BDArgentumAI Open Reference Models`

Please include reproduction steps and any relevant sample JSON/YAML payload. BDArgentumAI acknowledges security reports within two business days and coordinates fixes prior to public disclosure.
