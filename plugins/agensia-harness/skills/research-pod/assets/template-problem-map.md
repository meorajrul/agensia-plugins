---
doc_id: <project-key>-problem-map
title: Problem map — <engagement>
artifact: problem-map
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D2: open}
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/synthesis/problem-map.md.
     OBS, PAIN and GAP are map-local labels used only on this page. They are tables, not registers, and are never cited by the PRD: cite the CLM ids underneath them.
     Every OBS row cites at least one CLM (and through it, EV and SRC). Insights are ours and are labelled `INF` until the client confirms them. -->

# Problem map — <engagement>

> **At a glance.** <n> observations lead to <n> pains and <n> gaps, which we read as <n> insights. The biggest pain by frequency or cost: <PAIN-###>. Unconfirmed insights: <n>.

## 1. The map

```mermaid
flowchart LR
  subgraph Observations
    O1["OBS-001: <what was seen or said>"]
    O2["OBS-002: <…>"]
    O3["OBS-003: <…>"]
  end
  subgraph Pains_and_gaps
    P1["PAIN-001: <who hurts and how>"]
    G1["GAP-001: <what is missing: rule, data, tool, owner>"]
  end
  subgraph Insights
    I1["INS-001: <what the pain really is> (INF)"]
  end
  O1 --> P1
  O2 --> P1
  O3 --> G1
  P1 --> I1
  G1 --> I1
  I1 --> N["NEED-001 (see prd-inputs)"]
```
*Figure 1 — From observation to pain or gap to insight to need. Replace the sample nodes; keep every arrow traceable to CLM ids in the tables below.*

## 2. Observations

| OBS | What was observed or said | Process step | Claims | Tag | Status |
|---|---|---|---|---|---|
| OBS-001 | | | CLM-… | | |

## 3. Pains and gaps

| ID | Kind (pain / gap) | Who is affected (role) | Frequency or size | Cost (time, money, risk) | From OBS | Claims | Confirmed by client? |
|---|---|---|---|---|---|---|---|
| PAIN-001 | pain | | | | OBS-… | CLM-… | |
| GAP-001 | gap (rule / data / tool / owner / control) | | | | | | |

## 4. Insights

| INS | Insight (what the pains and gaps add up to) | Rests on | Alternative explanation | Tag | Becomes |
|---|---|---|---|---|---|
| INS-001 | | PAIN-…, GAP-… | | INF | NEED-… (after confirmation) |

## 5. Root-cause check

Ask "why" until the cause is something the client controls. Stop when it is a rule, a data fact, a system limit or a decision.

| Pain | Why 1 | Why 2 | Why 3 | Root (rule / data / system / owner / skill) | Claims |
|---|---|---|---|---|---|

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
