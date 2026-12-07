---
doc_id: <project-key>-directions
title: Candidate directions — <engagement>
artifact: directions
version: "0.1"
status: draft             # draft | chosen
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D2: open, D3: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Directions, value: "<2-3>"}
  - {label: Rejected candidates, value: "<n> in _concepts"}
  - {label: Chosen, value: "<DIR-x or not yet>"}
---

<!-- Project path: 0-research/ideation/directions.md. Method: references/ideation-directions.md.
     `DIR-A`, `DIR-B`, `DIR-C` blocks are parsed by `podkit index` / `podkit check` (rule R012: exactly 2 or 3 at D2 and D3).
     A direction is a PROPOSAL. It never goes into claims.md and never becomes a finding. It stays `provenance: ai-suggested` until the consultant or client chooses it.
     Every rejected candidate goes to 0-research/ideation/_concepts/ with its kill reason, so it can be recombined later.
     The worked example is in an HTML comment: copy it, do not uncomment it. -->

# Candidate directions — <engagement>

> **At a glance.** From <n> raw candidates, <n> were killed (see `_concepts/`). <2–3> remain: <DIR-A name>, <DIR-B name>, <DIR-C name>. Recommended: <DIR-x> because <reason>. Chosen by the client: <not yet | role and date>.

## Document control

| Version | Date | Change | Author (role) | Approver (role) |
|---|---|---|---|---|
| 0.1 | <YYYY-MM-DD> | First draft | <role> | |

## 1. Comparison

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
*Figure 1 — Direction comparison (judgement values, not measurements; replace the sample points).*

| | DIR-A | DIR-B | DIR-C |
|---|---|---|---|
| Pitch (short) | | | |
| NEEDs served | | | |
| Hard constraints respected | | | |
| Expected HL band | | | |
| Expected tier | | | |
| Smallest pilot | | | |
| Strongest objection | | | |
| Verdict | Hardened / Clarified / Killed | | |
| Evidence grade of the assumptions it rests on | | | |

Recommendation and reason: <…>. Choice recorded in `playback/validation-log.md`.

## 2. Selection funnel

| Stage | Count | Note |
|---|---|---|
| Raw directions diverged (8–15) | | lenses used: |
| Killed by criteria | | each in `_concepts/` with reason |
| Remaining (2–3) | | |
| Premortem run | yes / no | RSK and OQ items raised: |

Kill criteria applied: no two-sentence pitch; fewer than two NEEDs; violates a hard CON; depends on a contradicted or superseded CLM; not deliverable on the Agensia platform; no beneficiary; would need above HL2 for a new Pod.

## 3. Fields

| Key | Required | Meaning |
|---|---|---|
| `pitch` | yes | Two sentences: who gets what outcome, and by which kind of Pod |
| `needs` | yes | `[NEED-…]` (two or more) |
| `assumptions` | yes | `[ASM-…]` it rests on |
| `kill_evidence` | yes | What finding would make us drop it (disconfirming evidence) |
| `pilot` | yes | Smallest pilot shape: scope, users, duration, success measure |
| `provenance` | yes | `ai-suggested` · `consultant-chosen` · `client-chosen` |
| `constraints` | no | `[CON-…]` respected |
| `kpis` | no | `[KPI-…]` moved |
| `patterns` | no | `[PAT-…]` borrowed or avoided |
| `believe` | no | What we would need to believe for this to work |
| `objection` | no | Strongest objection |
| `response` | no | Response to it |
| `risks` | no | `[RSK-…]` |
| `hl_band` | no | Expected HL band (a suggestion; HL0–HL2 for a new Pod) |
| `tier` | no | Expected tier (suggestion) |
| `harnessability` | no | Score and weak affordances from the audit |
| `verdict` | no | `Hardened` (survived attack) · `Clarified` (sharpened, open points remain) · `Killed` |

## 4. Register

<!-- Worked example (copy and edit; do not uncomment):

## DIR-A: Exception triage assistant
- pitch: An assistant prepares each invoice exception with the matching evidence and a recommended route for the approver. The approver decides; nothing is posted without them.
- needs: [NEED-002, NEED-004]
- constraints: [CON-001, CON-003]
- kpis: [KPI-001]
- patterns: [PAT-002, PAT-005]
- assumptions: [ASM-003]
- believe: Matching rules can be written down; the ERP exposes the purchase order and receipt data.
- kill_evidence: Exceptions turn out to be mostly missing goods receipts that no document shows.
- objection: Approvers may rubber-stamp recommendations.
- response: Sample audits and a rejection-rate sensor; the Pod shows evidence, not a verdict.
- risks: [RSK-004]
- pilot: One supplier category, one approver team, six weeks, measure exception clearing time.
- hl_band: HL1-HL2
- tier: silver
- harnessability: 11 of 16; weak on data quality
- provenance: ai-suggested
- verdict: Clarified
-->

## 5. Stress test

| Direction | Premortem: "it failed at the client because…" | Becomes | Devil's-advocate check 2 result |
|---|---|---|---|
| DIR-A | | RSK-… / OQ-… | |

Devil's-advocate check 2 (cherry-picking, confirmation bias, false independence, loudest-stakeholder bias, alternative explanations, "remove the strongest source"):

| Challenge | Response | Direction changed? |
|---|---|---|

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
| Accountable owner (choice of direction) | | | |
