---
doc_id: <project-key>-harnessability
title: Harnessability audit — <engagement>
artifact: harnessability-audit
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D2: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Score, value: "<n> of 16"}
  - {label: Suggested band, value: "<HL0-HL1 | HL1-HL2 | HL2>"}
  - {label: Suggested tier, value: "<bronze | silver | gold | tbd>"}
---

<!-- Project path: 0-research/synthesis/harnessability.md. Phase 0 of the Agensia Harness Lifecycle (platform-neutral). Method: references/harnessability-and-failure-modes.md.
     This audit measures how well the client's process can be governed by a harness (rules, structure, systems, owners, reversibility).
     It SUGGESTS an expected tier and HL band. It never decides them: harness levels are assigned at design (make-pod G3) and tier follows from them. -->

# Harnessability audit — <engagement>

> **At a glance.** The process scores <n>/16 on eight affordances. Strongest: <affordance>. Weakest: <affordance>. Suggested expected band: <…>, tier: <…> (a suggestion, not a decision). Biggest gap to close first: <…>.

## 1. Result

```mermaid
xychart-beta
  title "Harnessability score per affordance (0-2)"
  x-axis ["Rules", "Inputs", "Systems", "Owners", "Reversible", "Volume", "Data", "Controls"]
  y-axis "Score" 0 --> 2
  bar [1, 2, 1, 2, 0, 2, 1, 1]
```
*Figure 1 — Scores per affordance (sample values; replace with the real scores).*

| Total | Reading | Suggested expected band | Suggested tier |
|---|---|---|---|
| 0–5 | Low harnessability: a Pod can mostly observe and advise; fix gaps first | HL0–HL1 | Bronze if internal |
| 6–10 | Medium: advice solid; preparing actions for approval is possible where rules are written | HL1–HL2 | Silver (HL2 or external client) |
| 11–16 | High: structured enough to prepare actions for approval across steps | HL2 | Silver; Gold only if regulated or public-sector |

Hard caps override the score: new Pods launch at HL0–HL2; irreversible, financial, legal, clinical or personnel actions never exceed HL2; a missing written rule limits that step to advice.

## 2. Scores

Score 0, 1 or 2 per affordance, each with evidence (CLM ids). No evidence means the score is 0 and the gap is an open question.

| # | Affordance | 0 | 1 | 2 | Score | Evidence (CLM) |
|---|---|---|---|---|---|---|
| A1 | Written, testable rules | Rules live in heads | Documented but vague or out of date | Written, versioned, testable (thresholds, tables) | | |
| A2 | Structured inputs | Free text, scans, chat | Mixed | Forms, fields, standard documents | | |
| A3 | Systems of record with APIs or connectors | Spreadsheets, email, no access | System exists, access limited | System of record with API, export or connector | | |
| A4 | Clear accountable owners | Nobody owns the outcome | Owner exists, authority unclear | Named role with decision rights and an escalation path | | |
| A5 | Reversibility of actions | Mostly irreversible or consequential | Mixed, rollback manual | Mostly reversible with a known rollback | | |
| A6 | Volume and repetition | Rare, one-off cases | Moderate, varied | Frequent, repeatable, enough cases to test | | |
| A7 | Data quality and classification | Unknown quality, unclassified | Known issues, partly classified | Good quality, classified, access-controlled | | |
| A8 | Existing controls | None | Informal checks | Segregation of duties, approvals, audit trail | | |
| | **Total** | | | | **/16** | |

## 3. Per-step view (optional)

| Process step | Rules (A1) | Inputs (A2) | System (A3) | Reversible (A5) | Expected HL for this step (suggestion) | Why |
|---|---|---|---|---|---|---|

## 4. Baseline metrics

What exists today, measured, so later improvement can be shown.

| KPI | Baseline value | Unit | Period measured | Method | Source (CLM) | If none: why, and how to get one |
|---|---|---|---|---|---|---|
| KPI-… | | | | | | |

## 5. Gaps that would change the suggestion

| Gap | Affects | If closed, the band could rise to | Owner (role) | OQ |
|---|---|---|---|---|

## 6. Link to failure modes

Failure modes found for the weak affordances are in `synthesis/failure-modes.md`: <FM ids>.

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
