---
artifact: source-register
project: <project-key>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/sources/source-register.md. The only place a source is defined. Parsed by `podkit index` and `podkit check`.
     Block grammar: a level-2 heading `## <ID>: <short title>` then bullet lines `- <key>: <value>`. Lists use [A, B]. Unknown keys are kept.
     Add blocks below the "Register" heading. The worked example is inside an HTML comment so it is not read as data: copy it, do not uncomment it. -->

# Source register

Every input gets one block, written once, before anything is extracted from it. Raw files stay untouched under `inputs/`; the register points to them.

## Source ID types

| ID | Stream | What it is | Locator style |
|---|---|---|---|
| `SRC-UR-###` | Own user research | Consultant's interview, survey, shadowing or observation | `Q5`, `obs-2 12:10`, `#L40-L52` |
| `SRC-MTG-###` | Meeting | One meeting: transcript and notes | `@hh:mm:ss` or `#L120-L134` |
| `SRC-DOC-###` | Client document or data | SOP, org chart, policy, data sample, export | `p.4`, `§2.1`, `sheet:Tab!A1:D20` |
| `SRC-WEB-###` | Web page | Case study, product page, report, regulation text | `§heading`; snapshot in `inputs/web-captures/` |
| `SRC-INT-###` | Internal builder-organisation knowledge (Agensia on Agensia projects) | Our product facts, prior Pods | marks "our capability", **never client evidence** |

## Fields

| Key | Required | Meaning |
|---|---|---|
| `title` | yes | Human title of the source |
| `type` | yes | `UR`, `MTG`, `DOC`, `WEB` or `INT` (matches the ID) |
| `source_role` | yes | `client_stakeholder_statement` · `client_document` · `client_data` · `consultant_observation` · `vendor_marketing` · `vendor_case_study` · `independent_case_study` · `analyst_report` · `news_or_press` · `regulator_or_standard` · `academic` · `community_forum` · `agensia_internal` (the builder organisation's own knowledge; stable code). Vendor material supports only "vendor-claimed" outcomes |
| `date` | yes | Date of the content (publication, meeting or document date) |
| `accessed` | yes | Date you read or fetched it |
| `location` | yes | Project-relative path or URL |
| `access_level` | yes | `full` · `notes_only` · `summary_only` · `excerpt` · `inaccessible`. Notes-only or summary-only sources cannot support precise numbers or quotes |
| `confidentiality` | yes | `public` · `client_confidential` · `restricted` (and who may see it) |
| `consent` | for recordings | Who agreed to recording and to which use; `n/a` otherwise |
| `author` | no | Origin or author (role and organisation; omit a personal name where confidentiality asks) |
| `snapshot_path` | web | Saved copy under `inputs/web-captures/` |
| `acquired` | no | `yes` or `no` (listed but not yet obtained) |
| `verified_against_original` | no | `yes (method)` or `no` |
| `read_by` | no | Role, date and scope actually read (whole file, sections, skimmed) |
| `language` | no | For example `en`, `ms`, `mixed ms-en` |
| `syndicates` | no | ID of the original this copy repeats; syndicated copies count as one source |
| `rq` | no | Research questions it serves |
| `notes` | no | Weaknesses, gaps, read scope |

Checks that read this register: R002 (references resolve), R003 (required keys), R006 (notes-only sources behind metrics), R007 (vendor-only outcomes), R009 (raw file without an entry).

## Register

<!-- Worked example (copy and edit; do not uncomment):

## SRC-MTG-002: Operations review with finance team
- title: Operations review with finance team
- type: MTG
- source_role: client_stakeholder_statement
- date: 2026-11-12
- accessed: 2026-11-13
- location: inputs/meetings/20261112-ops-review/transcript.md
- access_level: full
- confidentiality: client_confidential
- consent: recording agreed by all attendees for research use only
- language: mixed ms-en
- read_by: Consultant (role), 2026-11-13, whole transcript
- rq: [RQ-01, RQ-02]
- notes: Two minutes inaudible at the start; speaker P-05 joined late.
-->
