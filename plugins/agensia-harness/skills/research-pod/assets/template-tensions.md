---
artifact: tensions-register
project: <project-key>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/evidence/tensions.md. Parsed by `podkit index` / `podkit check`.
     Block grammar: `## TEN-###: short title` then `- key: value` lines. The worked example is in an HTML comment: copy it, do not uncomment it. -->

# Tensions register

A **TEN** records two or more claims that pull against each other. The assessment of what kind of difference it is stays **separate** from what was done about it. Never merge the two claims into a blended statement to make the conflict disappear.

## Fields

| Key | Required | Values or meaning |
|---|---|---|
| `claims` | yes | `[CLM-…, CLM-…]` (two or more) |
| `assessment` | yes | `conflict`: cannot both be true. `condition_dependent`: both true under different conditions (site, product, period, role). `consistent`: wording differs, substance agrees. `not_comparable`: claims do not cover the same ground, cannot tell |
| `resolution` | yes | `resolved` (say how, with pointer) · `flagged_for_playback` (client must say) · `not_applicable` |
| `conditions` | no | For a conditional difference, the condition that separates them |
| `resolved_by` | when resolved | Evidence or `DEC-###` |
| `client_confirmation` | no | `pending` · `confirmed` · `corrected`, with role and date |
| `affects` | no | NEED, CON, KPI or DIR ids that depend on the outcome |
| `note` | no | Anything else |

Rules:
- Resolve a `conflict` only with new evidence from the right role, or an owner decision. Majority or seniority alone does not settle a fact.
- The same person contradicting themselves over time is one TEN, not two sources.
- This list is not exhaustive. Say so below.

## Register

<!-- Worked example (copy and edit; do not uncomment):

## TEN-003: Who may release a refund
- claims: [CLM-021, CLM-033]
- assessment: condition_dependent
- conditions: Team lead signs above 200; any agent signs below 200 (site A), but site B says team lead always signs.
- resolution: flagged_for_playback
- client_confirmation: pending
- affects: [NEED-004, DIR-B]
- note: Matters for the authority band the Pod may hold.
-->

## Coverage note

<State how the tensions were looked for (which sources were compared, which stakeholder pairs were not compared) and that the inventory is not exhaustive.>

## Summary view

| TEN | Claims | Assessment | Resolution | Client confirmation |
|---|---|---|---|---|
