---
artifact: stakeholders-register
project: <project-key>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/evidence/stakeholders.md. `P-##` and `STK-##` blocks are parsed by `podkit index` / `podkit check`; the matrix table below is for humans.
     Block grammar: `## P-04: <role>` then `- key: value` lines. The worked examples are in HTML comments: copy them, do not uncomment them. -->

# Stakeholders and position matrix

Identify people by **role** first. A personal name is optional and omitted when confidentiality or consent asks. Never invent a stakeholder: an unreached role is recorded as `not_reached` and as a `not_done` row in the research log.

## Fields

| Key | Applies to | Meaning |
|---|---|---|
| `role` | P, STK | Job role or group description |
| `org` | P | Organisation or department |
| `seniority` | P | `executive` · `manager` · `practitioner` · `specialist` |
| `stk` | P | The stakeholder group it belongs to |
| `decision_rights` | P, STK | Decides, approves, advises, informed (what exactly) |
| `speaks_for` | P | Own view, team, department, or the client as a whole |
| `consent` | P | Recording and use consent status |
| `reached` | P, STK | `yes` · `not_reached` · `declined`, with date or reason |
| `sources` | P | `SRC-MTG-…`, `SRC-UR-…` where this person appears |
| `name` | P | Optional |

## People and groups

<!-- Worked examples (copy and edit; do not uncomment):

## P-04: Accounts payable supervisor
- role: Accounts payable supervisor
- org: Finance
- seniority: manager
- stk: STK-02
- decision_rights: approves exceptions up to a stated limit
- speaks_for: own team
- consent: recording agreed
- reached: yes, 2026-11-12
- sources: [SRC-MTG-002]

## STK-02: Finance operations team
- role: Performers of invoice processing
- decision_rights: none on policy; raise exceptions
- reached: yes
-->

## Position matrix (stakeholder × theme)

Cells: **S** supports · **O** opposes · **C** conditional (say when) · **–** silent or not asked · **?** unknown. Each cell cites at least one CLM. A silent cell is not agreement.

| Stakeholder | Theme 1: <e.g. automate approvals> | Theme 2: <…> | Theme 3: <…> | Reached? |
|---|---|---|---|---|
| STK-01 Sponsor | S (CLM-…) | | | |
| STK-02 Performers | C (CLM-…) | | | |
| STK-03 Approvers | | | | |

## Skew check

| Measure | Value |
|---|---|
| Largest share of claim evidence from one person | <P-## and %> |
| Largest share from one department | |
| Groups with no voice yet | |

Warning (R010) fires when 70% or more of claim evidence comes from one person or one source.
