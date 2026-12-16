---
doc_id: <CLIENT>-<POD>-RP04
title: Expected Output Specification — <pod>
artifact: output-spec
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
client: <client>
pod: <pod slug>
gate: R2
updated: <YYYY-MM-DD>
glance:
  - {label: Outputs, value: "<n>"}
  - {label: Screens, value: "<n>"}
  - {label: Documents, value: "<n>"}
  - {label: Golden samples, value: "<n>"}
---

# Expected Output Specification — <pod>

> **At a glance**
> What: exactly what the Pod hands to people and systems, so it can be seen and signed before it is built.
> For whom: process owner and the audiences of each output.
> Status: <draft | agreed> at gate R2. <n> outputs, each with a binding/variable split and a golden sample.
> Binding elements are contractual; variable elements may differ from the sample without being a defect.

Source of truth for the list: `requirements.yaml` → `outputs` (OUT-##). Each OUT has one section here. Wireframes and chart mock-ups are human reference stored in `diagrams/`; they are never uploaded to the target platform.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Output inventory

```mermaid
flowchart LR
  ST["ST-###"] --> OUT["OUT-##: <name>"]
  OUT --> AUD["Audience: <ROLE-###>"]
  OUT --> SPEC["Spec: SCR / DOC / CHT / CTR"]
```

*Figure 1 — How a story leads to an output and its specification.*

| OUT | Output | Type (screen / document / chart / contract) | Spec ID | Story / AC | Audience (ROLE) | Golden sample |
|---|---|---|---|---|---|---|
| OUT-01 | | | | ST-### / AC-FR-###-## | | |

## 2. OUT-01 — <name> as a screen or chat surface (SCR-01)

*Figure 2 — Wireframe SCR-01 with numbered callouts: `diagrams/scr-01.<ext>` (human reference).*

- Purpose and story:

| # | Element | Content source | Behaviour / rule | Copy status (final / placeholder) |
|---|---|---|---|---|

State matrix:

| State | What the user sees | Trigger |
|---|---|---|
| Empty | | |
| Working | | |
| Success | | |
| Partial | | |
| Error | | |
| Awaiting approval | | |
| Escalated | | |
| Refused / out of scope | | |

Accessibility notes: labels, contrast, keyboard path, alt text.

## 3. OUT-02 — <name> as a document or report (DOC-01)

- Purpose, audience, action taken:
- Trigger and channel:
- Template version:
- Structure: header · sections in order · footer

| Field | Source | Calculation | Unit | Required | If missing |
|---|---|---|---|---|---|

- Citations and provenance note:
- Export formats; length range; branding source:
- **Binding** (YAML `binding`): …
- **Variable** (YAML `variable`): …
- Acceptance checks (AC-###): …
- Golden sample: <reference> · bad example and why it fails: <reference>

## 4. OUT-03 — <name> as a chart (CHT-01)

*Figure 3 — Chart mock-up: `diagrams/cht-01.<ext>`.*

- Question answered / decision supported / not for:
- Audience:

| Metric | Calculation | Source | Grain | Baseline | Target | Threshold |
|---|---|---|---|---|---|---|

- Chart type and why; encodings; sort; filters; reference lines; refresh; empty-data state; alt text; palette.
- Machine-readable stub:

```json
{}
```

## 5. OUT-04 — <name> as a structured output contract (CTR-01)

- Schema (fields, types, required, allowed values, ranges):
- Evidence fields come before conclusion fields:
- Citation format; refusal form; truncation behaviour:
- Semantic checks (kept in RP-06 acceptance plan; a schema guarantees shape, not truth):

## 6. Golden samples

| OUT | Good sample (anonymised) | Bad sample | Why the bad sample fails |
|---|---|---|---|

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
