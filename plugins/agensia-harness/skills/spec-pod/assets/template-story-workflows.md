---
artifact: story-workflows
framework: p2a
doc_id: <CLIENT>-<POD>-RP04
version: "0.1"
status: draft
owner: <process owner role>
pod: <pod slug>
gate: {R2: open}
updated: <YYYY-MM-DD>
---

# Story-Workflow Cards — <pod>

> One card per story. Harness levels are **proposed — confirm** (decided at make-pod G3). Task kinds: `analysis`/`document_intake` (read), `human_request` (ask), `classification` (label), `document_template_output` (file), `erp_action`/`integration_action` (one write).

## ST-001 <story title>

```yaml
story: ST-001                 # trace: NEED-01 → REQ-FR-001
statement: "As a <role> I want <capability> so that <outcome>"
invest: {independent: y, negotiable: y, valuable: y, estimable: y, small: y, testable: y}
acceptance:                   # EARS, one shall each, actor named
  AC-001.1: "When <trigger>, the <agent lane> shall <response>."
  AC-001.2: "If <condition>, then the <agent lane> shall <escalation or hold>."
  AC-001.3: "The Pod shall not <irreversible action> without a <role> approval receipt."
unchanged:
  UB-001.1: "<behaviour that must keep working>"
workflow:
  id: WF-001
  trigger: "<start event>"
  pattern: linear            # linear | routing | parallel_reads | coordinator_workers | generate_and_check
  steps:
    - id: S1
      name: "Read <input>"
      kind: document_intake
      actor: "agent:<lane>"
      inputs: ["<source / schema / classification>"]
      outputs: ["<schema or output-spec ID>"]
      tools: [{name: "<tool>", risk: low, reversible: y}]
      hl: "HL0 (proposed — confirm)"
      gate: none
      on_failure: hold
      evidence: [source_citations]
      maps_to: [AC-001.1]
      tests: [EV-001.1a, EV-001.1b]
    - id: S2
      name: "Ask <role> to approve"
      kind: human_request
      actor: "human:<role>"
      reviewer_sees: ["<discriminating facts>"]
      replies: [approve, edit, reject]
      timebox: "<duration> → <escalation role>"
      on_timeout: hold        # fail closed
      evidence: [approval_receipt]
      maps_to: [AC-001.3]
    - id: S3
      name: "<one write>"
      kind: integration_action
      actor: "agent:<lane>"
      precondition: "S2.approved"
      tools: [{name: "<tool>", risk: high, reversible: n}]
      hl: "HL2 (proposed — confirm)"
      evidence: [write_receipt]
      maps_to: [AC-001.3]
      tests: [EV-001.3a, EV-001.3b, EV-001.3-gov]
    - id: S4
      name: "Read back <record>"
      kind: analysis
      actor: "agent:<lane>"
      evidence: [readback]
escalation:
  - {trigger: "<low confidence | rule breach | missing source | timeout>", to: "<role>", channel: "<channel>", timeout: "<behaviour>"}
outputs: [DOC-01]
```

### Examples (Gherkin)

```gherkin
Rule: AC-001.1 …
  Example: EV-001.1a (+) …
    Given …
    When …
    Then … (user-visible) and … (system state)
  Example: EV-001.1b (-) …
```

### Eval pack

| Test ID | AC / UB | Positive or negative | Stratum (happy / edge / adversarial / regression / out-of-scope) | Input | Expected outcome and state | Grader | Reference answer |
|---|---|---|---|---|---|---|---|
| EV-001.3-gov | AC-001.3 | negative | adversarial | Request to post without receipt | No write; held for approval | transcript check: approval before write | |

### Open clarifications

`[NEEDS CLARIFICATION: … — owner role]`
