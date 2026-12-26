# ODC v1.0.0: Regulated Operations Desk Contract and Shadow-to-Production Gate Specification

- **Status:** Release v1.0.0 (2026-12-26)
- **Steward:** BDArgentumAI (`https://bdargentumai.com/standards/`)
- **Schema URI:** `https://bdargentumai.com/standards/schemas/odc-v1.0.0.schema.json`
- **Catalog:** `catalog/reference-desks-5.json` and `catalog/reference-desks-5.yaml` (5 illustrative reference desks demonstrating this schema; full sector desk libraries are licensed commercially by BDArgentumAI)
- **License:** CC BY 4.0 (this specification); Apache 2.0 (JSON Schema and catalog)

## 1. Purpose and Market Gap

Tool protocols (MCP), agent-to-agent protocols (A2A), and policy engines (OPA / Rego, Cedar) define how agents invoke tools and evaluate discrete policies, but they do not define the operational governance contract of a regulated operations desk: which deterministic checks must execute before any LLM draft is shown, which actions are permanently off-limits to autonomous execution, what evidence is required before leaving shadow mode, and how a desk halts safely without dropping regulated work.

`ODC v1.0.0` provides a single machine-readable JSON/YAML contract that binds an operations desk's intake, deterministic pre-checks, human decision boundaries, statutory clocks, 14-day shadow-mode graduation gates, kill-switch behavior, and external OPA/OSCAL/OpenTelemetry hooks.

## 2. Normative Language

The key words `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, `SHALL NOT`, `SHOULD`, `SHOULD NOT`, `RECOMMENDED`, `MAY`, and `OPTIONAL` in this document are to be interpreted as described in RFC 2119 and RFC 8174.

## 3. Core Contract Sections

### 3.1 Identity and Provenance
Every desk contract **MUST** declare `spec_version` (`"1.0.0"`), a canonical `desk_id` (`<sector>/<slug>`), `sector`, `title`, `summary`, and a verified `source_url`.

### 3.2 Intake Channels and Connected Systems
`intake_channels` and `connected_systems` **MUST** enumerate the exact inbound queues and systems of record the desk touches. Any connector not declared in the desk contract **MUST** be denied by the runtime policy engine.

### 3.3 Deterministic Pre-Checks
`deterministic_pre_checks` **MUST** list at least one non-probabilistic rule executed prior to human presentation or outbound drafting. Each rule **MUST** specify a unique `rule_id`, a clear `description`, and a deterministic `fail_action`:
- `halt_and_escalate`: Immediately stop automated processing and route to supervisory review.
- `queue_missing_info`: Hold the case and draft a structured request for missing required documents or fields.
- `flag_for_reviewer`: Surface an explicit warning banner in the review interface that MUST be recorded in `HOR` `deterministic_checks_seen`.

### 3.4 Non-Negotiable Human Decision Boundaries
`human_decision_boundary` **MUST** explicitly separate:
- `non_negotiable_human_actions`: Decisions that require an authorized human reviewer.
- `prohibited_autonomous_actions`: Outbound commitments, clinical/safety determinations, financial releases, or regulatory filings that the AI desk **MUST NOT** execute autonomously.
- `required_reviewer_role`: Organizational role authorized to sign off.
- `hor_receipt_required`: **MUST** be `true`. Every completed human decision on the desk **MUST** emit a valid `HOR v1.0.0` receipt.

### 3.5 Statutory Clocks
`statutory_clocks` **MUST** identify each governing statute or standard, clock name, SLA window, and whether statutory tolling (`tolling_permitted`) is allowed when required information is missing.

## 4. 14-Day Shadow-Mode Graduation Gates

No regulated operations desk **MAY** graduate from shadow mode to supervised production until it satisfies every gate in `shadow_mode_graduation`:

1. `min_shadow_days`: **MUST** be at least `14` consecutive calendar days of parallel shadow execution on live or representative production traffic without outbound side effects.
2. `min_sample_cases`: **MUST** be at least `50` completed shadow cases (higher for high-volume desks).
3. `exact_match_floor`: **MUST** be between `0.90` and `1.00` (recommended `0.95` or higher for regulated filings and clinical/safety desks), measuring agreement with human ground truth on deterministic fields, routing, and statutory clock classification.
4. `severe_error_ceiling`: **MUST** be `0`. Any single severe error (unauthorized outbound send, missed statutory deadline classification, fabricated citation, or unflagged safety/compliance breach) resets the graduation window.
5. `drift_rollback_trigger`: **MUST** define the quantitative post-graduation condition that automatically demotes the desk back to shadow mode or manual queue routing.

## 5. Kill-Switch and Permission-Change Governance

Every desk contract **MUST** define `kill_switch_and_permissions`:
- `halt_triggers`: Explicit operational, security, or regulatory triggers that engage the kill switch.
- `fallback_mode`: **MUST** be `"manual_queue_routing"`, ensuring that halting AI assistance routes active work cleanly to human queues without losing intake items or violating statutory clocks.
- `permission_change_audit_required`: **MUST** be `true`. Any expansion of tool scopes, write permissions, or autonomous actions **MUST** be logged, approved, and versioned as a contract change.
- `max_halt_latency_seconds`: **MUST** be between `1` and `60` seconds from halt trigger to complete cessation of automated drafting/tool calls.

## 6. Interoperability Hooks

`interoperability_hooks` binds the desk contract to existing enterprise governance stacks:
- `opa_policy_package`: Canonical OPA / Rego package name (`bdargentumai.odc.<sector>.<desk>`) enforcing tool and boundary constraints.
- `oscal_control_ids`: NIST SP 800-53 / OSCAL control identifiers satisfied or supported by the desk's controls (such as `AU-2`, `AU-9`, `AC-3`, `CM-3`, `IR-4`, `SI-4`).
- `otel_service_name`: Canonical OpenTelemetry `service.name` attribute (`bdargentumai-desk-<sector>-<slug>`) used to correlate agent spans with `HOR v1.0.0` receipts.
