# Swimlanes and user-role matrices

Use at Stage 2 for the user matrix (RP-02) and the FDS (RP-03). The swimlane shows who does what in which order; the RACI shows who is responsible and accountable; the role-permission matrix shows what each role may do to each data object. The first two are enforced by people; the third must be enforced by the target platform or the systems it calls. All of them are generated from `requirements.yaml` (`roles`, `process`, `raci`, `permissions`); the diagram rules are in `references/diagram-standard.md`.

## Contents

- 1. Swimlane conventions
- 2. Human, agent and system lanes
- 3. Activity table export
- 4. RACI
- 5. Role-permission matrix
- 6. The user-matrix volume
- 7. Consistency rules
- 8. Decision tables

## 1. Swimlane conventions

Follow BPMN 2.0 semantics and state the lane convention in the FDS, because the standard does not define what lanes mean.

| Element | Convention in this pack |
|---|---|
| Pool | One per organisation or external system (client, delivery partner, ERP, email gateway) |
| Lane | One per **role** (`ROLE-###`), never per person |
| Sequence flow | Inside a pool only |
| Message flow | Between pools (an email arriving, an ERP call) |
| Service task | Deterministic system step or agent step without judgement |
| Agent step | In an agent lane; allowed tools are listed in the requirements, not in the label |
| User task | Human checkpoint: review, approve, edit, reject, respond (`HC-###`) |
| Gateway | Decision point; the rule lives in a decision table, not in the label; every branch is drawn |
| Boundary event | Timeout, error or escalation on a task |

Draw **as-is** (from discovery, for reference, pain points tagged with `CLM-###`) and **to-be** (binding). Keep labels short and put facts in tables. The diagram is a sign-off aid; the activity table is the controlled text.

## 2. Human, agent and system lanes

Every lane is a role, and its `kind` decides how it is drawn and what it may do.

| Lane kind | Role kind in YAML | Drawn as | Notes |
|---|---|---|---|
| Human | `human` | Ink outline, white fill | A person acting in a role; may be Accountable |
| Agent | `agent` | Green fill | Named after the capability it will become (a Talent on Agensia), for example "Intake Agent"; Responsible only |
| System | `system` | Grey fill | A deterministic system or connector (ERP, mailbox) |
| Human checkpoint | step with an `HC` requirement | Amber hexagon | Placed in the approver's lane |

`lane` in the YAML is always a ROLE ID, so every lane resolves; a lane that is not a role fails check T006. A new Pod's steps are proposed at HL0–HL2; each is written "proposed — confirm" and decided at make-pod gate G3.

## 3. Activity table export

Emit the to-be activity table (generated block `activity-table` in the FDS) in make-pod's import order:

`id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence | req_ids | story`

`id` is the PS ID. `hl` is written `HL2 (proposed — confirm)`. The last two columns give traceability; make-pod ignores columns beyond `evidence`.

## 4. RACI

Rows: activities (PS IDs). Columns: human roles first, then agent roles. Generated block `raci` in the user matrix.

- Exactly one **A** per row, always a human role (check A006).
- Agents may be **R** only. An agent is never **A**.
- Every write or external send has a human **A** and a named receipt location.
- Split "prepare" and "approve" into separate rows when an agent prepares and a human approves.

## 5. Role-permission matrix

Rows: roles. Columns: data objects (`DR-###`) or system actions. Cells use **C** create · **R** read · **U** update · **D** delete · **A** approve · **X** execute (send, post, pay). Every non-empty cell names its `enforced_by` control (platform permission, connector scope, approval step, validator). Generated block `permissions`.

Rules:

- Agent roles never hold **D** on records of business consequence in a new Pod.
- Agent **X** on an irreversible, financial, legal, clinical or personnel action needs a human **A** on the same action and an approval step before it in the process.
- Separation of duties: the role that prepares may not approve the same instance.
- Read permission is not data-handling permission: record separately whether content is copied, cached, logged or retained (FDS §9).

### Synthetic access-right ladder when no user matrix is supplied

If intake has no user matrix, role-permission rows or access listing, build this **synthetic**, proposed ladder, map each human role to a level with `access_level: 1-8` in `roles`, and confirm it with the owner before R3. Mark it "proposed - confirm". Do not block intake waiting for a matrix the client does not have; do not present the ladder as the client's policy.

| Level | Typical role band | None / public | Internal | Confidential | Restricted (by job need only) |
|---|---|---|---|---|---|
| 1 | Associate / viewer | R | - | - | - |
| 2 | Operator | CRU | R | - | - |
| 3 | Senior operator | CRU | CRU | R | - |
| 4 | Team lead / supervisor | CRUD | CRU | R | - |
| 5 | Manager | CRUD | CRUD | CRU (approval-gated) | - |
| 6 | Head of function | CRUD | CRUD | CRUA | - |
| 7 | Director | CRUD | CRUD | CRUDA | - |
| 8 | Superadmin / owner | CRUDAX | CRUDAX | CRUDAX | - |

**Restricted information is closed by default, whatever the level.** A director has no more right to read medical notes than an operator. When a role's job needs restricted data (`pii_class: restricted`), give that one role read-only access and record why, who approved it and when it ends:

```yaml
permissions:
  - {role: ROLE-004, object: DR-007, rights: R, enforced_by: HR folder permission,
     duty_reason: Checks fitness-for-work notes before a return to work, approved_by: ROLE-001, expires: 2027-06-30}
```

A009 reports a missing reason, approver or end date, an end date in the past, a role that approves its own access, and any right beyond R. `-` means no access and passes. Limit the access to the fields needed and log it. The ladder still applies to public, internal and confidential data. It covers people; an agent's or system's access is set by its harness level and the enforcing control. When no permission rows exist, A009 adds an information note and `podkit generate` prints the proposed ladder.

**An approved client matrix replaces the ladder.** Use it when the client already has a policy, or when a role must create or update restricted data, for example an HR officer. Record the evidence and A009 follows the client's rules instead of these defaults:

```yaml
pack:
  access_matrix: {status: approved, source: SRC-DOC-004, approved_by: ROLE-001}   # approved_by is a human role
```

## 6. The user-matrix volume

`user-matrix.md` (RP-02) holds, in order: persona cards, role catalogue (generated `role-catalogue`), the role and authority diagram D6 (generated `authority`: roles against capabilities with RACI letters and the proposed HL, human and agent visibly distinct), RACI, permissions, segregation-of-duties checks, and the role-binding note. Roles are functions, not people: the source that maps roles to current holders is created in make-pod (role-binding); the spec only fixes the roles.

## 7. Consistency rules

Check before gate R2:

- Every lane name appears in the RACI and the permission matrix, spelled identically (they all come from `roles`).
- Every ROLE is used at least once (T006); every RACI role has a lane or is explicitly "consulted / informed only".
- Every agent lane maps to a planned capability name and at least one story.
- Every user task in the swimlane has an HC requirement and appears as an "ask a human" step in a story card.
- Roles, not people.

## 8. Decision tables

Put every gateway rule in a decision table (`decisions` in YAML, generated block `decision-tables`): inputs, conditions, output, a **hit policy** (unique, first, priority, collect) and a source per rule. Each row becomes at least one boundary test pair (just inside, just outside).
