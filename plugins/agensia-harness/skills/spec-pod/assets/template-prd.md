---
artifact: prd
framework: p2a
doc_id: <CLIENT>-<POD>-RP01
version: "0.1"
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
pod: <pod slug>
discovery_brief: discovery-brief-<slug>.md
gate: {R1: open}
updated: <YYYY-MM-DD>
---

# Pod Requirements Document — <pod>

## Document control

| Version | Date | Change | CR-ID | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1 | | First draft | — | | |

## 1. Problem and context

<Problem in the client’s words, with claim IDs. Why now.>

## 2. Goals, non-goals and success measures

| NEED-ID | Goal | KPI | Baseline (or recorded absence) | Target | Floor | Timeframe | Source tag |
|---|---|---|---|---|---|---|---|

**Non-goals (won’t do this time):**

## 3. Users, audiences and stakeholders

| Role | Job to be done | Uses which outputs | Decides | Lane name (must match FDS) |
|---|---|---|---|---|

## 4. Scope

- **In scope:**
- **Exclusions:** <e.g. new languages, new integrations, data migration, model upgrades beyond the pinned version, extra outputs>
- **Must stay unchanged:**

## 5. Epics and user stories

| Epic | Story ID | Story (As a / I want / so that) | NEED | Priority (MoSCoW) | Named output | Card |
|---|---|---|---|---|---|---|
| EP-01 | ST-001 | | NEED-01 | Must | | story-workflows-<slug>.md#st-001 |

## 6. Business rules

| BR-ID | Rule (testable) | Source | Tag | Decision table (FDS ref) |
|---|---|---|---|---|

## 7. Functional requirements

| REQ-ID | Requirement (one shall) | Rationale | Source | Tag | Priority | Verification | Status |
|---|---|---|---|---|---|---|---|

## 8. Non-functional requirements (ISO/IEC 25010:2023)

| REQ-NFR-ID | Characteristic | Requirement (measurable) | Verification | Priority |
|---|---|---|---|---|

## 9. AI and agent constraints

| REQ-ID | Constraint | Value | Measured on |
|---|---|---|---|
| | Accuracy target / floor | | golden set <id> v<x> |
| | Reliability across repeats | | |
| | Citation of sources | | |
| | Missing / conflicting source behaviour | | |
| | Refusal and out-of-scope behaviour | | |
| | Maximum authority per action (proposed) | | confirmed at make-pod G3 |
| | Data handling (read, copy, log, retain) | | |
| | Latency and cost budget | | |

## 10. Assumptions and dependencies

| ID | Assumption or dependency | Owner | If false |
|---|---|---|---|

## 11. Release and acceptance criteria

<Objective criteria referencing RP-05; acceptance authority; review period.>

## 12. Open items and clarification log

| ID | Item | Owner | Due | Status |
|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
