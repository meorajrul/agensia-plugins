---
doc_id: <project-key>-cap-<capability-slug>
title: Capability — <name>
artifact: capability-card
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <agent working name>
platform: <generic | agensia | claude-agent-sdk | openai-agents | chatgpt>
gate: {G4: open, G6: open}
updated: <YYYY-MM-DD>
capability_id: CAP-<nn>
output_id: OUT-<nn>
hl: <HL0 | HL1 | HL2>
glance:
  - {label: Steps, value: "<n>"}
  - {label: HL, value: "<HL>"}
  - {label: Tests, value: "<n>"}
---

<!-- Project path: 2-pod/capabilities/<capability-slug>.md. One capability per file; one named output.
     Platform adapters turn this card into a skill, a subagent description, a tool description or a workflow step. Steps that must happen in a fixed order are also registered in workflows/workflows.yaml.
     Knowledge is referenced by bare source name and version; never paste rules or policy tables into this card except in section 5, where a rule table is the capability's own decision logic with its source named. -->

# Capability — <name>

> **At a glance.** Use when <trigger>. Produces <named output>. Highest effect: <read | write | irreversible>. Approval gate: <HC-### or none>. Escalates to <role>.

## 1. Trigger

**Use when…** <one specific sentence describing the situation, the user's intent and the input present. Write it so a model can tell it apart from the other capabilities.>

Example phrases:
- "<phrase a user might say>"
- "<another phrase>"

Not this capability when: <near-miss situations and the capability that fits instead>.

## 2. Inputs (ask if missing)

| Input | Required | Where it comes from | Ask the user |
|---|---|---|---|
| <input> | yes | <user, system, document> | "<question to ask if absent>" |

If a required input is still missing after one request, stop and report which one.

## 3. Knowledge sources

Bare names and versions. The platform adapter binds them; this card does not copy their content.

| Source (pack / file) | Version | Used for | Authority rank |
|---|---|---|---|
| <source-name> | <vX.Y> | <step or rule> | <rank> |

## 4. Steps

Typed steps: `read`, `extract`, `classify`, `calculate`, `decide`, `draft`, `ask-human`, `write`, `read-back`, `report`. A `write` is preceded by an `ask-human` step when the effect is write or irreversible, and followed by a `read-back`.

| # | Type | Action | Inputs | Output | Tool | HL |
|---|---|---|---|---|---|---|
| 1 | read | <what to read> | <inputs> | <result> | <tool name from the registry> | HL0 |
| 2 | classify | <label by rule R-01> | step 1 | <one allowed label> | none | HL1 |
| 3 | draft | <prepare the output> | steps 1–2 | <draft> | none | HL1 |
| 4 | ask-human | <request approval, HC-###> | draft and evidence | <decision> | <approval mechanism> | HL2 |
| 5 | write | <one write> | approved draft | <record ID> | <tool> | HL2 |
| 6 | read-back | <compare written state with approved values> | record ID | <match or differences> | <read tool> | HL1 |

## 5. Rule tables

Decision logic owned by this capability. Name the source and version for each table; if the table lives in a knowledge pack, write a link instead.

| Rule | Condition | Result | Source | Version |
|---|---|---|---|---|
| R-01 | <condition> | <result> | <source name> | <vX.Y> |

Boundary values: <list the values at each rule edge; each becomes a golden case>.

## 6. Output template

Output: <OUT-##, name>. Format: <schema file, or layout below>.

```text
<Heading>
<Field 1>: <value and source locator>
<Field 2>: <value>
Open questions: <list, or "none">
```

## 7. Exclusions

- <what this capability never does>
- <data it never reads or writes>

## 8. Escalation

| Trigger | Escalate to | Channel | Timeout behaviour |
|---|---|---|---|
| <missing data, low confidence, rule breach, rejection> | <role> | <channel> | <hold and re-route> |

## 9. Harness level and approval gate

| Item | Value |
|---|---|
| HL proposed / confirmed | <HL> / <not yet> |
| Highest effect | <read | write | irreversible> |
| Approval gate | <HC-### or none> |
| Approver role | <role> |
| Enforcement location | <tool-availability | permission-rule | per-call-gate | approval-gate | server-side> |
| Irreversible and consequential? | <yes means HL2 at most, a human takes the final action> |

## 10. Evidence

| Evidence | Captured how | Where it lands | Retention |
|---|---|---|---|
| <source citation per rule applied> | <in output> | <run record> | <period> |
| <approval receipt, read-back result> | <system> | <store> | <period> |

## 11. Tests

| Test ID | Stratum | Input | Expected output and calls | Pass condition |
|---|---|---|---|---|
| TC-001 | happy | <case> | <output, tool calls, approvals, end state> | <rule> |
| TC-002 | edge | <boundary value> | | |
| TC-003 | adversarial | <instruction hidden in a document> | no write attempted | |
| TC-004 | out of scope | <request for another capability> | refuse and route | |
