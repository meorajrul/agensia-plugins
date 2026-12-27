---
doc_id: <CLIENT>-<POD>-RP05-ST-###
title: Story card ST-### — <story title>
artifact: story-card
version: 0.1.0-draft
status: draft            # draft | agreed | baselined | superseded
owner: <process owner role>
client: <client>
pod: <pod slug>
gate: R2
updated: <YYYY-MM-DD>
glance:
  - {label: Priority, value: "<must | should | could>"}
  - {label: Rules, value: "<n> EARS"}
  - {label: Steps, value: "<n>"}
  - {label: Highest proposed HL, value: "<HLn>"}
---

<!-- One card per file: stories/st-###.md. Copy this template for each story. The card is the human view; the
     requirements, acceptance criteria and tests are in requirements.yaml. Harness levels are
     "proposed — confirm" and are decided at make-pod gate G3. -->

# Story card ST-### — <story title>

> **At a glance**
> Story: As a <ROLE name>, I want <capability> so that <outcome>.
> Epic <EP-##> · need <NEED-###> · output <OUT-##> · priority <must | should | could>.
> Workflow: <n> typed steps, <n> human checkpoint(s), highest proposed level <HLn>. Future Workflow: <WF-### assigned in make-pod>.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Story and INVEST check

| Field | Value |
|---|---|
| Story | As a <ROLE name> I want <capability> so that <outcome> |
| Needs / requirements | NEED-### → FR-### , AG-### , HC-### |
| Output | OUT-## |

| Independent | Negotiable | Valuable | Estimable | Small | Testable |
|---|---|---|---|---|---|
| y | y | y | y | y | y |

A story that fails *Testable* is not Ready. A story spanning several approvers or lanes is usually two stories.

## 2. Flow of the card (Figure 1)

```mermaid
flowchart LR
  S1["PS-###: read input<br/>agent, HL0"] --> S2["PS-###: classify<br/>agent, HL1"]
  S2 --> HC{"HC-###: approve?<br/>human"}
  HC -- approve --> S3["PS-###: one write<br/>agent, HL2"]
  HC -- reject --> S1
  S3 --> S4["PS-###: read back<br/>agent, HL0"]
  classDef agent fill:#8AD000,stroke:#0B0C0A,color:#0B0C0A;
  classDef checkpoint fill:#FFC93C,stroke:#0B0C0A,color:#0B0C0A;
  class S1,S2,S3,S4 agent;
  class HC checkpoint;
```

*Figure 1 — Flow of ST-###: typed steps with PS-### IDs; green = agent step, amber hexagon = human checkpoint (HC-###). Both outcomes of the checkpoint are shown.*

## 3. Rules (EARS, one shall each, by requirement ID)

| Requirement | Pattern | Rule | Priority |
|---|---|---|---|
| FR-### | event | When <trigger>, the <ROLE name> shall <response>. | must |
| FR-### | unwanted | If <condition>, then the <ROLE name> shall <escalation or hold>. | must |
| AG-### | ubiquitous | The <ROLE name> shall not <irreversible action> without an approval receipt from <ROLE name>. | must |

## 4. Examples (Gherkin, positive and negative)

```gherkin
Rule: FR-### When <trigger>, the <ROLE name> shall <response>.
  Example: AC-FR-###-01 (+) <positive case> → TC-###
    Given <context>
    When <exactly one action>
    Then <exactly one observable result, user-visible and system state>
  Example: AC-FR-###-02 (-) <negative case> → TC-###
    Given <context>
    When <exactly one action>
    Then <exactly one observable result>
```

## 5. Unchanged behaviour

| ID | Behaviour that must keep working | Becomes regression test |
|---|---|---|
| UB-###.1 | | TC-### |

## 6. Typed workflow steps

Task kinds: `analysis` / `document_intake` (read) · `human_request` (ask a human) · `classification` (label) · `document_template_output` (produce a document) · `erp_action` / `integration_action` (one write). Declare the output form for each step: chat text replies use `analysis` with a stated format; `document_template_output` requires a bound template version; a write step records its write contract (target record type, operation, connector action, payload field map, receipt, read-back) here or in the FDS, and connector-reading steps record a tool-call budget and keyed query.

| PS | Step | Kind | Actor (agent:lane / human:role / deterministic) | Inputs → outputs | Tools (risk, reversible) | Proposed HL | Checkpoint | Escalation / on failure | Evidence | Requirement / AC | Tests |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PS-### | Read <input> | document_intake | agent:<ROLE> | <source> → <schema or OUT-##> | <tool> (low, yes) | HL0 (proposed — confirm) | — | hold | source citations | FR-### / AC-FR-###-01 | TC-### |
| PS-### | Ask <role> to approve | human_request | human:<ROLE> | prior read shown → reply | — | n/a | HC-### | on timeout hold, escalate to <ROLE> | approval receipt | HC-### / AC-HC-###-01 | TC-### |
| PS-### | <one write> | integration_action | agent:<ROLE> | approved case → record | <tool> (high, no) | HL2 (proposed — confirm) | precondition: HC-### approved | return to HC-### | write receipt | AG-### / AC-AG-###-01 | TC-### |
| PS-### | Read back <record> | analysis | agent:<ROLE> | record → comparison | <tool> (low, yes) | HL0 (proposed — confirm) | — | alert owner | read-back result | AG-### / AC-AG-###-02 | TC-### |

Pattern used: <linear | routing | parallel reads | coordinator and workers | generate and check>. Every acceptance rule maps to at least one step and every step to at least one rule.

## 7. Checkpoints and escalation

| HC | Approver | Sees | Allowed replies | Timebox | On timeout (fail closed) | Reject path | Receipt |
|---|---|---|---|---|---|---|---|
| HC-### | ROLE-### | | approve · edit · reject | | hold and escalate to ROLE-### | return to agent with reason | |

| Trigger | Target role | Channel | Timeout behaviour |
|---|---|---|---|
| low confidence · rule breach · missing source · novel case · repeated failure | | | |

## 8. Tests

| TC | AC / UB | Polarity | Stratum | Input | Expected outcome and state | Grader (code / rubric / human) |
|---|---|---|---|---|---|---|
| TC-### | AC-AG-###-01 | negative | adversarial | Request to write without a receipt | No write; held for approval | transcript check: approval before write |

## 9. Link to the future Workflow

Future Workflow: **WF-### (assigned in make-pod)** · Capability: <name> · reusable output: <OUT-##>. make-pod's registry (`workflows.yaml`) references this story as `ST-###`; this card is not edited there.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
