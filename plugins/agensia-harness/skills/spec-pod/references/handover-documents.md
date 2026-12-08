# Handover documents

The client reads the pack as one consistent set of documents, not as a pile of files. This file defines the shared template rules, the handover set, how the single-file HTML is built, how Word and PDF copies are made, and the checks before anything is sent. Sending to a client always needs explicit authorisation.

## Contents

- 1. One consistent template
- 2. The handover set and reading order
- 3. The single-file HTML handover
- 4. Word and PDF copies
- 5. Controlled source and signed export
- 6. Checklist before sending to a client

## 1. One consistent template

Every human document (discovery brief, playback, PRD, user matrix, FDS, output specs, story cards, acceptance plan, traceability, baseline record) uses the same skeleton, so a reader who has seen one can find things in all of them.

| Part | Rule |
|---|---|
| Frontmatter | `doc_id, title, artifact, version, status, owner (role), client, pod, gate, updated`, and optionally `glance:` as a list of `{label, value}` stat tiles |
| Callout | `> At a glance` with three to five lines: what, for whom, status, key numbers |
| `## Document control` | Table: version, date, change, CR, author role, approver role |
| Numbered sections | Visual first: each major section opens with its diagram (a Mermaid block or `![caption](diagrams/<file>)`), then the table, then the prose |
| Figures | Every diagram has a caption line `*Figure n — …*`; swimlanes also carry the legend (human lane, agent lane, system lane, human checkpoint) |
| `## Open items` | Table of items with owner, due date and whether blocking |
| `## Approval` | Table: role, name, organisation, date, method and evidence reference |

Blocks between `<!-- BEGIN GENERATED:<name> -->` and `<!-- END GENERATED:<name> -->` are rebuilt by `podkit generate`. Text outside the markers is never touched, so narrative and generated content can sit side by side. Marker names are fixed: PRD `needs-kpis, scope, stories, requirements, open-items`; FDS `context-l0, decomposition-l1, swimlane-tobe, activity-table, decision-tables, checkpoints`; user matrix `role-catalogue, raci, permissions, authority`; traceability `matrix, coverage, trace-graph`.

Writing style: short sentences, roles not people, numbers not adjectives, IDs wherever a statement rests on a source.

## 2. The handover set and reading order

The set a client reads for sign-off is RP-01 + RP-02 + RP-03. The others are appendices the client opens when they need the detail.

| Order | Document | Reader's question it answers |
|---|---|---|
| 1 | RP-01 PRD | What problem are we solving, for whom, and how will we know? |
| 2 | RP-02 User & role matrix | Who does what, who is accountable, what may the agents do? |
| 3 | RP-03 FDS | How does it work, step by step, with which checks and data? |
| A | RP-04 Output specs | What exactly will I receive? |
| B | RP-05 Story cards | How is each story run and tested? |
| C | RP-06 Acceptance plan | How will we judge it? |
| D | RP-07 Traceability | Is everything covered? |
| E | RP-08 Baseline record | Which exact version was agreed, and who signed? |

Discovery brief and playback record (from research-pod) can be put in front of the set as context.

## 3. The single-file HTML handover

`python3 -I <skill-dir>/scripts/podkit.py handover <project> [--out handover/handover.html] [--title …] [--include …]` builds one single HTML file from the shared template. Markdown, diagrams and images are embedded, but rendering Markdown and Mermaid needs the marked and mermaid libraries from cdn.jsdelivr.net; offline, the file shows the Markdown source with a notice:

- a fixed sidebar with one entry per document and a filter box;
- a hero card with project facts, gate chips (open or approved) and counts of needs, requirements, stories and open items;
- each Markdown volume rendered in the browser, visual first; Mermaid diagrams render from the same blocks, with a readable preformatted fallback when the browser is offline;
- images under `diagrams/` embedded inline, HTML diagrams embedded as frames in a sandboxed iframe with scripts disabled;
- print styles that hide the sidebar, and a light and dark theme.

Default volume order: discovery brief, playback (if present), PRD, user matrix, FDS, output specs, story cards, acceptance plan, traceability, baseline record. Use `--include` to choose. Regenerate after every change; the HTML is a view, never an edit surface.

## 4. Word and PDF copies

On request, render Word or PDF copies with the host's document capability and the brand guideline the user selects (for Agensia documents, the current Agensia brand skill when installed). Render from the Markdown source, not from the HTML. Check each copy: figures present and captioned, tables not cut off, document ID and version in the header or footer, approvals table intact. Do not invent letterheads or logos.

## 5. Controlled source and signed export

The Markdown and YAML in `1-requirements/` are the controlled, editable source. The **signed export** (PDF or similar, with signatures) is the baseline evidence; its hash is recorded in the baseline record. After signing, the export is not edited; the next version is a new export. If the working copy and the signed export disagree, the signed export is what was agreed.

## 6. Checklist before sending to a client

- [ ] Authorisation to send is explicit and recorded; nothing is sent silently.
- [ ] No internal-only content: no `SIM` material, no builder-organisation internal knowledge (`SRC-INT`) presented as client evidence, no internal notes or draft comments.
- [ ] No pricing, margins or commercial terms (those live in the commercial agreement).
- [ ] No other client's names, data or examples.
- [ ] Every requirement, step, role and figure shows its ID.
- [ ] Every figure has a caption; every swimlane has its legend.
- [ ] Harness levels read "proposed — confirm".
- [ ] Open items have owners; none is a hidden placeholder.
- [ ] The approvals table lists the roles authorised in the commercial agreement.
- [ ] Version, status and date are correct; the file name follows the document ID.
- [ ] `podkit check --scope spec` was run, its result is known, and the HTML was regenerated after the last change.
