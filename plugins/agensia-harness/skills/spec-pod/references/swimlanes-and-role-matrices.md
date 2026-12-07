# Swimlanes and user-role matrices

Use at Stage 2 for the FDS. The swimlane shows who does what in which order; the RACI shows who is responsible and accountable; the role-permission matrix shows what each role may do to each data object in the system. The first two are enforced by people; the third must be enforced by the platform.

## Contents

- 1. Swimlane conventions
- 2. Activity table export
- 3. RACI
- 4. Role-permission matrix
- 5. Consistency rules
- 6. Decision tables

## 1. Swimlane conventions

Follow BPMN 2.0 semantics and state the lane convention in the FDS, because the standard does not define what lanes mean.

| Element | Convention in this pack |
|---|---|
| Pool | One per organisation or external system (client, delivery partner, ERP, email gateway) |
| Lane | One per human **role** (not person) and one per **agent capability** (named after the Talent it will become, e.g. "Intake Agent") |
| Sequence flow | Inside a pool only |
| Message flow | Between pools (an email arriving, an ERP call) |
| Service task | Deterministic system step or agent step without judgement |
| Agent step | Mark as an agent task (colour or `[agent]` tag); allowed tools listed in documentation, not in the label |
| User task | Human checkpoint: review, approve, edit, reject, respond |
| Gateway | Decision point; the rule lives in a decision table, not in the label |
| Boundary event | Timeout, error or escalation on a task |

Draw **as-is** (from discovery, for reference) and **to-be** (binding). Keep labels short; put facts in element documentation. Unchanged client steps stay plain. The diagram is a sign-off aid; the activity table is the controlled text.

## 2. Activity table export

Emit the to-be activity table in make-pod’s exact column order so Stage 0 can import it:

`id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence`

`hl` is written as `HL2 (proposed — confirm)`. Add a `req_ids` and `story` column after `evidence` for traceability; make-pod ignores extra columns.

## 3. RACI

Rows: activities and decisions from the activity table. Columns: human roles, then agent capabilities.

- Exactly one **A** per row, always a human role.
- Agents may be **R** only. An agent is never **A**.
- Every write or external send has a human **A** and a named receipt location.
- Split "prepare" and "approve" into separate rows when an agent prepares and a human approves.

## 4. Role-permission matrix

Rows: roles (human and agent). Columns: data objects or system actions. Cells use **C** create · **R** read · **U** update · **D** delete · **A** approve · **X** execute (send, post, pay). Add the enforcing mechanism per non-empty cell when it is a control (platform permission, connector scope, approval step, validator).

Rules:

- Agent roles never hold **D** on records of business consequence in a new Pod.
- Agent **X** on an irreversible, financial, legal, clinical or personnel action requires a human **A** on the same action and an approval step before it in the workflow.
- Separation of duties: the role that prepares may not approve the same instance.
- Read permissions are not data-handling permissions: record separately whether content is copied, cached, logged or retained.

## 5. Consistency rules

Check before Gate R2:

- Every lane name appears in the RACI and the permission matrix, spelled identically.
- Every role in the RACI has a lane or is explicitly "consulted / informed only".
- Every agent lane maps to a planned Talent name and a story.
- Every user task in the swimlane appears as an `ask a human` step in a story card.
- Roles, not people. A separate role-binding source maps roles to current holders (make-pod handles it).

## 6. Decision tables

Put every gateway rule in a decision table: inputs, conditions, output, and a **hit policy** (unique, first, priority, collect) when rows can overlap. Each row becomes at least one boundary test pair (just inside, just outside).
