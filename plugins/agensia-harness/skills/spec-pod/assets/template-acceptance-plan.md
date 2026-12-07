---
artifact: acceptance-plan
framework: p2a
doc_id: <CLIENT>-<POD>-RP05
version: "0.1"
status: draft
owner: <acceptance authority role>
pod: <pod slug>
gate: {R3: open}
updated: <YYYY-MM-DD>
---

# Acceptance and Evaluation Plan — <pod>

## 1. Acceptance authority and procedure

- Acceptance authority (role, as named in the commercial agreement):
- Review period after delivery: <n> working days; objection method; deemed acceptance: <yes/no, per agreement>
- Acceptance is on objective results below, not general satisfaction.

## 2. Evaluation sets per outcome

| Outcome / story group | Golden-set ID and version | Owner | Cases (target count) | Blind holdout % |
|---|---|---|---|---|

Strata (aligned to make-pod): happy 40% · edge 25% · adversarial 15% · regression 15% · out-of-scope 5%.

## 3. Metrics and thresholds

| Metric | Definition | Target | Floor | Reliability across repeats | Measured on (set + version) |
|---|---|---|---|---|---|
| Task success | | | | | |
| Rule compliance (zero tolerance for safety rules) | | 100% | 100% | | |
| Escalation recall | | | | | |
| Citation validity | | | | | |
| Format / contract validity | | | | | |
| Latency p95 | | | | | |

Thresholds are agreed with the acceptance authority at Gate R3. The owner goal (goal, primary metric, target, floor, margin) is signed separately at make-pod G7.

## 4. Pinned configuration for acceptance

Golden-set version · judge or rubric configuration · model identifier · ontology pack versions (filled at make-pod G8).

## 5. User acceptance testing

Scenarios, participants (roles), environment (non-production), schedule, defect severity scale and what blocks acceptance.

## 6. Results record (filled at acceptance)

| Test ID | Run date | Result | Evidence | Accepted by (role) |
|---|---|---|---|---|
