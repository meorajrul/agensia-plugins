---
doc_id: <project-key>-prd-inputs
title: PRD inputs — <engagement>
artifact: prd-inputs
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D2: open, D3: open}
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/synthesis/prd-inputs.md. Parsed by `podkit index` / `podkit check`. The PRD step (spec-pod) cites these ids as `[NEED-004][CON-002]`.
     Block grammar: `## <ID>: short title` then `- key: value` lines, for NEED-###, CON-###, KPI-###, RSK-###, ASM-### and DEC-###.
     The worked examples are in an HTML comment: copy them, do not uncomment them. -->

# PRD inputs

The synthesis layer: what the evidence says the client needs, is constrained by, will measure, risks, assumes and has decided. Each item cites the claims beneath it. Nothing here is stronger than its claims.

## Rules

- **Cite the layer below.** Each item lists `claims: [CLM-…]` (at least one), unless its `tag` is `ASM`.
- **Carry the commitment.** `commitment` is the highest commitment of the supporting claims, never more. A need worded as "would be nice" stays `wish` until the owner says otherwise (then record a `DEC-###`).
- **No must on weak ground.** A need whose commitment is `requirement` or `mandated` must not rest only on `INF`, `ASM`, `WEB` or `SIM` claims (rule R014).
- **Do not rest on bad claims.** An item citing only contradicted or superseded claims is an error (R008).
- **Assumptions are visible.** `ASM` items name an owner and how they will be validated.
- Directions (DIR) are proposals and are not listed here.

## Fields by type

| Type | Required keys | Additional keys |
|---|---|---|
| `NEED-###` | `statement`, `claims`, `tag`, `status` | `commitment`, `confidence`, `rq`, `coverage`, `stakeholders`, `kpis` |
| `CON-###` | same | `constraint_type` (`hard` regulation or residency · `soft` current policy · `hidden` unstated assumption), `source_of_constraint`, `commitment` |
| `KPI-###` | same, plus `baseline`, `target`, `unit`, `timeframe` | `kpi_role` (`primary` · `secondary` · `guardrail`), `method`, `needs`, `commitment`. Baseline may be `none: <reason>` |
| `RSK-###` | same | `likelihood`, `impact`, `trigger`, `mitigation_idea`, `owner` |
| `ASM-###` | `statement`, `tag: ASM`, `status` | `owner`, `validation`, `risk_if_wrong`, `claims` optional |
| `DEC-###` | `statement`, `claims`, `tag`, `status` | `decided_by` (role), `date`, `rejected` (options turned down), `evidence_ref` |

`status`: `unconfirmed` · `confirmed` · `contradicted` · `outstanding` · `superseded`. `tag`: `OWN` · `DOC` · `SME` · `OBS` · `WEB` · `INF` · `ASM` · `SIM`.

## Overview

```mermaid
flowchart LR
  CLM["CLM claims"] --> NEED["NEED"]
  CLM --> CON["CON"]
  CLM --> KPI["KPI"]
  CLM --> RSK["RSK"]
  CLM --> DEC["DEC"]
  ASM["ASM (assumed, named owner)"] -.-> NEED
  NEED --> DIR["DIR candidates"]
  CON --> DIR
  KPI --> DIR
```
*Figure 1 — The PRD inputs sit between claims and directions.*

| Type | Count | Confirmed | Unconfirmed | Resting on weak tags |
|---|---|---|---|---|
| NEED | | | | |
| CON | | | | |
| KPI | | | | |
| RSK | | | | |
| ASM | | | | |
| DEC | | | | |

## Register

<!-- Worked examples (copy and edit; do not uncomment):

## NEED-004: Exceptions above the limit reach a human approver
- statement: Invoice exceptions above the stated limit must be routed to a named human approver.
- claims: [CLM-014, CLM-021]
- tag: DOC
- status: confirmed
- commitment: requirement
- confidence: high
- coverage: [C8, C10]
- rq: [RQ-03]

## KPI-001: Exception clearing time
- statement: Reduce the time to clear an invoice exception.
- claims: [CLM-014]
- tag: SME
- status: unconfirmed
- kpi_role: primary
- baseline: about 3 days (reported, not measured)
- target: 1 day
- unit: days
- timeframe: 6 months after go-live
- method: Median of case open to case close from the system of record
- commitment: wish
-->
