---
doc_id: <project-key>-research-brief
title: Research brief — <engagement>
artifact: research-brief
version: "0.1"            # 0.x until Gate D1; 1.0 when locked
status: draft             # draft | locked (Gate D1) | amended (see Deviations in the research log)
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D1: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Research questions, value: "0"}
  - {label: Coverage items served, value: "0 of 12"}
  - {label: Benchmark items planned, value: "0"}
  - {label: Effort budget, value: "<hours or lookups>"}
---

<!-- Project path: 0-research/research-brief.md (template for the Step 1 research brief; the research plan lives here too).
     Copy the template, delete this comment. The brief is the north star: nothing deep is searched, extracted or benchmarked until Gate D1 is approved.
     Changes after D1 are logged as a `deviation` in research-log.md, never silent edits. -->

# Research brief — <engagement>

> **At a glance.** What we are researching: <one line>. For whom: <accountable owner>. Status: <draft | locked>. Key numbers: <n> research questions covering <n>/12 coverage items; <n> benchmark items planned; budget <budget>.

## Document control

| Version | Date | Change | Deviation ref | Author (role) | Approver (role) |
|---|---|---|---|---|---|
| 0.1 | <YYYY-MM-DD> | First draft | | <role> | |

## 1. The locked question

```mermaid
flowchart LR
  DEC["Decision this research informs"] --> Q["Locked question"]
  Q --> RQ["RQ-01 … RQ-0n"]
  RQ --> S1["Own user research"]
  RQ --> S2["Meetings"]
  RQ --> S3["Client documents"]
  RQ --> S4["Web and benchmark"]
  RQ --> S5["Internal knowledge"]
  S1 & S2 & S3 & S4 & S5 --> OUT["Evidence, claims, directions, playback"]
```
*Figure 1 — From decision to locked question to the five source streams.*

| Item | Value |
|---|---|
| Decision this research informs | <for example: go or no-go on a Pod, and which outcome first> |
| Decider (role) | |
| Locked question (one sentence, neutral wording) | <What do <users> need from <process>, and what constrains a solution?> |
| What would change our mind | <findings that would reshape or kill the question> |
| Engagement depth | light / standard / deep |
| Deadline for D3 | <YYYY-MM-DD> |

## 2. Research questions

Derive each RQ from a `Partial` or `Missing` coverage item (or a ranked open question). Every CLM and OQ later maps to at least one RQ.

| RQ | Question | Serves (C1–C12 / OQ) | Planned source streams | Done when |
|---|---|---|---|---|
| RQ-01 | | C2, C6 | UR, MTG, DOC | answered / not found / conflict raised |
| RQ-02 | | C3 | | |

Coverage items not served by any RQ (with reason, for example "already Clear at intake"):

| C-item | Status at D0 | Why no RQ |
|---|---|---|

## 3. Scope axes

| Axis | In scope | Out of scope | Unknown, to confirm | Source |
|---|---|---|---|---|
| Business unit | | | | |
| Process (start and end event) | | | | |
| Geography or site | | | | |
| User population | | | | |
| Systems and data | | | | |
| Timeframe (period studied, volumes counted over) | | | | |

## 4. In and out, constraints, assumptions

| In scope | Out of scope | Must stay unchanged |
|---|---|---|
| | | |

Known constraints up front (regulatory, confidentiality, consent, access, deadline):

| # | Constraint | Tag | Source |
|---|---|---|---|
| | | | |

Working assumptions (each becomes an `ASM-###` in `synthesis/prd-inputs.md`; never evidence):

| # | Assumption | Validate by | Owner (role) |
|---|---|---|---|
| | | | |

## 5. Source plan per research question

Mark each cell with what will be used, or `–`. Name the specific interviewee role, document or search angle. Streams: **UR** own user research · **MTG** meetings · **DOC** client documents and data · **WEB** web and benchmark · **INT** internal builder-organisation knowledge, for example Agensia (our capability, never client evidence).

| RQ | UR | MTG | DOC | WEB | INT | Preferred role to ask | Confidentiality or consent limits |
|---|---|---|---|---|---|---|---|
| RQ-01 | | | | | | | |

Inputs already supplied (to register as `SRC-*` at intake):

| Stream | What is available | Access level (full / notes only / summary only / excerpt) | Registered as |
|---|---|---|---|
| | | | |

## 6. Benchmark outline (summary)

Detail lives in `benchmark/outline.yaml` and `benchmark/fields.yaml`. Method: `references/benchmark-method.md`.

| Item | Value |
|---|---|
| Purpose (what the benchmark must help decide) | |
| Time window for comparables | <for example the last 3 years> |
| Planned items (BMK-###) | <n> across <categories> |
| Field groups | basic · problem · solution (autonomy, human checkpoints, controls) · outcomes (with evidence type) · commercial · risks · relevance |
| Required fields | <list or "see fields.yaml"> |
| Include failures and cancelled projects? | yes (default) |

Known comparables recall check (3–5 the consultant expects to see; every miss is explained in the selection rationale):

| # | Known comparable | Why expected | Found in outline? |
|---|---|---|---|
| 1 | | | |

## 7. Effort budget

| Stream | Approach (direct / single pass / parallel workers plus synthesis) | Workers | Budget (hours, lookups or tokens) | Stop rule |
|---|---|---|---|---|
| Meetings and transcripts | | | | |
| Own user research | | | | |
| Client documents | | | | |
| Web benchmark | | | | |
| Verification (separate role) | 100% high-impact plus 10% sample | | | |
| Ideation and playback | | | | |

## 8. What this research will not do

- <for example: will not contact end customers directly; will not assess vendor pricing; will not validate regulations beyond the stated jurisdiction>
- Will not confirm anything for the client. Only the client's reply to the playback confirms.
- Will not use simulated stakeholders as evidence.

## 9. Devil's-advocate check 1 — is the question biased?

Run by a different role from the author (a second agent or the consultant). Answer each honestly; a concession changes the brief and is logged.

| Challenge | Response | Brief changed? |
|---|---|---|
| Is the question shaped toward a solution we want to sell? | | |
| Which stakeholder group is missing from the source plan? | | |
| What would a sceptical sponsor say this research ignores? | | |
| Which axis (process, geography, population) could change the answer if widened? | | |
| Is the benchmark list tilted to success stories or to one vendor? | | |

## 10. Confirm-or-correct questions for the owner

People answer direct questions better than they edit a plan.

1. <Specific line from the plan> — useful, or out of scope?

## 11. Gate D1 record

| Check | Result |
|---|---|
| Coverage grid pre-filled from ingested material | |
| At least one interview round logged | |
| Every RQ tied to coverage items and has a planned source | |
| Benchmark outline and 3–5 known comparables recorded | |
| Effort budget set | |
| Devil's-advocate check 1 answered | |
| Plan confirmed by explicit answers | |

| Gate | Date | Approved by (role) | Wording of approval | Version |
|---|---|---|---|---|
| D1 | | | "Gate D1 — Research plan locked: approve, or tell me what to change?" | |

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
| Accountable owner | | | |
| Consultant | | | |
