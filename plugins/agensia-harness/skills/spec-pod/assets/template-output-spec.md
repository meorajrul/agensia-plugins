---
artifact: output-spec
framework: p2a
doc_id: <CLIENT>-<POD>-RP03
version: "0.1"
status: draft
owner: <process owner role>
pod: <pod slug>
gate: {R2: open}
updated: <YYYY-MM-DD>
---

# Expected Output Specification — <pod>

> Binding elements are contractual. Variable elements (phrasing, order within a section, length within range) may differ from the golden sample without being a defect.

## Output inventory

| ID | Output | Type (screen / document / chart / contract) | Story / AC | Audience | Golden sample |
|---|---|---|---|---|---|

## SCR-01 <screen or chat surface>

- Purpose / story:
- Wireframe: `output-spec-<slug>-scr-01.<ext>` (human reference)
- Callouts:

| # | Element | Content source | Behaviour / rule | Copy status |
|---|---|---|---|---|

- State matrix:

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

## DOC-01 <document or report>

- Purpose, audience, action taken:
- Trigger and channel:
- Template version:
- Structure: header · sections in order · footer
- Fields:

| Field | Source | Calculation | Unit | Required | If missing |
|---|---|---|---|---|---|

- Citations and provenance note:
- Export formats; length range; branding source:
- **Binding:** … **Variable:** …
- Acceptance checks:

## CHT-01 <chart>

- Question answered / decision supported / not for:
- Audience:
- Metrics:

| Metric | Calculation | Source | Grain | Baseline | Target | Threshold |
|---|---|---|---|---|---|---|

- Type and why; encodings; sort; filters; reference lines; refresh; empty-data state; alt text; palette.
- Machine-readable stub:

```json
{}
```

## CTR-01 <structured output contract>

- Schema (fields, types, required, allowed values, ranges):
- Evidence fields before conclusion fields:
- Citation format; refusal form; truncation behaviour:
- Semantic checks (in RP-05):

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
