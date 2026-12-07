---
doc_id: <CLIENT>-<POD>-CR-###
title: Change request CR-### — <title>
artifact: change-request
version: 0.1
status: draft            # draft | assessed | approved | rejected | deferred | implemented | closed
owner: <delivery lead role>
client: <client>
pod: <pod slug>
gate: R3
updated: <YYYY-MM-DD>
glance:
  - {label: Class, value: "<class>"}
  - {label: Size, value: "<minor | major>"}
  - {label: Requirements affected, value: "<n>"}
  - {label: Decision, value: pending}
---

<!-- File location: 5-evolve/change-requests/CR-###.md. One file per request. Add one row for it to
     5-evolve/cr-log.md (columns listed at the end). Every request is logged, whatever its size or channel.
     No work starts on an unapproved CR. -->

# Change request CR-### — <title>

> **At a glance**
> Request: <one sentence>. Raised by <role, organisation> on <date> through <channel>.
> Class: <class> · AI change type: <type> · size: <minor | major> · decision: <pending | approve | reject | defer>.
> Impact: <n> requirements · <n> stories · <n> tests · reopens gates <list>.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1 | | Logged | CR-### | | |

## 1. Request

| Field | Value |
|---|---|
| Raised (date) / logged (date; within two working days) | |
| Requester (name, role, organisation) | |
| Channel and evidence reference | |
| Description of the requested change | |
| Business reason | |

## 2. Classification against the baseline

| Field | Value |
|---|---|
| Baseline compared | B1 v<x.y.z> (and B2 v<y> if make-pod gate G8 has passed) |
| Deciding requirements / acceptance criteria / output elements | FR-### · AC-FR-###-## · OUT-## |
| Requirement text before → after | |
| **Class** | change — new scope · change — modification · defect · clarification · failed assumption · supplier-initiated |
| Reasoning | <quote the deciding rows; no baselined requirement covering the request means new scope by default> |
| AI change type | model · prompt or system message · tool or connector · workflow or authority · knowledge source · evaluation set · provider-initiated · none |
| Materiality (capability / behaviour / data handling / workflow and authority) | Y/N for each |

## 3. Impact (from `podkit diff`)

Paste or link the output of `python3 -I <skill-dir>/scripts/podkit.py diff <project> --from <baseline version>` (report in `1-requirements/_build/`).

```mermaid
flowchart LR
  CR["CR-###"] --> REQ["FR-### / AG-### changed"]
  REQ --> ST["ST-### stories"]
  REQ --> AC["AC-### criteria"]
  AC --> TC["TC-### tests"]
  REQ --> PS["PS-### steps"]
  REQ --> OUT["OUT-## outputs"]
  ST --> WF["WF-### workflows (make-pod)"]
```

*Figure 1 — Impact chain of CR-###: replace with the real items from the diff report; unaffected branches are removed.*

| Area | Items affected | Change |
|---|---|---|
| Requirements | | added / withdrawn / modified |
| Stories and process steps | | |
| Outputs | | |
| Acceptance criteria and tests | | |
| Roles, RACI, permissions | | |
| make-pod gates reopened | | e.g. authority change → G3 onward; new source → G6 onward |
| Effort, schedule, risk | | |
| Data handling and authority | | |

Flags from the diff: <priority, autonomy or HL change = MAJOR · withdrawn or meaning-changed approved requirement = MAJOR · scope boundary moved = MAJOR · additions = MINOR · wording only = PATCH>.

Regression run required: <yes | no>. Result reference: <run ID>.

## 4. Size and decision

| Field | Value |
|---|---|
| Size | minor · major (any harness-level increase is major) |
| Proposed new pack version | <x.y.z> |
| Commercial treatment | [JUDGEMENT — commercial owner] |
| Decision | approve · reject · defer |
| Decided by (role, name), date, evidence reference | |
| Implemented in versions | |
| Closed (date, evidence) | |

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|

<!-- cr-log.md row columns: CR-ID | Raised | Requester (role, org) | Channel and reference | Title | Class | AI change type | Material? | Size | Decision | Decided by (role) | Date | New baseline version -->
