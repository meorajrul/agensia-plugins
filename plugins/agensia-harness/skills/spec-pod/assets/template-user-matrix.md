---
doc_id: <CLIENT>-<POD>-RP02
title: User and Role Matrix — <pod>
artifact: user-matrix
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
client: <client>
pod: <pod slug>
gate: R2
updated: <YYYY-MM-DD>
glance:
  - {label: Human roles, value: "<n>"}
  - {label: Agent roles, value: "<n>"}
  - {label: Systems, value: "<n>"}
  - {label: Highest proposed HL, value: "<HLn>"}
---

# User and Role Matrix — <pod>

> **At a glance**
> What: who acts in this Pod (people, agents, systems), who is accountable, and what each may do to which data.
> For whom: process owner, client IT and security, the delivery team.
> Status: <draft | agreed> at gate R2. <n> roles · <n> RACI rows · <n> permission rows.
> Rule: every activity has exactly one human Accountable; an agent is never Accountable.

Canonical source: `requirements.yaml` (`roles`, `raci`, `permissions`, `process`, `requirements`). Blocks between `GENERATED` markers are rebuilt by `podkit generate`. Authority levels are **proposed — confirm** and are decided at make-pod gate G3.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Purpose

This volume is the one place where role names are defined. Lanes in the FDS, RACI rows, permission rows and story cards must repeat these names exactly. It also shows what each agent may do, so the client can see human and agent authority side by side before anything is built.

## 2. Persona cards

| Persona (role) | ROLE | Goals | Frustrations today (CLM-###) | Context of use | Outputs used |
|---|---|---|---|---|---|
| | ROLE-### | | | | OUT-## |

## 3. Role catalogue

<!-- BEGIN GENERATED:role-catalogue -->
_Run podkit generate._
<!-- END GENERATED:role-catalogue -->

Columns shown: ID, name, kind (human / agent / system), organisation, lane used in the FDS, and for an agent the future capability name (a Talent on Agensia). Roles are functions, not people: the people who hold them are recorded in the role-binding source built in make-pod.

## 4. Role and authority matrix (Figure 1, D6)

<!-- BEGIN GENERATED:authority -->
_Run podkit generate._
<!-- END GENERATED:authority -->

Example of the intended heat-map shape when the generated block is drawn as a diagram (human roles in ink, agent roles in green; cell = RACI letter plus proposed level):

```mermaid
flowchart LR
  subgraph Human
    H1["ROLE-001 Process owner"]
  end
  subgraph Agent
    A1["ROLE-002 Intake Agent"]
  end
  C1["Capability 1: Intake"]
  C2["Capability 2: Approve and post"]
  H1 -- "A" --> C2
  A1 -- "R · HL1 proposed" --> C1
  A1 -- "R · HL2 proposed" --> C2
  classDef human fill:#FFFFFF,stroke:#0B0C0A,color:#0B0C0A;
  classDef agent fill:#8AD000,stroke:#0B0C0A,color:#0B0C0A;
  class H1 human;
  class A1 agent;
```

*Figure 1 — Role and authority matrix (D6): capabilities against roles with RACI letters and the proposed harness level; human and agent roles are visually distinct. Legend: ink outline = human role · green fill = agent role.*

How to read it: HL0 read-only · HL1 draft for a human · HL2 prepared action, a human approves each instance · HL3 and above are not available to a new Pod and appear only as roadmap targets.

## 5. RACI

<!-- BEGIN GENERATED:raci -->
_Run podkit generate._
<!-- END GENERATED:raci -->

Rules: one human **A** per row; agents are **R** only; "prepare" and "approve" are separate rows when an agent prepares and a human approves; every write or external send has a human **A** and a named receipt location.

## 6. Role-permission matrix

<!-- BEGIN GENERATED:permissions -->
_Run podkit generate._
<!-- END GENERATED:permissions -->

Rights: **C** create · **R** read · **U** update · **D** delete · **A** approve · **X** execute (send, post, pay). Every non-empty cell names the control that enforces it (connector scope, platform permission, approval step, validator). A sentence in a prompt is not a control. Read permission is not a data-handling permission: copying, caching, logging and retention are specified in the FDS data section.

**Synthetic access-right ladder (fallback).** When the client supplies no user matrix or permission rows, the generated block above shows a proposed eight-level ladder (levels 1–8: viewer, operator, senior operator, team lead/supervisor, manager, head of function, director, superadmin/owner). Map each human role to a level with `access_level: 1-8` in `roles`, confirm the ladder with the owner, and label it proposed. Restricted information is closed for every level. One role at a time can get read-only access for a recorded job need, with a reason, a human approver and an end date. An approved client matrix, recorded in `pack.access_matrix`, replaces these limits. Full table and rules: `references/swimlanes-and-role-matrices.md` §5.

## 7. Segregation-of-duties checks

| Check | Rule | Result | Evidence |
|---|---|---|---|
| Prepare vs approve | The role that prepares an item may not approve the same item | | |
| Agent delete | No agent role holds D on records of business consequence | | |
| Agent execute | Every agent X on an irreversible, financial, legal, clinical or personnel action has a human A on the same action and an approval step before it | | |
| Single A | Every RACI row has exactly one A and it is a human role | | |
| Dual control (Gold tier) | Two distinct human approvers where the regulation requires it | | |

## 8. Role binding

Roles in this volume are functions. Which named person or team holds each human role, and the escalation order when a holder is absent, is **not** recorded here. That binding source is created in make-pod (role-binding) and kept current by the client; changing a holder is not a change request, changing a role or its rights is.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
