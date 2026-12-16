---
artifact: research-log
project: <project-key>
stage: <0 intake | 1 interview and plan | 2 ingest and extract | 3 verify | 4 synthesis and directions | 5 playback>
research_status: brief-draft   # brief-draft | brief-locked | sources-registered | evidence-verified | synthesis-draft | playback-pending | client-validated | ready-for-prd
gates: {D0: open, D1: open, D2: open, D3: open}
next_action: <one line>
next_owner: <role>
blocker: <one line, or none>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/research-log.md. The log table is APPEND-ONLY: never edit or delete a past row; correct with a new row.
     Only the resume pointer and the frontmatter above are overwritten.
     `podkit index` reads rows of type not_done (and open OQ items) into the `not_done` list of research-index.yaml.
     Columns: date | type | summary | gate. Keep each summary to one or two sentences and cite IDs. -->

# Research log and resume state — <engagement>

> **Resume here.** Read this page first, then `README.md` and `research-brief.md`. The last row of the log says what happened; the pointer below says what to do next.

## Resume pointer

| Field | Value |
|---|---|
| Stage | |
| Next action | |
| Next owner (role) | |
| Blocker | |
| Open blocking questions | OQ-… |
| Files touched in the last session | |
| Do not redo | <completed ingest or verification batches, by ID> |

## Coverage snapshot

| C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | C11 | C12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | |

## Entry types

| Type | Use for |
|---|---|
| `intake` | Home, client, owner, decision, authorised sources, effort and consent recorded; folder created |
| `ingest` | Raw material saved and registered as SRC-*; normalisation done |
| `extract` | EV and candidate CLM produced from a source (extractor role, which RQs it touched) |
| `verify` | Verification pass by a different role: items checked, verdicts, sample size |
| `synthesis` | Merge across sources, tensions, problem map, PRD inputs, benchmark, directions |
| `playback` | Playback prepared, sent or answered; item replies recorded |
| `deviation` | A change from the locked brief: what, why, before or after seeing evidence, who approved |
| `decision` | A decision by the owner or consultant that is not a gate approval |
| `not_done` | Something planned or expected that was not done: person not reached, document unread, page inaccessible, RQ unanswered. First-class output |

## Log (append-only)

| Date | Type | Summary | Gate |
|---|---|---|---|
| <YYYY-MM-DD> | intake | Project folder created with `podkit init`; home, owner, decision and effort budget recorded. | D0 |
