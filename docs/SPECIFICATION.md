# BDArgentumAI Open Reference Models v1.0.0: Specification Overview

- **Steward:** BDArgentumAI (`https://bdargentumai.com/standards/`)
- **Status:** Public v1.0.0 open standards package
- **License:** Apache 2.0 for schemas, tools, and fixtures; CC BY 4.0 for specifications and documentation

## 1. What this repository defines

`HOR v1.0.0` defines a portable human-oversight receipt. It is an `in-toto Statement v1` predicate (`https://bdargentumai.com/standards/hor/v1.0.0`) that correlates with OpenTelemetry `trace_id` and `span_id` and records the trigger, reviewer authority, evidence reviewed, decision, statutory clock, and WORM chain metadata.

`ODC v1.0.0` defines a machine-readable regulated operations desk contract: intake channels, deterministic pre-checks, non-negotiable human decision boundaries, statutory clocks, 14-day shadow-mode graduation gates, kill-switch and permission-change governance, and OPA / OSCAL / OpenTelemetry hooks.

The normative texts are [`../specs/HOR-v1.0.0.md`](../specs/HOR-v1.0.0.md) and [`../specs/ODC-v1.0.0.md`](../specs/ODC-v1.0.0.md).

## 2. Open-core boundary

This public repository includes:

- All 4 JSON Schemas
- The HOR and ODC specifications
- The validator CLI
- 5 illustrative reference desk contracts in `catalog/reference-desks-5.json` and `catalog/reference-desks-5.yaml`
- A starter crosswalk subset of 8 rows across those 5 reference domains
- A starter conformance pack of 5 evaluation fixtures, one per category
- 1 starter MyMES synthetic Medicaid governance fixture

The 5 reference desks are illustrative contracts demonstrating the `ODC v1.0.0` schema. Full sector desk libraries, complete regulatory crosswalks, full boundary-trap and MyMES evaluation suites, and working implementations are licensed commercially by BDArgentumAI and are not included here.

## 3. Illustrative reference desks

| Desk ID | Sector |
|---|---|
| `healthcare/prior-authorization` | Healthcare |
| `commercial-insurance/acord-submission-prep` | Commercial Insurance |
| `aviation/sms-readiness` | Aviation |
| `logistics/customs-prep` | Logistics |
| `sales-revenue-ops/outbound-sequences` | Sales and Revenue Operations |

## 4. Starter crosswalks and evals

Starter crosswalk rows keep the primary-sourced statute, clock, deterministic pre-check, human boundary, required HOR fields, OSCAL controls, and OPA reference. Their `mapped_desk_ids` point only at the illustrative reference desk for that domain.

The starter eval pack includes one fixture from each category: missing-artifact halt, statutory-clock escalation, anti-rubber-stamp trap, silent permission-change trap, and 14-day shadow-mode graduation gate. Trap fixtures are expected to fail HOR validation.

The starter MyMES fixture shows how `HOR v1.0.0` applies to a synthetic CMS-0057-F 72-hour expedited prior authorization escalation. No state Medicaid agency runs MyMES in production today.

## 5. Validation

```bash
python3 tools/validate_model.py --all
python3 -m unittest discover -s tests -v
```
