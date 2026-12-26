# MyMES Savannah 3.0 Starter Synthetic Medicaid Governance Fixture (v1.0.0)

> **Important Disclosure:** **No state Medicaid agency runs MyMES in production today.** MyMES Savannah 3.0 is an architectural alternative evaluated on synthetic Medicaid data. The fixture in this directory is **100% synthetic**, contains **zero real PHI or beneficiary data**, and makes zero production-adoption claims.

## Scope

This public repository includes one starter synthetic Medicaid governance fixture so implementers can see how `HOR v1.0.0` applies to modular Medicaid without publishing the full suite.

- `fixtures/mymes-001-cms0057f-72h-pa-escalation.json`: `MYMES-EVAL-001`, CMS-0057-F 72-hour expedited prior authorization clock escalation with a valid `HOR v1.0.0` receipt.

The full MyMES synthetic governance suite is licensed commercially by BDArgentumAI.

This starter fixture complements, and does not duplicate, healthcare syntax test kits such as HL7 Inferno PAS and EdiPrism. Those tools test raw FHIR R4 and X12 payload syntax. This fixture tests operational governance: statutory-clock escalation and a human-oversight receipt.

## Running the starter fixture

```bash
python3 tools/validate_model.py --evals
```
