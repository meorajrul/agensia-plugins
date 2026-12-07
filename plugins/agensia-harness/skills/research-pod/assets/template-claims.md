---
artifact: claims-register
project: <project-key>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/evidence/claims.md. Parsed by `podkit index` / `podkit check`.
     Block grammar: `## CLM-###: short title` then `- key: value` lines. The worked example is in an HTML comment: copy it, do not uncomment it. -->

# Claims register

A **CLM** is one atomic finding: one subject, one assertion, one kind. It cites evidence (EV) and is what needs, constraints, KPIs and requirements later cite. Claims are findings about the client's world, never proposals: a candidate direction is not a claim.

## Rules

- `statement` states the **strongest level the evidence directly supports**, in the speaker's own modality. Put your reading in `interpretation`, kept apart.
- **No silent strengthening.** `commitment` is copied from how the client spoke ("maybe" = `mentioned`; "we'd like" = `wish`; "we need" = `need`; "we must", "policy says" = `requirement`; "the regulator requires" = `mandated`). It rises only on an authorising event: the accountable owner confirms in the playback, or a `DEC-###` is recorded.
- Silence is not confirmation. `status: confirmed` needs a client reply, a signed document or minutes.
- The same person repeating a point, or syndicated copies of one release, count as **one** (`independence: 1`).
- `high_impact: yes` for numbers, volumes, SLAs, constraints, compliance or regulatory facts, decisions, budgets, timelines and success metrics. These are verified 100% against the raw source.
- Vendor marketing and vendor case studies support only claims worded "vendor-claimed".
- If the claim is contradicted or replaced, keep its ID: `status: contradicted` or `superseded` with `superseded_by`.

## Fields

| Key | Required | Values or meaning |
|---|---|---|
| `statement` | yes | One assertion, plain words |
| `kind` | yes | `current_process` · `pain` · `goal` · `need` · `constraint` · `metric` · `volume` · `system` · `data` · `policy_or_regulation` · `decision` · `preference` · `risk` · `org_fact` |
| `evidence` | yes | `[EV-…]` |
| `tag` | yes | `OWN` · `DOC` · `SME` · `OBS` · `WEB` · `INF` · `ASM` · `SIM` |
| `status` | yes | `unconfirmed` · `confirmed` · `contradicted` · `outstanding` · `superseded` |
| `commitment` | yes | `mentioned` · `wish` · `need` · `requirement` · `mandated` |
| `confidence` | yes | `high`: verified against raw and (client-confirmed, or two or more independent sources, or an authoritative client document). `medium`: verified against one direct source. `low`: inferred, notes-only or summary-only, one indirect source, or vendor marketing |
| `verification` | yes | `pending` · `verified` · `partial` · `contradicted` · `inaccessible` |
| `high_impact` | yes | `yes` or `no` |
| `rq` | yes | `[RQ-##]` |
| `verified_by` | when verified | Role |
| `verified_on` | when verified | Date |
| `independence` | no | Count of independent sources or speakers |
| `interpretation` | no | Our reading, labelled as such |
| `tensions` | no | `[TEN-…]` |
| `coverage` | no | `[C1 … C12]` |
| `client_confirmed` | no | `by: <role>, date, evidence ref` |
| `superseded_by` | no | `CLM-…` when superseded |

## Register

<!-- Worked example (copy and edit; do not uncomment):

## CLM-014: Invoice exceptions take about three days to clear
- statement: AP clerks report exceptions typically take about three days to clear.
- kind: current_process
- evidence: [EV-031, EV-047]
- tag: SME
- status: unconfirmed
- commitment: mentioned
- confidence: medium
- verification: verified
- verified_by: Consultant (role)
- verified_on: 2026-11-14
- high_impact: yes
- independence: 2
- interpretation: Likely driven by manual three-way matching; not confirmed.
- rq: [RQ-02]
- coverage: [C6]
-->
