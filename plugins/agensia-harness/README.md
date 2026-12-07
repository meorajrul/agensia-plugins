# Agensia Harness

The plugin is `agensia-harness`. It has three skills that form the Pod chain and the **Agensia Harness Lifecycle**: `research-pod` (Step 1), `spec-pod` (Step 2) and `make-pod` (Step 3). Invoke them as `agensia-harness:<skill>`. Concepts and inspiration are credited in [ATTRIBUTION.md](ATTRIBUTION.md).

**In one line:** find out what the client wants, agree it in a signed requirements pack kept as code, then turn it into a governed Agensia Pod. Every answer is traced to who said it, every agent action has an explicit harness level, and every outcome has a test set. Nothing goes live without a named human approving it.

Download installable ZIPs from [GitHub Releases](https://github.com/meorajrul/agensia-plugins/releases/latest). [Installation guide](../../docs/INSTALL.md).

## Agensia Harness Lifecycle · 1.4.0 · 2026-12-07

The three skills now run as one project lifecycle. Every new project gets the same folder, created by `podkit init`. **Agent = model + harness:** on Agensia the platform is the inner harness; the Pod design pack you build is the outer harness.

```mermaid
flowchart LR
  P0["0 Discover<br/>research-pod"] --> P1["1 Specify<br/>spec-pod"]
  P1 --> P2["2 Build the Pod<br/>make-pod"]
  P2 --> P3["3 Verify<br/>make-pod G7"]
  P3 --> P4["4 Operate<br/>make-pod G8"]
  P4 --> P5["5 Evolve<br/>change control"]
  P5 -. steering loop .-> P1
  P5 -. steering loop .-> P2
  P5 -. steering loop .-> P3
  P0 --- G0["Gates D0-D3<br/>0-research/"]
  P1 --- G1["Gates R0-R3, baseline B1<br/>1-requirements/"]
  P2 --- G2["Gates G0-G6<br/>2-pod/"]
  P3 --- G3["Gate G7<br/>3-verify/"]
  P4 --- G4["Gate G8, Pod Contract B2<br/>4-operate/"]
  P5 --- G5["CR log, steering log<br/>5-evolve/"]
```

**Project folder** (full tree and rules: [project layout](skills/make-pod/references/project-layout.md)):

```text
<project-root>/
├── README.md             status board (generated)
├── pod-project.yaml      manifest: gates, baselines, phase
├── 0-research/           inputs/ sources/ evidence/ benchmark/ synthesis/ ideation/ playback/ handoff/
├── 1-requirements/       requirements.yaml (canonical), RP-01..RP-08, diagrams/, _versions/
├── 2-pod/                pod-spec, harness, ontology/, workflows/, upload/ (flat), platform-fields.json
├── 3-verify/             goldens/, runs/, verification-log.md
├── 4-operate/            pod-contract, deployment-handoff, operating-playbook, trace-ledger
├── 5-evolve/             cr-log, change-requests/, steering-log, hl-history
└── handover/             handover.html (+ Word or PDF on request)
```

**Harness layers (ETCLOVG)** — how make-pod's harness spec describes the outer harness. Full mapping: [Agensia harness model](skills/make-pod/references/agensia-harness-model.md).

| Layer | Agensia components |
|---|---|
| E Execution environment | Workspace, Converse surface, connector environments, non-production verification |
| T Tool interface | Connectors, Workflow task kinds, MCP |
| C Context and memory | Ontology packs (flat upload set), role System Message, Talent Operations, Collections |
| L Lifecycle and orchestration | Pod hierarchy, Talent routing, saved Workflows, schedules, Decision Desk |
| O Observability and operations | Run and step IDs, human receipts, case overview, trace ledger |
| V Verification and evaluation | Golden sets, acceptance plan, promote/hold/block gate, `podkit check` |
| G Governance and security | HL0–HL4, Control Envelope, `human_request` gates, RACI, production prohibition, change control |

Every control is a **guide** (steers before the agent acts) or a **sensor** (observes afterwards), and is **computational** (script, schema, permission) or **inferential** (review, LLM judge). Every failure mode found in Step 1 maps to at least one guide and one sensor. **Steering loop:** an issue seen twice goes in the steering log and is promoted: note, then rule text, then validator or approval gate, then golden regression case.

### What changed in behaviour

| Skill | In plain language |
|---|---|
| All | One standard project folder with a manifest and generated status board. A shared `podkit` tool checks the work, with stable rule codes and a fix message for every finding. A clean check is never an approval. |
| `research-pod` | Takes three kinds of input: your own research, meeting transcripts and similar projects on the web. Every source is registered, every quote is numbered, and every finding keeps the client's own wording strength (a wish stays a wish). Vendor case studies count only as vendor claims. All high-impact findings are re-checked against the raw source, plus a 10% sample. Ends with 2–3 directions, not one answer. Playback is now gate D3. |
| `spec-pod` | The requirements live in one file, `requirements.yaml`; tables and diagrams in the documents are generated from it and a hand edit is flagged as drift. Statements use EARS wording with nested acceptance criteria and are linted for vague words and missing tests. New RP-02 User and Role Matrix; volumes are now RP-01 to RP-08. Ten mandatory diagrams. Humans get one consistent HTML handover; Word or PDF on request. Baselines carry hash receipts and any later change is diffed by ID. |
| `make-pod` | Works through phases 2–5. The harness spec maps every component to ETCLOVG and lists guides and sensors against each failure mode. Workflows sit in one registry; an irreversible write is always preceded by a human request and followed by a read-back. Run records, a trace ledger and a steering log feed the evolve phase. Only the upload set must be flat and diagram-free. It reads the research index and requirements file directly. |

Unchanged: the production prohibition, provenance tags, gate wording, harness-level caps and one-shot drafts only. Version 1.3.0 was never released separately, so its volume and gate numbering are superseded.

### podkit commands

Each skill bundles `scripts/podkit.py` (Python 3.10+, PyYAML). From your workspace, run `python3 -I <skill-dir>/scripts/podkit.py <command> <project-root> …`; the project path is relative to where you run it.

| Command | Does |
|---|---|
| `init <dir> --key <slug> --title <t> --client <c>` | Create the project folder; never overwrites |
| `status <dir> [--write]` | Show phase, gates, counts, next step; refresh the README status block |
| `index <dir>` | Build `research-index.yaml` and the benchmark matrix from the research registers |
| `check <dir> --scope research\|spec\|pod\|all [--strict]` | Run validators; exit 1 on errors, 2 if it could not assess |
| `generate <dir>` | Rebuild generated blocks: traceability, role matrix, PRD and FDS tables and diagrams |
| `baseline <dir> --version 1.0.0` | Freeze `1-requirements/` with a SHA-256 receipt; pending-signature without evidence |
| `diff <dir> --from <version>` | ID-level diff against a baseline with trace impact |
| `handover <dir>` | Render the single-file HTML handover |

The canonical source is `shared/podkit/` in this repository, copied into each skill by `scripts/sync_podkit.py`.

## Pod chain · 1.4.0 · 2026-12-07

Steps 1 and 2 are **recommended, not mandatory**: `make-pod` still runs on its own. Use them for external clients, vague requests, or when the builder is not the process owner. The signed baseline gives the delivery team documentary evidence when the client later asks for changes.

```mermaid
flowchart LR
  subgraph S1[Step 1 research-pod]
    I1[Intake D0] --> I2[Research plan D1]
    I2 --> I3[Evidence and 2-3 directions D2]
    I3 --> I4[Client playback D3]
  end
  subgraph S2[Step 2 spec-pod]
    R1[Pack plan R0] --> R2[Outcome and scope R1]
    R2 --> R3[Design R2]
    R3 --> R4[Signed baseline B1 R3]
  end
  subgraph S3[Step 3 make-pod]
    G0[G0 imports pack] --> G8[G0-G8 design gates]
  end
  I4 -- research-index.yaml --> R1
  R4 -- requirements.yaml --> G0
  R4 -. later requests .-> CR[Change request: diff vs baseline]
  CR -. reopens .-> G8
```

| Step | Skill | Produces | Gates |
|---|---|---|---|
| 1 | `research-pod` | Source and evidence registers with provenance tags (`OWN` `DOC` `SME` `OBS` `WEB` `INF` `ASM` `SIM`), commitment and confidence, benchmark of similar projects, harnessability audit and failure modes, 2–3 directions, playback, generated `research-index.yaml` | D0 intake · D1 research plan locked · D2 evidence and directions · D3 playback confirmed |
| 2 | `spec-pod` | `requirements.yaml` plus RP-01 PRD · RP-02 User and Role Matrix · RP-03 FDS · RP-04 output specs · RP-05 story-workflow cards · RP-06 acceptance plan · RP-07 traceability (generated) · RP-08 baseline record and CR log; HTML handover | R0 pack plan · R1 outcome and scope · R2 design · R3 baseline B1 |
| 3 | `make-pod` | Pod spec, harness (ETCLOVG, guides and sensors), ontology packs, Workflow registry, flat upload set, golden sets, run records, Pod Contract (B2), trace ledger | G0–G8 |

## Output placement · 1.2.2 · 2026-11-26

Before saving any file, skills now resolve the destination through the workspace's output placement contract or label map when one exists, save drafts in their final home, and ask instead of defaulting to `drafts/`. Workflow steps, evidence rules and approval boundaries are unchanged.

## Consultant mode

Most Pods are built by someone who is **not** the process owner. The skill supplies what an enterprise-architecture or business-process consultant would bring:

- **[Elicitation cards](skills/make-pod/references/elicitation-cards.md):** for every Agensia component, the question to ask, who must answer it, the evidence that confirms it and the safe default until confirmed.
- **Provenance tags on every fact:** `OWN`, `DOC`, `SME`, `OBS`, `INF` and `ASM`. A gate cannot pass on an inferred or assumed *must* value.
- **[TOGAF crosswalk](skills/make-pod/references/togaf-crosswalk.md)** and templates: Pod Charter, SIPOC + RACI, Data and Connector Catalogue, role binding, and Pod Contract with a playback log.
- **Role-based naming:** approvers and escalation targets are roles; one role-binding source maps them to current holders.
- **[Retrofit review](skills/make-pod/references/retrofit-review.md):** apply these checks to an existing Pod and report gaps before changing it.
- **Process and Pod spec sections:** as-is/to-be baseline, requirements register, gap matrix and HL roadmap.

## How it works — at a glance

```mermaid
flowchart LR
  subgraph IN[Inputs]
    P[Process / SOP]
    S[Approved sources]
    O[Owner and stakeholders]
  end
  subgraph DESIGN[make-pod design gates G0-G8]
    G0[G0 Intake + Charter] --> G1[G1 Identity + RACI]
    G1 --> G2[G2 Outcomes and Talents]
    G2 --> G3[G3 Authority HL]
    G3 --> G4[G4 Escalation + Decision Desk]
    G4 --> G5[G5 Persona and format]
    G5 --> G6[G6 Ontology packs]
    G6 --> G7[G7 Golden set + owner goal]
    G7 --> G8[G8 Emit + Pod Contract]
  end
  subgraph OUT[Outputs]
    SPEC[Pod spec + harness]
    ONT[Ontology upload set]
    GLD[Golden tests]
    WF[Workflow specs]
  end
  IN --> G0
  G8 --> OUT
  OUT --> NP[Authorised non-production build and read-back]
  NP -. never .-> PROD[Production - prohibited]
```

## What a Pod is made of — Agensia components

```mermaid
flowchart TB
  POD[Pod = one job role] --> OUTC[Outcomes: one named output each]
  OUTC --> ONTO[Ontology groups: versioned sources, rules, templates]
  OUTC --> TAL[Talents: Use when... + Operation]
  POD --> ROLE[Role and Sub-roles: 8 system-message sections]
  TAL --> ENV[Control Envelope: Know Decide Do Prove Escalate Learn + HL0-HL4]
  TAL --> WFL[Saved Workflow per repeatable or decision-bearing output]
  WFL --> HR[human_request gate + receipt]
  WFL --> DD[Decision Desk for calculated choices]
  OUTC --> GOLD[Golden set: goal, target, floor]
```

Chain rule: **Outcome n ↔ Talent n ↔ Sub-role n**, at least one ontology pack per outcome, and one saved Workflow per repeatable output.

## Consultant mode — when you are not the process owner

```mermaid
sequenceDiagram
  participant B as Builder
  participant SME as Performer or SME
  participant OWN as Process owner
  B->>SME: Walk me through the last real case
  SME-->>B: Steps, inputs, exceptions (tag SME)
  B->>B: Draft rules, HLs, outputs (tag INF)
  B->>OWN: Playback - correct, change or don't know?
  OWN-->>B: Confirmed (tag OWN) or Open item
  B->>OWN: Gate Gn - approve, or tell me what to change?
  OWN-->>B: Approve Gn (logged in Pod Contract)
```

| Ask this role | For |
|---|---|
| Sponsor | Drivers, business goal, KPI baseline |
| Process owner | Outcomes, rules, HLs, approvers, targets, signature |
| Performer / SME | Steps, inputs, volumes, exceptions, real cases |
| Data / system owner | Systems of record, classification, connector scope |
| Risk / compliance | Binding rules, prohibitions, retention |

## TOGAF crosswalk

```mermaid
flowchart LR
  PA[Prelim + A Vision] --> C1[Pod Charter - G0]
  B[B Business] --> C2[Process as-is/to-be + SIPOC/RACI - G0-G1]
  C[C Data + Apps] --> C3[Data and Connector Catalogue - G0/G3]
  EF[E/F Gap + Migration] --> C4[Gap matrix + HL roadmap - G3]
  G[G Governance] --> C5[Pod Contract + pre-checks - G8]
  H[H Change] --> C6[Evaluation loop + HL history]
  RM[Requirements Mgmt] --> C7[Requirements register to golden IDs]
```

## Harness levels

| Level | Agent may | Human |
|---|---|---|
| HL0 Observer | read, summarise, alert | consumes |
| HL1 Advisor | draft, recommend | executes everything |
| HL2 Preparer | prepare complete actions + evidence | approves each action |
| HL3 Bounded executor | reversible in-policy actions | reviews samples |
| HL4 Delegated operator | end-to-end in envelope | owns risk; never for a new Pod |

Irreversible, financial, legal or personal actions are never above HL2.

## Files it produces

Paths are inside the project folder. Legacy flat names (`pod-charter-<slug>.md`, `prd-<slug>.md` and so on) are still recognised on input.

| File | Purpose |
|---|---|
| `pod-project.yaml`, `README.md` | Manifest (gates, baselines) and generated status board |
| `0-research/research-brief.md`, `sources/source-register.md`, `evidence/*.md` | Locked questions; every source once; quotes, findings, tensions, open questions |
| `0-research/benchmark/`, `synthesis/`, `ideation/directions.md` | Similar-project matrix; problem map, harnessability, failure modes, PRD inputs; 2–3 directions |
| `0-research/playback/`, `handoff/research-index.yaml` | Discovery brief, client playback and reply record; generated index read by spec-pod |
| `1-requirements/requirements.yaml` | Canonical requirements source |
| `1-requirements/prd.md`, `user-matrix.md`, `fds.md`, `output-specs.md`, `stories/st-###.md`, `acceptance-plan.md`, `traceability.md`, `baseline/baseline-record.md` | RP-01 to RP-08 |
| `1-requirements/_versions/vX.Y.Z/` | Baseline snapshot with `receipt.sha256` |
| `2-pod/pod-spec.md`, `harness.md`, `process.md`, `pod-charter.md`, `sipoc-raci.md`, `data-connector.md`, `role-binding.md` | The Pod design; consultant-mode files |
| `2-pod/ontology/`, `workflows/workflows.yaml`, `upload/`, `platform-fields.json` | Knowledge packs; Workflow registry; flat upload set; paste-ready platform values |
| `3-verify/goldens/`, `runs/`, `verification-log.md` | Signed goals and test cases; run records; acceptance results |
| `4-operate/pod-contract.md`, `deployment-handoff.md`, `operating-playbook.md`, `trace-ledger.md` | Signed design agreement (B2), handoff, playbook, trace |
| `5-evolve/cr-log.md`, `steering-log.md`, `hl-history.md` | Change requests, steering entries, harness-level history |
| `handover/handover.html` | Human handover pack (Word or PDF on request) |

## Strict production prohibition

**Agensia Harness must never create or push changes to Agensia production.** This includes uploads, submissions, publication, edits, deletions, runs, schedules and writes through production-connected integrations. It applies equally to UI actions, APIs, scripts, connectors and delegated agents. Verify non-production status for the platform and downstream resources before operations; unknown targets block operations. No owner request or design-gate approval waives this rule.

Production release is a separate human-controlled process outside this skill. The skill can supply local specifications and non-production test plans; it does not perform production release.

## Core distinctions

- Pods coordinate job-role capabilities; Talents define triggered operations; ontology supplies versioned knowledge, procedures and templates.
- Saved Workflows execute repeatable or decision-bearing tasks. Blueprints plan work, Collections organise saved context, and schedules time authorised work.
- Native calculated decisions require their own inputs, solve, acceptance and return to the originating task.
- Source binding, actual reading, saved configuration, execution, human decision and useful outcome require separate evidence.
- Harness levels define authority; prompt wording and evaluation scores do not enforce it. Consequential actions remain human-controlled.

## References

| Guide | Purpose |
|---|---|
| [Platform guide](skills/make-pod/references/agensia-platform-walkthrough.md) | Components and four-part configuration |
| [Capabilities and acceptance](skills/make-pod/references/platform-knowledge-and-uat.md) | Generic coverage and negative tests |
| [Onboarding verification](skills/make-pod/references/platform-evidence-and-onboarding.md) | Actor/access map and evidence-based handoff |
| [Workflow contract](skills/make-pod/references/workflow-execution-contract.md) | Versioned tasks, bindings, native gates and recovery |
| [Prompt playbook](skills/make-pod/references/converse-prompt-playbook.md) | Templates for authorised non-production operation |
| [Configuration verification](skills/make-pod/references/configuration-verification.md) | Saved-state checks, score-guided changes and runtime evidence |
| [Evaluation](skills/make-pod/references/pod-evaluation.md) | Owner goals, paired comparison and regression gates |
| [Harness lifecycle](skills/make-pod/references/harness-lifecycle.md) | Six phases, ETCLOVG, guides and sensors, steering loop |
| [Project layout](skills/make-pod/references/project-layout.md) | Project folder tree, rules, ID scheme, `podkit` commands |
| [Agensia harness model](skills/make-pod/references/agensia-harness-model.md) | Platform components mapped to ETCLOVG layers |
| [Requirements as code](skills/spec-pod/references/requirements-as-code.md) | `requirements.yaml`, IDs, EARS, lint rules, generated blocks |
| [Diagram standard](skills/spec-pod/references/diagram-standard.md) | Mandatory diagrams D1–D10 |
| [Handover documents](skills/spec-pod/references/handover-documents.md) | One template, HTML handover, Word or PDF on request |
| [Transcript processing](skills/research-pod/references/transcript-processing.md) | Meeting records, numbered lines, extraction and verification |
| [Benchmark method](skills/research-pod/references/benchmark-method.md) | Items × fields outline for similar projects |
| [Evidence and verification](skills/research-pod/references/evidence-and-verification.md) | Evidence layers, provenance, verification, rule codes |
| [Ideation directions](skills/research-pod/references/ideation-directions.md) | Diverge, converge, keep 2–3 directions |
| [Harnessability and failure modes](skills/research-pod/references/harnessability-and-failure-modes.md) | Readiness audit and failure-mode inventory |

## Use and verification

Use the host's available tools and the recipient's approved sources. Read applicable local instructions. No installation, account connection or permission follows from importing this package. Reference guidance uses company-neutral design checks.

The package provides self-contained generic guidance, a non-waivable production boundary and synthetic refusal scenarios. Test cases start unrun; static package validation is not runtime certification. Intended departments: Engineering, PMO and Operations.

The plugin is named `agensia-harness`; its skills are `research-pod`, `spec-pod` and `make-pod`. The P2A method, resources and production prohibition are preserved under these names.

## Version 1.2.1 — 13 November 2026

Audit maintenance only: nine long `make-pod` references now open with a contents list for faster navigation. No wording, method, gate or behaviour change. See the [changelog](CHANGELOG.md).

<!-- BEGIN SKILL CATALOG -->
## Departments and portable skills

**Intended departments:** Engineering, PMO, Operations.

**3 skills.** [Full catalog](../../docs/skill-catalog.md) · [Cross-platform setup](../../docs/PORTABILITY.md).

Skill paths and names below are the current invocation identifiers. Previous names are recorded in the [migration map](../../docs/skill-name-migration.json).

| Skill | Intended departments |
|---|---|
| [make-pod](skills/make-pod/SKILL.md) | Engineering, PMO, Operations |
| [research-pod](skills/research-pod/SKILL.md) | Engineering, PMO, Operations |
| [spec-pod](skills/spec-pod/SKILL.md) | Engineering, PMO, Operations |

Catalog fingerprint: `ab1d8c680f701d47caae2c4c05eb93e8f841e6ec6ae36c2decd633148b291067`.
<!-- END SKILL CATALOG -->
