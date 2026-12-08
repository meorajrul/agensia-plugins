# Agensia Harness changelog

## 1.5.0 — 2026-12-08

The method now works for any agent platform. Agensia becomes one platform profile among several, and the plugin installs on more hosts. Nothing Agensia-specific was removed: it is labelled as the Agensia profile or moved into profile references. Plugin, skill and folder names are unchanged.

**Platform-neutral core with profiles**
- Five profiles: `generic`, `agensia`, `claude-agent-sdk`, `openai-agents` and `chatgpt`. Every profile starts from the same generic design and adds an adapter under `2-pod/adapters/<profile>/`. Vendor field names carry the date they were checked and a source list.
- New references: `platform-profiles.md` (choosing a profile, neutral vocabulary, where an enforced control can live, what no platform enforces, layered production recipe, adding a profile), `profile-generic.md`, `profile-agensia.md` and `profile-claude-openai.md`.
- "Pod" now means the governed agent you design: a Pod on Agensia, an agent, assistant or GPT elsewhere.

**make-pod**
- `SKILL.md` rewritten in neutral terms and shortened; the Agensia-specific rules moved into `profile-agensia.md`.
- New templates: agent spec, instructions, capability card, tools and permissions, and environments.

**research-pod and spec-pod**
- `SKILL.md`, references and assets neutralised; workspace-specific examples removed. The platform is recorded as a constraint, not researched or specified.

**podkit**
- `init --platform <profile>` records `project.platform` (default `generic`) and creates the folders for that profile.
- New checks P007 and P008 for the neutral design files and environments.
- A pure-Python YAML reader is bundled, so PyYAML is optional.

**Multi-host packaging**
- Added `gemini-extension.json`, OpenAI interface metadata in `plugin.json` and `agents/openai.yaml` for each skill.
- Claude plugin ZIP export, and a check that plugin version and name match across manifests.
- Installation guide for Claude, OpenAI Codex, ChatGPT, Gemini CLI, GitHub Copilot, Cursor and other Agent Skills hosts.

**Other**
- Licensed under Apache-2.0 (previously marked proprietary).
- READMEs rewritten for users: what each skill does, when to use it, how a project runs, with overview diagrams, platform profiles and hosts. Release history now lives only in this changelog.
- Three evaluation cases added, one per skill, for non-Agensia platforms.

**Unchanged:** gates, evidence rules, harness levels HL0–HL4 and the non-waivable production prohibition, now worded for any platform: never create or push changes to production on the target platform or any downstream system.

## 1.4.0 — 2026-12-07

The three skills now run as one project lifecycle, with a standard project folder, a shared toolkit and requirements treated as code. Version 1.3.0 was never released separately, so its volume numbering (RP) and discovery gate numbering (D) are superseded by this release.

**Agensia Harness Lifecycle (all skills)**
- Six phases tie skills, gates and folders together: Discover (research-pod, D0–D3, `0-research/`), Specify (spec-pod, R0–R3, `1-requirements/`), Build the Pod (make-pod G0–G6, `2-pod/`), Verify (G7, `3-verify/`), Operate (G8 and handoff, `4-operate/`) and Evolve (change control and the evaluation loop, `5-evolve/`).
- Agent = model + harness. On Agensia the platform is the inner harness and the Pod design pack is the outer harness. The outer harness is described across seven layers, ETCLOVG (Execution environment, Tool interface, Context and memory, Lifecycle and orchestration, Observability, Verification and evaluation, Governance).
- Every control is a guide (steers before the agent acts) or a sensor (observes afterwards), computational or inferential. A steering loop promotes an issue seen twice: note, then rule text, then validator or approval gate, then golden regression case.
- Standard project folder created by `podkit init` (never overwrites; refuses an existing `pod-project.yaml`), with a manifest, per-phase READMEs, empty registers and a generated status board.
- Shared `podkit` toolkit vendored into each skill as `scripts/podkit.py`: `init`, `status`, `index`, `check`, `generate`, `baseline`, `diff`, `handover`. Rule codes are stable and every finding carries a fix message. Canonical source is `shared/podkit/`, synced into the skills by `scripts/sync_podkit.py`; validation fails on drift.

**research-pod (Step 1)**
- Three input streams: your own user research, client meeting transcripts and similar projects on the web.
- Source register (`SRC-UR`, `SRC-MTG`, `SRC-DOC`, `SRC-WEB`, `SRC-INT`) with source role and access level; vendor material supports only "vendor-claimed" outcomes.
- Evidence (`EV`, at most 25 words with locator) and finding (`CLM`) layers; every finding carries the client's own commitment level (mentioned, wish, need, requirement, mandated), which is never strengthened silently, and a confidence grade.
- Transcript processing: meeting record, numbered lines, speaker IDs, extraction and verification by different roles, merge across meetings, tensions.
- Web benchmark method: items × fields outline first, known comparables as a recall check, selection rationale, failures included.
- Verification: 100% of high-impact findings against the raw source plus a 10% sample of the rest.
- Harnessability audit, failure-mode inventory (`FM-###` with a harness layer) and baseline KPIs.
- Ideation to 2–3 directions, with rejected ones kept in `_concepts/`.
- Gates D0 Intake, D1 Research plan locked, D2 Evidence and directions, D3 Playback confirmed. The old D2 playback is now D3.
- `handoff/research-index.yaml` is generated by `podkit index` and read by spec-pod.

**spec-pod (Step 2)**
- `requirements.yaml` is the canonical source; Markdown volumes carry narrative and generated blocks.
- Project-wide ID scheme (`ROLE`, `PS`, `EP`, `ST`, `OUT`, `DT`, `FR`, `AG`, `HC`, `DR`, `IR`, `NFR`, `SEC`, `CMP`, `OOS`, `AC`, `TC`, `CR`); IDs are never reused.
- EARS statements with nested acceptance criteria. Lint rules S, Q, T, A and V cover structure, wording, traceability, agent authority and diagrams.
- Generated blocks (traceability, role matrix, PRD and FDS tables and diagrams) with a drift check (rule S006).
- `baseline --finalise`: after a `pending-signature` baseline, record the signatures in `signoff` and finalise the same snapshot; the receipt is rewritten as baselined. Any other content change means a new version.
- A002 (checkpoint before write) is non-waivable, with A001, A006 and T010; a waiver naming one is ignored and raises S008.
- podkit hardening: escaped handover hero, paths confined to the project root, strict HL and tag formats, and a checkpoint-reachability check.
- User and Role Matrix added as RP-02; volumes renumbered RP-01 to RP-08 (PRD, User and Role Matrix, FDS, output specs, story cards, acceptance plan, traceability, baseline record and change log).
- Mandatory diagrams D1–D10 (overview, context, decomposition, as-is and to-be swimlanes, role matrix, checkpoint sequence, state machine, traceability graph, optional journey).
- One consistent handover template for every human document; single-file HTML handover, with Word or PDF on request.
- Baseline receipts (SHA-256) and an ID-level diff against any baseline.

**make-pod (Step 3)**
- Covers lifecycle phases 2–5. New reference `agensia-harness-model.md`; the harness spec carries the ETCLOVG table and a guides-and-sensors (GS) register that covers every failure mode.
- `workflows.yaml` registry: one Workflow per repeatable named output; an irreversible or consequential write is preceded by a `human_request` and followed by a read-back.
- Run records with readiness metadata and a three-level judgement; trace ledger; steering log; HL history.
- The upload set is the only place the flat rule applies: bare filenames, no subfolders, no diagrams. Project documents may use project-relative paths.
- Project intake: imports `research-index.yaml` and `requirements.yaml` directly.

**Unchanged:** the production prohibition, provenance tags, gate wording, harness-level caps (irreversible, financial, legal, clinical and personnel at most HL2; new Pods HL0–HL2) and one-shot drafts only.

Also adds `ATTRIBUTION.md` (concepts and inspiration) and six evaluation cases (two per skill).

## 1.3.0 — 2026-12-04

Adds two skills that run before `make-pod`, making it Step 3 of a three-step Pod chain. The chain is recommended, not a gate: `make-pod` still runs on its own.

- **`research-pod` (Step 1):** discovery that forces the question step. Ingest, ranked clarifying interview, approved research plan, multi-source research, 2–3 candidate Pod outcome directions and a client confirm-or-correct playback. Gates D0–D2. Adds provenance tags `WEB` (external research) and `SIM` (simulated stakeholder, never evidence).
- **`spec-pod` (Step 2):** client-deliverable requirements pack and signed baseline B1. PRD, FDS (swimlanes with agent lanes, activity table in make-pod format, RACI, role-permission matrix, decision tables), expected-output specs (wireframes with state matrix, document, chart and output-contract specs, binding versus variable), story-workflow cards (EARS, Gherkin, typed steps, proposed HL, gates, eval packs), acceptance plan, traceability matrix, baseline record with SHA-256 manifest, and change control (log, classify, impact, reopened gates, minor/major). Gates R0–R3.
- **`make-pod`:** labelled Step 3; new `references/requirements-pack-intake.md`; Stage 0 imports a research-pod or spec-pod pack with IDs and tags, treats `WEB`/`SIM` as `INF`, keeps every HL proposed for G3 and routes departures from a baselined requirement to change control. Pod spec frontmatter gains optional `discovery_brief` and `requirements_baseline`; file schemas list the new artefacts. One new evaluation case. Approval gates, harness-level caps and the production prohibition are unchanged.

Also includes the 1.2.2 output-placement sentence (26 November 2026).

## 1.2.1 — 2026-11-13

Audit 2026-11-13: added contents lists to nine long `make-pod` references (case operations contract, Converse prompt playbook, elicitation cards, invoice-approval example, file schemas, ontology design, Pod evaluation, prompt framework, Workflow execution contract). No wording, method, gate or behaviour change.

## 1.2.0

Generic P2A method with G0–G8 design gates, harness levels, ontology packs, golden sets, saved Workflow specifications and a non-waivable production prohibition. Includes consultant mode for builders who are not the process owner: elicitation cards with provenance tags and owner playback, role-based naming with a role-binding source, a TOGAF ADM crosswalk, retrofit review of existing Pods, and templates for Pod Charter, SIPOC + RACI, Data and Connector Catalogue, role binding and Pod Contract. No platform behaviour or runtime certification is implied.
