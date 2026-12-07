---
artifact: rtm
framework: p2a
doc_id: <CLIENT>-<POD>-RP06
version: "0.1"
status: draft
owner: <delivery lead role>
pod: <pod slug>
gate: {R3: open}
updated: <YYYY-MM-DD>
---

# Requirements Traceability Matrix — <pod>

One atomic requirement per row. Many-to-many links use semicolons. Backward trace (every design element and test points to a REQ) is the evidence against scope creep: a request with no matching baselined REQ is new scope by default.

| NEED | REQ | Statement (short) | Tag | Priority | Story / AC | Design (workflow step, output spec, decision table; make-pod Talent / Workflow / ontology later) | Test IDs | Deliverable | Baseline ver. | Status | CR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NEED-01 | REQ-FR-001 | | OWN | Must | ST-001 / AC-001.1 | WF-001.S1; DOC-01 | EV-001.1a; EV-001.1b | DLV-01 | 1.0 | baselined | |

## Coverage checks (run before R3)

- [ ] Every NEED has ≥ 1 REQ.
- [ ] Every REQ has ≥ 1 AC and ≥ 1 test.
- [ ] Every AC has ≥ 1 positive and ≥ 1 negative test.
- [ ] Every workflow step and output spec points back to a REQ.
- [ ] No test without a REQ (orphan test).
- [ ] No *must* REQ tagged `INF`, `ASM`, `WEB` or `SIM`.

| Check | Result | Exceptions |
|---|---|---|
