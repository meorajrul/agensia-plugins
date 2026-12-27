---
artifact: steering-log
framework: agensia-harness
pod: <pod name>
status: active
owner: <accountable role>
updated: <YYYY-MM-DD>
---

> **Non-production only.** Steering changes are made and tested in a verified non-production target. Never create or push changes to production on the target platform (Agensia or any other) or any downstream system. No approval waives this rule.

# Steering log

Home: `5-evolve/steering-log.md`. **Append-only**: never edit or delete a row; add a new row that supersedes it.

## How it works

The harness improves through a steering loop: what operation and evaluation observe flows back into the design. **An issue seen twice becomes a steering entry.** Each entry is promoted up a ladder until a computational control, not a reminder, catches it:

1. **note** — recorded here with its signal and count.
2. **ontology or rule text (guide)** — the rule, exemplar or decision-table row is added to the relevant ontology pack or harness rule.
3. **validator or approval gate (computational sensor)** — a schema check, permission, read-back or `human_request` gate enforces it.
4. **golden regression case** — a case in the golden set proves it stays fixed.

When documentation falls short, promote the rule into a control. A change in an ontology pack, harness or Pod spec is versioned and re-tested through the promotion gate in `references/pod-evaluation.md`. If a baselined requirement is affected, raise a change request first.

Signals: incident, human override, change request, evaluation failure, platform score gap, ontology freshness review.

## Entries

| STR id | Date | Signal | Count (seen n times) | Layer (E/T/C/L/O/V/G) | FM id | Promotion step | Change made (file and version) | CR id | Reopened gates | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| STR-001 | <YYYY-MM-DD> | <e.g. approver overrode the label on three invoices> | 2 | C | FM-### | note | none yet | none | none | open |

Promotion step values: `note` | `guide` | `computational sensor` | `golden regression case`. Status: `open` | `in progress` | `closed` | `superseded by STR-###`. A row is `closed` only when the golden regression case exists and passed the gate; record its GS and TC ids in the change column.

## Ontology freshness review ("doc-gardening")

A recurring review row type. At each review cadence, list every source in the upload set that is past `review_due` or `effective_to`, or that a newer source supersedes. Instruct the owner to renew, replace or retire it; a pack must not stay in the upload set past `effective_to`.

| STR id | Date | Signal | Source file and version | Due / effective_to | Action (renew / replace / retire) | Layer | FM id | Change made | Reopened gates | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| STR-002 | <YYYY-MM-DD> | ontology freshness review | <bare filename vX> | <date> | renew | C | FM-### | <file and version> | G6 | open |

## Review notes

Record the review date, who attended (roles), and which entries moved a step. Link evidence (run records, trace ledger rows, incident reports) rather than copying it.
