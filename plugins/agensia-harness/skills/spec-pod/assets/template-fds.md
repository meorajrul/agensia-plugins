---
artifact: fds
framework: p2a
doc_id: <CLIENT>-<POD>-RP02
version: "0.1"
status: draft
owner: <process owner role>
pod: <pod slug>
prd: prd-<slug>.md
gate: {R2: open}
updated: <YYYY-MM-DD>
---

# Functional Design Specification — <pod>

> Harness levels in this document are **proposed — confirm**. They are decided at make-pod Gate G3.

## Document control

| Version | Date | Change | CR-ID | Author role | Approver role |
|---|---|---|---|---|---|

## 1. Purpose and scope

<What this FDS specifies; links to PRD NEEDs; exclusions.>

## 2. Lane convention

Pools = organisations and external systems. Lanes = human roles and agent capabilities. Agent tasks tagged `[agent]`; human checkpoints are user tasks; rules live in decision tables (§6).

## 3. Process — as-is (reference) and to-be (binding)

- As-is diagram: `fds-<slug>-asis.<ext>` (human reference)
- To-be diagram: `fds-<slug>-tobe.<ext>` (human reference)

### To-be activity table (make-pod import format)

| id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence | req_ids | story |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | | receive | | | | | HL0 (proposed — confirm) | | | | |

## 4. SIPOC

| Supplier | Input (exact, with format) | Step | Output (named) | Customer |
|---|---|---|---|---|

## 5. Role matrices

### 5.1 RACI (one human A per row; agent never A)

| Activity / decision | <role> | <role> | <role> | <agent capability> |
|---|---|---|---|---|

### 5.2 Role-permission matrix (C R U D A X; name the enforcing control)

| Role | <data object / action> | <data object / action> | Enforced by |
|---|---|---|---|

## 6. Decision tables

### DT-01 <name> — hit policy: <unique | first | priority | collect>

| Input 1 | Input 2 | Output | Rule source |
|---|---|---|---|

## 7. Data and integrations

| Data object | Source system | Classification | Read / copy / retain | Connector and scope | Owner | Environment |
|---|---|---|---|---|---|---|

## 8. Human checkpoints and escalation

| Step | Checkpoint (review / approve / respond) | Reviewer sees | Allowed replies | Timebox | On timeout | Rejection path | Receipt |
|---|---|---|---|---|---|---|---|

| Trigger | Target role | Channel | Timeout behaviour |
|---|---|---|---|

## 9. Exception handling

| Exception | Detection | Handling | Owner |
|---|---|---|---|

## 10. Non-functional requirement allocation

| REQ-NFR-ID | Allocated to (step, output, integration) | How verified |
|---|---|---|

## 11. Regulated annex (Gold tier)

Impact assessments, data protection assessment, dual-control steps, standards-to-requirement trace.

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
