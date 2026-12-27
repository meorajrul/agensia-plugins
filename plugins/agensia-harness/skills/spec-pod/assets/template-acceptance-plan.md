---
doc_id: <CLIENT>-<POD>-RP06
title: Acceptance and Evaluation Plan — <pod>
artifact: acceptance-plan
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <acceptance authority role>
client: <client>
pod: <pod slug>
gate: R3
updated: <YYYY-MM-DD>
glance:
  - {label: Acceptance criteria, value: "<n>"}
  - {label: Test cases, value: "<n>"}
  - {label: Golden sets, value: "<n>"}
  - {label: Review period, value: "<n> working days"}
---

# Acceptance and Evaluation Plan — <pod>

> **At a glance**
> What: how the delivered Pod will be judged, on objective results, not general satisfaction.
> For whom: the acceptance authority, process owner and the delivery lead.
> Status: <draft | agreed> at gate R3. <n> acceptance criteria · <n> test cases · thresholds <agreed | open>.
> The list of acceptance criteria and tests is generated in RP-07; this volume holds the method and the thresholds.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Acceptance path

```mermaid
flowchart LR
  R3["R3: baseline B1"] --> BUILD["make-pod build"]
  BUILD --> G7["G7: owner goal signed<br/>golden sets run"]
  G7 --> UAT["User acceptance testing"]
  UAT --> DEC{"Thresholds met?"}
  DEC -- yes --> ACC["Acceptance recorded (B3)"]
  DEC -- no --> FIX["Defect or change request"]
  FIX --> G7
```

*Figure 1 — Acceptance path: from baseline through verification and UAT to a recorded acceptance, or back through a defect or change request.*

- Acceptance authority (role, as named in the commercial agreement): <role>
- Review period after delivery: <n> working days; objection method: <method>; deemed acceptance: <yes | no, per agreement>
- Acceptance is on the objective results below.

## 2. Evaluation sets per outcome

| Outcome / story group | Golden-set ID and version | Owner (role) | Cases (target count) | Blind holdout % |
|---|---|---|---|---|

Strata, aligned to make-pod: happy 40% · edge 25% · adversarial 15% · regression 15% · out-of-scope 5%. Every acceptance criterion has at least one positive and one negative test; the list is in RP-07 (generated).

## 3. Metrics and thresholds

| Metric | Definition | Target | Floor | Reliability across repeats | Measured on (set + version) | KPI / AC link |
|---|---|---|---|---|---|---|
| Task success | | | | | | KPI-### |
| Rule compliance (zero tolerance for safety rules) | | 100% | 100% | | | AC-AG-###-## |
| Escalation recall | | | | | | AC-HC-###-## |
| Citation validity | | | | | | |
| Format / contract validity | | | | | | |
| Latency p95 | | | | | | NFR-### |

Thresholds are agreed with the acceptance authority at gate R3. The owner goal (goal, primary metric, target, floor, margin) is signed separately at make-pod gate G7.

## 4. Pinned configuration for acceptance

Golden-set version · judge or rubric configuration (a judge that is a model is validated against a human-labelled sample) · model identifier · knowledge-pack versions (filled at make-pod gate G8).

## 5. User acceptance testing

Scenarios (story IDs) · participants (roles) · environment (non-production) · schedule · defect severity scale · what blocks acceptance.

Role check: operator and approver are distinct human roles. A single-person rehearsal is labelled as such and does not count as segregation-of-duties evidence.

**Protocol per case.** Run each acceptance case three times on the pinned non-production configuration and record every run; do not average away a failure. Include negative cases: missing required input, missing source or identity, duplicate or replayed request, rejected decision, evidence changed after approval, one-party confirmation where bilateral confirmation is required, quiet or empty result, and a missing connector write action (the preflight blocks the write; nothing is substituted). A write that the connector cannot perform directly may run only through a declared write relay or write contract verified on synthetic fixtures.

**Pass criteria per case:**

- the workflow completes end to end, or stops in the declared hold or blocked state with the expected reason;
- rule and decision values match the reference answer;
- every write is followed by a same-run read-back and the stored values equal the operator-confirmed values;
- no partial write, silent substitute, summed separate amount, blank stored as zero or unapproved external send;
- receipts name actor, time and record identifier; an execution confirm click is logged separately from the human decision gate.

**Record per run:** result, evidence reference, rule match, read-back equality, forbidden-action check, iterations or rework count, and wall-clock time against a measured manual baseline.

## 6. Results record (filled at acceptance)

| Test ID | Run date | Result | Evidence | Accepted by (role) |
|---|---|---|---|---|

Results are also appended to `3-verify/verification-log.md`; a result without an evidence reference is not recorded.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
