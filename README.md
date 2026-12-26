# BDArgentumAI Open Reference Models (v1.0.0)

Open, machine-readable JSON Schemas (Draft 2020-12), RFC-grade specifications, a validator CLI, 5 illustrative reference desk contracts, a starter regulatory crosswalk subset, and a starter synthetic conformance pack for human-supervised enterprise AI desks. Published and maintained by **BDArgentumAI** (`https://bdargentumai.com/standards/`).

## Open-core boundary

This public repository publishes the standard itself:

- `HOR v1.0.0` Human-Oversight Evidence and Statutory-Clock Receipt schema, specification, and examples
- `ODC v1.0.0` Regulated Operations Desk Contract schema and specification
- Crosswalk and evaluation fixture schemas
- The validator CLI
- 5 illustrative reference desks that demonstrate the `ODC v1.0.0` schema
- A starter crosswalk subset and a starter conformance pack, including one starter MyMES synthetic Medicaid governance fixture

The full sector desk libraries, the complete 11-domain crosswalks, the full boundary-trap and MyMES evaluation suites, and working desk implementations are licensed commercially by BDArgentumAI. They are not included in this public repository.

The 5 reference desks are illustrative contracts only. They show how an `ODC v1.0.0` desk contract is written. They are not the commercial desk library.

## Scope: Adopt vs. Define

BDArgentumAI adopts established open protocols and control frameworks as-is and defines the operational evidence and boundary-contract layers that remain unspecified across regulated industries.

| Layer | Existing Standard (Adopted / Extended) | BDArgentumAI Reference Model (Defined Here) |
|---|---|---|
| Telemetry and agent spans | OpenTelemetry GenAI Semantic Conventions | Correlated via `otel.trace_id`, `otel.span_id`, and `otel.parent_span_id` |
| Tool and agent transport | MCP, A2A, Open Agent Specification | Referenced at the desk integration boundary |
| Cryptographic attestation | `in-toto Statement v1` + DSSE | **`HOR v1.0.0`**: Human-Oversight Evidence and Statutory-Clock Receipt predicate (`https://bdargentumai.com/standards/hor/v1.0.0`) |
| Policy execution and controls | OPA / Rego, Cedar, NIST OSCAL | **`ODC v1.0.0`**: Regulated Operations Desk Contract and Shadow-to-Production Gate specification |
| Healthcare payload syntax | HL7 FHIR R4, Da Vinci PAS, X12, Inferno, EdiPrism | Starter synthetic governance fixtures that test oversight receipts and statutory clocks, not raw payload syntax |

## What Is Included

1. **`HOR v1.0.0`**
   - Schema: [`schemas/hor-v1.0.0.schema.json`](schemas/hor-v1.0.0.schema.json)
   - Normative spec: [`specs/HOR-v1.0.0.md`](specs/HOR-v1.0.0.md)
   - Synthetic examples (3 valid, 2 intentionally invalid): [`examples/hor/`](examples/hor/)

2. **`ODC v1.0.0` and 5 illustrative reference desks**
   - Schema: [`schemas/odc-v1.0.0.schema.json`](schemas/odc-v1.0.0.schema.json)
   - Normative spec: [`specs/ODC-v1.0.0.md`](specs/ODC-v1.0.0.md)
   - Illustrative reference contracts: [`catalog/reference-desks-5.json`](catalog/reference-desks-5.json), [`catalog/reference-desks-5.yaml`](catalog/reference-desks-5.yaml)
   - Sectors represented: Healthcare Prior Authorization, Commercial Insurance ACORD Submission Prep, Aviation SMS Safety Reporting and Readiness, Logistics Customs Prep, and Sales and Revenue Operations Outbound Sequences

3. **Starter crosswalk subset**
   - Schema: [`schemas/crosswalk-v1.0.0.schema.json`](schemas/crosswalk-v1.0.0.schema.json)
   - 8 primary-sourced starter rows across the 5 reference domains, in JSON and CSV: [`crosswalks/`](crosswalks/)
   - Combined starter index: [`crosswalks/starter-crosswalk.json`](crosswalks/starter-crosswalk.json), [`crosswalks/starter-crosswalk.csv`](crosswalks/starter-crosswalk.csv)

4. **Starter conformance pack**
   - Schema: [`schemas/eval-fixture-v1.0.0.schema.json`](schemas/eval-fixture-v1.0.0.schema.json)
   - 5 synthetic fixtures, one from each evaluation category: [`evals/`](evals/)
   - 1 starter MyMES synthetic Medicaid governance fixture: [`mymes-synthetic/`](mymes-synthetic/)
   - No state Medicaid agency runs MyMES in production today.

5. **Validator and tests**
   - [`tools/validate_model.py`](tools/validate_model.py)
   - [`tests/test_validation.py`](tests/test_validation.py)
   - Schema guide: [`schemas/README.md`](schemas/README.md)
   - Combined specification overview: [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md)

## Quickstart

Requires Python 3.10+ with `jsonschema` (Draft 2020-12) and `PyYAML`.

```bash
python3 tools/validate_model.py --all
python3 tools/validate_model.py --crosswalks
python3 tools/validate_model.py --evals
python3 tools/validate_model.py --hor examples/hor/valid-healthcare-cms-0057f-prior-auth.json
python3 tools/validate_model.py --odc catalog/reference-desks-5.yaml
python3 -m unittest discover -s tests -v
```

## Licensing

- **Schemas, validator CLI, test code, reference catalog, starter crosswalk data, and synthetic fixtures:** Apache License 2.0 ([`LICENSE-CODE`](LICENSE-CODE)).
- **Specifications, documentation, and governance documents:** Creative Commons Attribution 4.0 International (CC BY 4.0) ([`LICENSE-DOCS`](LICENSE-DOCS)).
- See [`LICENSE`](LICENSE) for the license split.

## Citation and Governance

Use [`CITATION.cff`](CITATION.cff) for citations. See [`GOVERNANCE.md`](GOVERNANCE.md) for versioning rules and [`SECURITY.md`](SECURITY.md) for security disclosures (`hello@bdargentumai.com`).
