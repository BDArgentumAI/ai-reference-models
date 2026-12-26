# HOR v1.0.0: Human-Oversight Evidence and Statutory-Clock Receipt Specification

- **Status:** Release v1.0.0 (2026-12-26)
- **Steward:** BDArgentumAI (`https://bdargentumai.com/standards/`)
- **Schema URI:** `https://bdargentumai.com/standards/schemas/hor-v1.0.0.schema.json`
- **in-toto Predicate Type:** `https://bdargentumai.com/standards/hor/v1.0.0`
- **License:** CC BY 4.0 (this specification); Apache 2.0 (JSON Schema and fixtures)

## 1. Purpose and Market Gap

Existing enterprise AI observability and attestation standards capture model inference spans (OpenTelemetry GenAI Semantic Conventions), tool connectivity (MCP, A2A), and software provenance (`in-toto Statement v1` + DSSE). None of those standards define a verifiable, auditor-ready receipt proving that a qualified human actually reviewed source evidence, respected a statutory deadline, and exercised real authority rather than rubber-stamping an AI draft.

`HOR v1.0.0` closes that gap by defining a portable `in-toto Statement v1` predicate that correlates directly with OpenTelemetry traces and encodes Partnership on AI's five human-intervention observability signals alongside statutory clock state and WORM chain metadata.

## 2. Normative Language

The key words `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, `SHALL NOT`, `SHOULD`, `SHOULD NOT`, `RECOMMENDED`, `MAY`, and `OPTIONAL` in this document are to be interpreted as described in RFC 2119 and RFC 8174.

## 3. Envelope and Cryptographic Signing (`in-toto` + DSSE)

1. Every `HOR v1.0.0` receipt **MUST** be serialized as a valid `in-toto Statement v1` JSON object with `_type` equal to `"https://in-toto.io/Statement/v1"` and `predicateType` equal to `"https://bdargentumai.com/standards/hor/v1.0.0"`.
2. The `subject` array **MUST** contain at least one entry identifying the exact decision packet, outbound submission, or halt record being attested, with a lowercase 64-character hex `sha256` digest.
3. In production deployments, the serialized Statement **SHOULD** be wrapped in a Dead Simple Signing Envelope (DSSE) with payloadType `"application/vnd.in-toto+json"` and signed using an organization-controlled KMS or HSM key (for example, ECDSA P-256 or Ed25519).
4. Receipts **MUST NOT** embed raw Protected Health Information (PHI), Payment Card Industry (PCI) account numbers, or unnecessary personally identifiable information. References to source documents **MUST** use opaque identifiers and SHA-256 digests.

## 4. OpenTelemetry Correlation

Every receipt **MUST** populate `predicate.otel`:

- `trace_id`: 32-character lowercase hexadecimal W3C Trace Context / OpenTelemetry trace ID linking the human review back to the originating AI workflow.
- `span_id`: 16-character lowercase hexadecimal span ID representing the human oversight step.
- `parent_span_id` (OPTIONAL, RECOMMENDED): 16-character lowercase hexadecimal span ID of the upstream `gen_ai.invoke_agent` span.
- `desk_id` and `desk_contract_version`: Canonical identifier and semantic version of the governing `ODC v1.0.0` desk contract.

## 5. The Five Human-Intervention Observability Signals

### 5.1 Trigger (`predicate.trigger`)
Captures why human oversight occurred:
- `reason` **MUST** be one of `mandatory_boundary`, `deterministic_check_failed`, `statutory_deadline_escalation`, `confidence_or_drift_threshold`, or `discretionary_spot_check`.
- `trigger_rule_id` **MUST** reference a concrete rule ID from the desk's `ODC` contract or policy bundle.
- `review_mode` **MUST** distinguish `mandated` oversight from `discretionary` sampling.

### 5.2 Reviewer Authority (`predicate.reviewer`)
Proves the reviewer held standing to make the decision:
- `reviewer_id` **MUST** be a stable pseudonymous or directory-bound identifier.
- `role`, `authority_scope`, and `license_or_credential_class` **MUST** be populated so an external auditor can verify delegation and licensure (for example, Utilization Management RN, FAA Part 135 Director of Operations, or licensed Surplus Lines Producer).
- `authentication_method` **MUST** record strong authentication (`fido2_webauthn`, `oidc_mfa`, `piv_cac_smartcard`, `hardware_token_sso`, or `sso_mfa`).

### 5.3 Evidence Reviewed and Anti-Rubber-Stamp Signals (`predicate.evidence_reviewed`)
Proves meaningful inspection rather than blind click-through:
- `artifacts` **MUST** list at least one source artifact with its `sha256` digest and exact `citations` (page numbers, section references, or structured field paths).
- `deterministic_checks_seen` **MUST** record the deterministic pre-check outcomes displayed to the reviewer at decision time.
- `review_duration_ms` **MUST** be at least `1000` ms (1 second); desks **SHOULD** configure higher desk-specific floors in their review UI.
- `anti_rubber_stamp_signals` **MUST** record `artifacts_opened_count` (>= 1), `fields_inspected_count` (>= 1), and `minimum_review_threshold_met` (boolean). If `minimum_review_threshold_met` is `false`, governance monitoring **SHOULD** flag the receipt for supervisory quality audit.

### 5.4 Decision and Override Rationale (`predicate.decision`)
- `outcome` **MUST** be one of `approved`, `approved_with_edits`, `rejected`, `returned_for_missing_info`, `escalated`, or `halted`.
- `rationale_code` and `rationale_note` (>= 10 characters) **MUST** explain the basis for the decision.
- `override_flag` **MUST** be `true` whenever the reviewer reverses an AI recommendation or overrides a deterministic warning.
- When `outcome` is `approved_with_edits`, `edits_summary` **MUST** be a non-empty string summarizing the human edits.

### 5.5 Statutory Clock (`predicate.statutory_clock`)
- **MUST** record `statute_ref`, `clock_name`, `received_at_utc`, `deadline_at_utc`, `decided_at_utc`, `time_remaining_seconds`, and `clock_status` (`within_sla`, `at_risk`, `breached`, or `paused_for_missing_info`).
- When a statutory clock allows tolling for incomplete submissions (such as CMS-0057-F or state prior-authorization rules), `pause_events` **SHOULD** record each pause and resume window with its reason.

## 6. WORM Storage, Hash Chaining, and Regulatory Mapping

- `worm_metadata.worm_retention_days` **MUST** be at least `365` days and **SHOULD** match the strictest applicable sector retention rule (for example, 6 years / 2,190 days for HIPAA documentation under 45 CFR 164.530(j), or 5 years / 1,825 days for FAA Part 5 SMS records under 14 CFR 5.97).
- `hash_chain_prev_sha256` **MUST** link to the SHA-256 digest of the previous canonical receipt in the desk's append-only WORM stream (or `"GENESIS"` for the first receipt).
- **EU AI Act Art. 12 and Art. 14 alignment:** `otel` + `worm_metadata` supply automatic, tamper-evident event logging (Article 12), while `trigger`, `reviewer`, `evidence_reviewed`, and `decision` supply auditable proof of effective human oversight and intervention capability (Article 14).
- **CMS-0057-F alignment:** `statutory_clock` and `pause_events` track 72-hour expedited and 7-calendar-day standard prior-authorization clocks alongside clinical reviewer credentials and denial/approval rationale.
