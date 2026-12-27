---
doc_id: <CLIENT>-<POD>-RP03
title: Functional Design Specification — <pod>
artifact: fds
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
client: <client>
pod: <pod slug>
gate: R2
updated: <YYYY-MM-DD>
glance:
  - {label: Capabilities, value: "<n> of 9 max"}
  - {label: Process steps, value: "<n>"}
  - {label: Human checkpoints, value: "<n>"}
  - {label: Decision tables, value: "<n>"}
---

# Functional Design Specification — <pod>

> **At a glance**
> What: how the Pod works, step by step: context, capabilities, the to-be process with human, agent and system lanes, case states, decision rules, human checkpoints and data.
> For whom: process owner, client IT and security, the delivery team.
> Status: <draft | agreed> at gate R2. <n> capabilities · <n> process steps · <n> checkpoints.
> Harness levels here are **proposed — confirm**; make-pod gate G3 decides them.

Canonical source: `requirements.yaml`. Blocks between `GENERATED` markers are rebuilt by `podkit generate`; edit the YAML, never the block.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Purpose and scope

```mermaid
flowchart LR
  IN["Inputs: DR-### data, IR-### systems"] --> CAP
  subgraph CAP["Capabilities (agent lanes)"]
    direction TB
    C1["Capability 1"] --> C2["Capability 2"]
  end
  CAP --> OUT["Outputs: OUT-##"]
  CAP -. prepares .-> HC{{"HC-### approver ROLE-###"}}
  HC -. approves or rejects .-> CAP
  OUT --> KPI["KPI-### measures"]
```

*Figure 1 — Pod overview (D1): inputs, capabilities as agent lanes, outputs, humans in the loop at checkpoints (HC-###), and the KPIs the Pod is judged by. Same picture as the PRD overview, kept consistent with `requirements.yaml`.*

<What this FDS specifies, with links to the PRD needs it serves (NEED-###). What it does not cover: OOS-###.>

## 2. Conventions

**Lanes.** Pools are organisations or external systems. A lane is one **role** (ROLE-###), never a person. Three lane kinds are always visually distinct:

| Kind | Meaning | Drawn as |
|---|---|---|
| Human lane | A person acting in a role | Ink outline, white fill |
| Agent lane | A future capability acting under proposed authority | Green fill |
| System lane | A deterministic system or connector | Grey fill |
| Human checkpoint | A human approval, review or response (HC-###) | Amber hexagon |

**Checkpoint shape.** Every human checkpoint states: approver role · what the approver sees · allowed replies · timebox · what happens on timeout (fail closed) · rejection path · receipt.

**Diagrams.** Every node and lane carries an ID that resolves in `requirements.yaml`. Every figure has a caption; every swimlane has the legend above; every gateway shows both branches.
<!-- Author note: diagram rules are in the spec-pod skill, references/diagram-standard.md. -->

## 3. Level 0 — context (Figure 2, D2)

<!-- BEGIN GENERATED:context-l0 -->
_Run podkit generate._
<!-- END GENERATED:context-l0 -->

*Figure 2 — Level 0 context (D2): the Pod as one process with its external human roles, systems and data stores; flows labelled with IR-### and DR-### IDs.*

| Flow | From | To | Content | ID (IR / DR) | Direction | Classification |
|---|---|---|---|---|---|---|
| | | | | | | |

<Two or three sentences on the boundary: what is inside the Pod, what is not.>

## 4. Level 1 — decomposition (Figure 3, D3)

<!-- BEGIN GENERATED:decomposition-l1 -->
_Run podkit generate._
<!-- END GENERATED:decomposition-l1 -->

*Figure 3 — Level 1 decomposition (D3): at most seven capabilities, each a future capability or workflow, with the data stores and flows between them.*

| # | Capability | Becomes (capability / workflow) | Stories | Key requirements | Data stores |
|---|---|---|---|---|---|
| 1 | | | ST-### | FR-### | DR-### |

If more than seven capabilities appear, merge or split the Pod before continuing.

## 5. Process

### 5.1 As-is (reference)

```mermaid
flowchart LR
  subgraph L1["Lane: <ROLE-###>"]
    A1["<as-is step>"]
  end
  subgraph L2["Lane: <ROLE-###>"]
    A2["<as-is step><br/>pain: CLM-###"]
  end
  A1 --> A2
```

*Figure 4 — As-is swimlane (D4): lanes are roles; pain points are tagged with the research claim that supports them. Legend: one lane per role.*

### 5.2 To-be (binding)

<!-- BEGIN GENERATED:swimlane-tobe -->
_Run podkit generate._
<!-- END GENERATED:swimlane-tobe -->

*Figure 5 — To-be swimlane (D5): human, agent and system lanes with PS-### step IDs, human checkpoints as amber hexagons, escalation paths, and both branches of every gateway. Legend: human lane (ink outline) · agent lane (green) · system lane (grey) · human checkpoint (amber hexagon).*

### 5.3 Activity table

Columns follow make-pod's import order exactly; extra columns after `evidence` are ignored by make-pod.

<!-- BEGIN GENERATED:activity-table -->
_Run podkit generate._
<!-- END GENERATED:activity-table -->

`id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence | req_ids | story`. The `hl` value reads like `HL2 (proposed — confirm)`.

## 6. Case state machine (Figure 6, D8)

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> Prepared: agent prepares
  Prepared --> AwaitingApproval: HC-### raised
  AwaitingApproval --> Approved: approve
  AwaitingApproval --> Rejected: reject with reason
  AwaitingApproval --> Expired: timeout
  Rejected --> Prepared: retry after rework
  Expired --> Escalated: escalate to <ROLE-###>
  Escalated --> AwaitingApproval: re-raised
  Approved --> Done: write and read-back
  Done --> [*]
```

*Figure 6 — Case state machine (D8): every state of a case including reject, retry and expired.*

| State | Entered when | Left when | Owner (role) | Requirement |
|---|---|---|---|---|
| | | | | FR-### |

## 7. Decision tables

<!-- BEGIN GENERATED:decision-tables -->
_Run podkit generate._
<!-- END GENERATED:decision-tables -->

Every gateway rule lives in a table, with a hit policy (unique, first, priority, collect). Each rule row needs a source (CLM-### or DEC-###) and later gets one boundary test pair.

For calculated choices include the options, the factors used to compare them, the source and unit of each value and what happens if evidence is missing. Link the human checkpoint. A failed rule blocks a choice. Unknown proof calls for a hold. A score never counts as approval.

## 8. Human checkpoints and escalation

<!-- BEGIN GENERATED:checkpoints -->
_Run podkit generate._
<!-- END GENERATED:checkpoints -->

One sequence diagram per checkpoint. Skeleton for HC-001 (copy for each HC):

```mermaid
sequenceDiagram
  autonumber
  participant AG as <ROLE-### Agent>
  participant DD as Decision service
  participant AP as <ROLE-### Approver>
  participant SY as <ROLE-### System>
  AG->>DD: prepare case with evidence (HC-001)
  DD->>AP: show <discriminating facts>
  alt approve
    AP->>DD: approve
    DD->>AG: approval receipt
    AG->>SY: single write
    AG->>SY: read back
    AG->>DD: write receipt and read-back result
  else reject
    AP->>DD: reject with reason
    DD->>AG: return with reason
  else timeout
    DD->>AP: escalate to <ROLE-###> after <sla>
    Note over DD,AG: fail closed, no write
  end
```

*Figure 7 — Checkpoint sequence for HC-001 (D7): agent prepares, approver sees, approve / reject / timeout, one write, read-back, receipt.*

| Trigger | Target role | Channel | Timeout behaviour |
|---|---|---|---|
| | | | |

## 9. Data and integrations

| ID | Data object / integration | System | pii_class | Retention | Residency | Connector and scope | Direction | Owner | Environment |
|---|---|---|---|---|---|---|---|---|---|
| DR-### / IR-### | | ROLE-### | | | | | | | |

Reading data is not the same as copying, caching or logging it; record each separately. Classification, residency and retention values are the client's, not ours.

## 10. Exception handling

| Exception | Detection | Handling | Owner (role) | Requirement |
|---|---|---|---|---|
| | | | | |

## 11. Non-functional requirement allocation

| NFR / SEC ID | Allocated to (step, output, integration) | How verified | Test |
|---|---|---|---|
| NFR-### | PS-### | | TC-### |

## 12. Regulated annex (Gold tier)

Impact assessments, data-protection assessment, dual-control steps and the standards-to-requirement trace. Omit this section below Gold tier and write "Not applicable at this tier".

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
