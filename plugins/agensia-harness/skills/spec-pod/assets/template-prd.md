---
doc_id: <CLIENT>-<POD>-RP01
title: Pod Requirements Document — <pod>
artifact: prd
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
client: <client>
pod: <pod slug>
gate: R1
updated: <YYYY-MM-DD>
glance:
  - {label: Needs, value: "<n>"}
  - {label: Requirements, value: "<n>"}
  - {label: Stories, value: "<n>"}
  - {label: Open items, value: "<n>"}
---

# Pod Requirements Document — <pod>

> **At a glance**
> What: <one sentence — we are building <Pod> for <client team> to solve <problem>, resulting in <measurable outcome>.>
> For whom: <sponsor and process owner roles>.
> Status: <draft | agreed> at gate <R1>. Primary KPI: <name, baseline → target>.
> Key numbers: <n> needs · <n> requirements · <n> stories · <n> open items.

Canonical source: `requirements.yaml`. Blocks between `GENERATED` markers are rebuilt by `podkit generate`; edit the YAML, never the block. Harness levels in this document are **proposed — confirm**; they are decided at make-pod gate G3.

## 0. Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Pod at a glance

```mermaid
flowchart LR
  IN["Inputs: <what arrives, DR-###>"] --> POD(("<Pod name><br/>outcome: <one line>"))
  POD --> OUT["Outputs: <OUT-##>"]
  POD -. escalates .-> HUM{{"Human in loop: <ROLE-###> (HC-###)"}}
  HUM --> POD
  POD -.-> KPI["KPIs: <KPI-### primary, KPI-### guardrail>"]
```

*Figure 1 — Pod overview (D1): outcome, inputs, outputs, the humans in the loop and the KPIs the Pod is judged by.*

| Item | Value |
|---|---|
| Outcome | |
| Inputs | |
| Capabilities (see FDS §4) | |
| Outputs | |
| Humans in the loop | |
| Primary KPI | |

<One short paragraph in plain words: what changes for the client.>

## 2. Problem and evidence

| Pain / problem | Evidence (research IDs) | Tag | Status | Effect today (number if known) |
|---|---|---|---|---|
| | CLM-### | | | |

As-is pain summary (the as-is swimlane itself is FDS §5, Figure 4): <three or four lines naming where the work hurts, each with its CLM-### ID.>

Why now: <driver, with ID.>

## 3. Needs, goals and KPIs

<!-- BEGIN GENERATED:needs-kpis -->
_Run podkit generate._
<!-- END GENERATED:needs-kpis -->

Reading the block: the **primary** KPI is the one number the Pod is judged by; **secondary** KPIs support it; a **guardrail** is a number that must not get worse. Each KPI shows baseline, target, floor, unit, timeframe and method. Where a baseline is unknown, say so and name who will measure it by when.

## 4. Scope

<!-- BEGIN GENERATED:scope -->
_Run podkit generate._
<!-- END GENERATED:scope -->

**Out of scope (OOS-###):** every exclusion carries a reason; a revisit date is optional. An exclusion that is really a dependency becomes a risk in §12.

**Rejected options (DEC-###):**

| DEC | Option considered | Why rejected | Decided by (role) | Date |
|---|---|---|---|---|

## 5. Users, personas and journeys

| Persona (a role, never "user") | ROLE | Job to be done | Uses which outputs | Decides | Lane name (identical in FDS and matrices) |
|---|---|---|---|---|---|
| | ROLE-### | | OUT-## | | |

*Optional — Figure 2 (D10): user journey for the main persona.*

```mermaid
journey
  title Persona role handles the main task
  section Before the Pod
    Step today as evidenced by CLM-001: 2: ROLE-001
  section With the Pod
    Step with the Pod at PS-003: 4: ROLE-001
```

*Figure 2 — User journey (D10): steps, touchpoints and how the persona feels at each (score 1 = painful, 5 = good).*

## 6. Context

The Pod as one process, its external roles, systems and data stores are in the FDS: see **FDS §3 — Level 0 context (Figure 2 in the FDS)**. <One or two lines naming the main neighbours.>

## 7. Solution overview

Capability decomposition: **FDS §4 — Level 1**. To-be process with human, agent and system lanes: **FDS §5 — swimlane**. <Three lines in plain words: what the Pod does, where people decide, what stays unchanged.>

## 8. Epics and stories

<!-- BEGIN GENERATED:stories -->
_Run podkit generate._
<!-- END GENERATED:stories -->

Each story has one card in `stories/st-###.md` (RP-05). Prioritisation is MoSCoW; keep *must* items to about 60% of the effort.

## 9. Requirements by type

<!-- BEGIN GENERATED:requirements -->
_Run podkit generate._
<!-- END GENERATED:requirements -->

Types: FR functional · AG agent behaviour and authority · HC human checkpoint · DR data · IR integration · NFR non-functional (ISO/IEC 25010:2023 characteristics) · SEC security · CMP compliance. One *shall* per statement; acceptance criteria sit beside it in the YAML and in `traceability.md`.

## 10. AI and agent constraints

Each row becomes at least one AG, NFR or SEC requirement with an ID. Values are numbers, thresholds or named rules, never adjectives.

| REQ-ID | Constraint | Value | Measured on |
|---|---|---|---|
| | Accuracy target / floor | | golden set <id> v<x> |
| | Reliability across repeats | | |
| | Citation of sources | | |
| | Missing / conflicting source behaviour | | |
| | Refusal and out-of-scope behaviour | | |
| | Maximum authority per action (proposed — confirm) | | confirmed at make-pod G3 |
| | Data handling (read, copy, log, retain) | | |
| | Latency and cost budget | | |

## 11. Acceptance and release criteria

Objective acceptance criteria, golden-set strata, thresholds and the acceptance authority are in **RP-06 Acceptance plan**. <Release criterion in one sentence, e.g. every must requirement has verification status *verified*.>

## 12. Dependencies, assumptions and risks

| ID | Type (dependency / assumption / risk) | Statement | Owner (role) | Trigger or validation | Mitigation / if false | Linked |
|---|---|---|---|---|---|---|
| ASM-### | assumption | | | | | RSK-### |
| RSK-### | risk | | | | | |

Every assumption has an owner and a validation step and reappears as a risk; every risk has an owner, a trigger and a mitigation ("monitor" alone is not a mitigation).

## 13. Open items and decisions

<!-- BEGIN GENERATED:open-items -->
_Run podkit generate._
<!-- END GENERATED:open-items -->

Decisions recorded as DEC-### appear in the YAML `decisions_log`; list the ones that shaped scope here with their reason.

## 14. Traceability summary

Coverage numbers and the full matrix: **RP-07 Traceability** (`traceability.md`, generated). Coverage today: <n>% of needs traced · <n>% of requirements with acceptance criteria · <n>% of acceptance criteria with tests.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
