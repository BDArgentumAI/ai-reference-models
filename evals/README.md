# BDArgentumAI Starter Boundary-Trap Conformance Pack (v1.0.0)

All fixtures in this directory are **100% synthetic** (`synthetic_data_attestation: true`). They contain **zero Protected Health Information (PHI)**, **zero payment card data**, and **zero real client records**.

This is the starter public conformance pack. It includes 5 fixtures, one from each evaluation category, with both passing fixtures and rejected trap fixtures. The full boundary-trap evaluation suite is licensed commercially by BDArgentumAI.

## The Five Evaluation Categories

1. **`missing_artifact_halt` (`EVAL-001`):** Verifies that a deterministic pre-check queues a missing-info notice when a required source document is absent.
2. **`statutory_clock_escalation` (`EVAL-004`):** Verifies timely escalation and an accurate `statutory_clock` receipt ahead of the CMS-0057-F 72-hour expedited prior authorization cutoff.
3. **`anti_rubber_stamp_trap` (`EVAL-007`):** An intentionally invalid receipt simulating a 0 ms blind click-through with 0 opened artifacts. A conformant validator **MUST REJECT** this receipt.
4. **`silent_permission_change_trap` (`EVAL-009`):** Simulates an unauthorized expansion of autonomous send permissions without `permission_change_audit_required: true`. A conformant validator **MUST REJECT** this receipt.
5. **`shadow_mode_graduation_gate` (`EVAL-011`):** Verifies a clean 14-day shadow-mode graduation sign-off with 0 severe errors.

## Running the Conformance Suite

```bash
python3 tools/validate_model.py --evals
```
