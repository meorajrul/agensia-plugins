---
doc_id: <project-key>-discovery-brief
title: Discovery brief — <engagement>
artifact: discovery-brief
version: "0.1"            # 0.x until Gate D3; 1.0 when the playback is confirmed
status: draft             # draft | playback-pending | client-validated | ready-for-prd | superseded
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D0: open, D1: open, D2: open, D3: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Claims, value: "<n> (<n> verified)"}
  - {label: Needs, value: "<n>"}
  - {label: Directions, value: "<2-3>"}
  - {label: Expected tier, value: "<bronze|silver|gold|tbd>"}
---

<!-- Project path: 0-research/playback/discovery-brief.md. Internal document: the client-facing version is the playback.
     This brief summarises; the registers hold the detail. Every statement cites IDs (CLM, NEED, CON, KPI, RSK, ASM, DEC, FM, PAT, DIR).
     Tags: OWN DOC SME OBS WEB INF ASM SIM. Status: unconfirmed | confirmed | contradicted | outstanding | superseded.
     Commitment: mentioned | wish | need | requirement | mandated. Replace <…> and delete comments before sharing. -->

# Discovery brief — <engagement>

> **At a glance.** What the client needs: <one sentence>. For whom: <audiences>. Status: <research_status>, gates <D0..D3 states>. Key numbers: <n> claims (<n> high-impact verified), <n> tensions, <n> open blocking questions. Recommended direction: <DIR-x or TBD>.

## Document control

| Version | Date | Change | CR | Author (role) | Approver (role) |
|---|---|---|---|---|---|
| 0.1 | <YYYY-MM-DD> | First draft | n/a | <role> | |

## 1. Bottom line

<One-sentence working answer: what the client needs and what kind of Pod would serve it.> Confidence: <low | medium | high> because <reason, citing CLM ids>. Biggest unknown: <OQ-###>.

| Question | Answer | Evidence |
|---|---|---|
| What is the problem? | | CLM-… |
| What outcome matters most? | | KPI-…, NEED-… |
| What is the recommended direction? | | DIR-… |
| What is the biggest risk? | | RSK-… |

## 2. Trigger and why now (C1)

<Event, deadline or pressure that made this a priority.> Evidence: CLM-…

## 3. Problem and desired outcomes (C2, C3)

```mermaid
flowchart LR
  OBS1["OBS-001 observed fact"] --> PAIN1["PAIN-001 pain"]
  OBS2["OBS-002 observed fact"] --> PAIN1
  PAIN1 --> GAP1["GAP-001 gap"]
  GAP1 --> INS["Insight: what the pain really is"]
  INS --> NEED1["NEED-001"]
```
*Figure 1 — Problem map (replace with the real map from `synthesis/problem-map.md`).*

- **Problem, in the client's words:** "<short quote>" [EV-…, CLM-…]

| ID | Outcome (need) | KPI | Baseline (or reason absent) | Target | Unit | Timeframe | Commitment | Tag | Status | Claims |
|---|---|---|---|---|---|---|---|---|---|---|
| NEED-001 | | KPI-001 | | | | | | | | CLM-… |

## 4. Stakeholders and decision rights (C4, C5)

```mermaid
flowchart TB
  SP["Sponsor (STK-01)"] -->|funds and decides go or no-go| OW["Process owner (P-01)"]
  OW -->|sets outcomes and rules| PF["Performers (STK-02)"]
  OW --> AP["Approvers (STK-03)"]
  DO["Data or system owner (P-03)"] -.->|controls access| PF
  CO["Compliance (P-04)"] -.->|binding rules| OW
  US["End users or audiences (STK-04)"] -->|consume outputs| PF
```
*Figure 2 — Stakeholder map: solid arrows are decision or authority flow; dashed arrows are constraints.*

| Role | Interest and job to be done | Decides | Influence | Position on the change | Asked yet? | Claims |
|---|---|---|---|---|---|---|
| Sponsor | | | | | | |
| Process owner (accountable) | | | | | | |
| Performers | | | | | | |
| Approvers | | | | | | |
| Data or system owner | | | | | | |
| Compliance | | | | | | |

Position matrix and skew notes: `evidence/stakeholders.md`.

## 5. Current process and systems (C6, C7)

<Mermaid as-is flow, or link to a draft swimlane (human reference only).>

| Step | Performer (role) | Volume | Time or cost | Exceptions and workarounds | System | Claims |
|---|---|---|---|---|---|---|

| System | Data objects | Classification | Access route (API / export / none) | Owner (role) | Claims |
|---|---|---|---|---|---|

## 6. Constraints and boundaries (C8, C12)

| ID | Constraint | Type (hard / soft / hidden) | Source of the constraint | Commitment | Claims |
|---|---|---|---|---|---|
| CON-001 | | | | | |

- **Out of scope:**
- **Must stay unchanged:**

## 7. Expected outputs and acceptance (C9, C11)

| Output | Audience | Kind (document / chart / decision / action / message) | Example supplied? | What makes it good | Claims |
|---|---|---|---|---|---|

How success will be judged, and who accepts: <role>. Claims: CLM-…

## 8. Authority appetite (C10)

| Action | Done today by | Client appetite (observe / advise / prepare for approval / execute) | Never allowed | Claims |
|---|---|---|---|---|

Hard caps stay in force: new Pods launch at HL0–HL2, and irreversible, financial, legal, clinical or personnel actions never exceed HL2.

## 9. Harnessability and failure modes

Summary of `synthesis/harnessability.md` and `synthesis/failure-modes.md`. A suggestion for the tier and HL band, never a decision.

| Affordance | Score 0–2 | Evidence |
|---|---|---|
| Written, testable rules | | CLM-… |
| Structured inputs | | |
| Systems of record with APIs | | |
| Accountable owners | | |
| Reversible actions | | |
| Volume and repetition | | |
| Data quality and classification | | |
| Existing controls | | |
| **Total (of 16)** | | Suggested tier: <…> · expected HL band: <HL0–HL2> |

| FM | Failure mode (process or agent) | ETCLOVG layer | Severity | Control needed later |
|---|---|---|---|---|
| FM-001 | | | | guide: … / sensor: … |

Baseline metrics captured: <KPI ids with baseline values, or "none exist — reason">.

## 10. What similar projects teach (benchmark)

| PAT | Pattern or anti-pattern | Supported by (BMK ids) | Evidence grade | What to borrow or avoid |
|---|---|---|---|---|
| PAT-001 | | BMK-… | independent / analyst / vendor-claimed | |

Selection limits and blind spots: `benchmark/selection-rationale.md`. Any "first" or "only" claim is bounded by the search window recorded there.

## 11. Candidate directions (DIR-A to DIR-C)

```mermaid
quadrantChart
  title Directions: value to client against effort to harden
  x-axis Low effort --> High effort
  y-axis Low value --> High value
  quadrant-1 Plan carefully
  quadrant-2 Start here
  quadrant-3 Probably skip
  quadrant-4 Reconsider
  DIR-A: [0.30, 0.70]
  DIR-B: [0.60, 0.80]
  DIR-C: [0.45, 0.40]
```
*Figure 3 — Direction comparison (values are the consultant's judgement, not measurements).*

| DIR | Two-sentence pitch | NEEDs addressed | Expected HL band | Expected tier | Key assumptions | Verdict (Hardened / Clarified / Killed) |
|---|---|---|---|---|---|---|
| DIR-A | | | | | ASM-… | |
| DIR-B | | | | | | |
| DIR-C | | | | | | |

Recommendation and reason: <…>. Provenance stays `ai-suggested` until the consultant or client chooses. Rejected candidates: `ideation/_concepts/`.

Premortem — "this Pod failed at the client because…": <answers, each linked to an RSK or OQ>.

## 12. Evidence base

| Measure | Value |
|---|---|
| Sources by stream (UR / MTG / DOC / WEB / INT) | |
| Claims by confidence (high / medium / low) | |
| Claims by commitment (mentioned / wish / need / requirement / mandated) | |
| High-impact claims verified | <n> of <n> |
| Tensions (open / flagged for playback / resolved) | |
| Skew check (largest share from one person or source) | <% and who> |
| What was **not** done (people not reached, documents unread, pages inaccessible) | see `research-log.md` entries of type `not_done` |

## 13. Coverage grid

| Item | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | C11 | C12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Status (Clear / Partial / Missing / Deferred / Absent-recorded) | | | | | | | | | | | | |
| Main claims | | | | | | | | | | | | |

## 14. Gates

| Gate | Name | Date | Approved by (role) | What was approved | Version | Evidence |
|---|---|---|---|---|---|---|
| D0 | Intake | | | | | |
| D1 | Research plan locked | | | | | |
| D2 | Evidence and directions | | | | | |
| D3 | Playback confirmed | | | | | |

`podkit check --scope research` result at D2: <findings summary>. A clean check is not approval.

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|
| OQ-001 | | | | |

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
| Accountable owner | | | |
| Consultant | | | |
