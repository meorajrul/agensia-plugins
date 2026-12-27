# Stage 6 — Knowledge packs and workflows

Part of `make-pod`. The production prohibition, operating rules and gate rules in [SKILL.md](../SKILL.md) apply here too. Paths such as `references/…` and `assets/…` are relative to the skill folder.

**Every outcome carries at least one knowledge pack. No orphan outcomes, no orphan packs.** A pack is a governed knowledge unit with a provenance header and four parts (`assets/template-ontology-pack.md`, full rules in `references/ontology-design.md`):

| Part | Contains |
|---|---|
| **0 · Provenance** | owner (role), version, effective from/to, supersedes, jurisdiction, volatility/TTL, review date, authority rank, conflict policy |
| **1 · Knowledge & standards** | competency questions (the completeness test), controlled vocabulary, binding instruments and what each constrains, reuse record, source inventory |
| **2 · Procedure & approval steps** | typed steps with precondition, acceptance criteria and on-failure path; every approval names a role, what the reviewer sees, a timebox, fail-closed timeout and rejection path |
| **3 · Harness** | do-list first; ≤ 5 prohibitions each paired with a positive replacement; decision tables with a hit policy; evidence contract |
| **4 · Language, persona, format** | language and reading level, scored persona, lexicon, 3 positive + 3 negative exemplars, output schema with reasoning fields before conclusions, citation policy |

Set the **tier** from the highest harness level before authoring — Bronze (HL0–HL1, internal), Silver (HL2 or external client), Gold (HL3+ or regulated / public sector). Write Part 2 as typed steps in Simplified Technical English: one instruction per sentence, imperative first, ≤ 20 words. **The text is knowledge; the picture is not** — any flowchart of a procedure is stamped `DO NOT UPLOAD — human reference only` and kept out of the knowledge set. Platforms that ingest a flat file set need bare, collision-free filenames (`references/profile-agensia.md` §5). Run the 14-point quality gate and report it as a table.

**Repeatable workflows.** One reusable workflow per repeatable named output in `2-pod/workflows/workflows.yaml` (`assets/template-workflow-registry.yaml`; shape and rules in `references/agensia-harness-model.md` §6 and `references/workflow-execution-contract.md`). Derive tasks one to one from spec-pod story cards when they exist; every irreversible or consequential write sits behind an approval gate and is followed by a read-back. Declare each task's output form and verify the saved kind: chat-only output uses a text/analysis task, while `document_template_output` requires a bound template version. Give every write task a deterministic payload contract (target, operation, action, field keys and types, sources, blank rules, defaults, receipt) and every connector-reading task a tool-call budget and keyed-query-first rule. Keep one stage-transition matrix, decision-value vocabulary and date convention across requirements, knowledge packs and task text. Name distinct human roles for operator and approver at each checkpoint; a single-person rehearsal is labelled and is not segregation evidence.

Complete **Sources + Scope + Output + Verification**: link each promised criterion and output field to a source, a procedure step and an acceptance check; define missing, conflicting, stale and inaccessible-source behaviour; finalise capability procedures with selective retrieval and bounded tool loops.

**→ Gate G6 — Knowledge and workflows.** Show the promise-to-source table, the 14-point gate, the workflow registry and the profile pre-checks.
