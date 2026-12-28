# The Agensia Harness Lifecycle

A Pod is an AI assistant with a specific job. Use this guide to find the right skill, the folder for each output and the points where a person needs to approve the work. Confirm every proposed control in the target system before relying on it.

The lifecycle is platform-neutral. Platform specifics live in make-pod's platform profiles (`references/platform-profiles.md`); Agensia appears below as one worked example.

## Contents

- 1. Agent = model + harness
- 2. Six phases, one loop
- 3. Phase by phase
- 4. Pod types and typed outcomes
- 5. ETCLOVG: the seven harness layers
- 6. Guides and sensors
- 7. The steering loop
- 8. Metrics that show harness health
- 9. Anti-patterns
- 10. Production boundary

## 1. Agent = model + harness

Everything in an agent system that is not the model is harness: instructions, tools, knowledge, environment, orchestration, approvals, checks and feedback. A capable model still fails with poor context, weak tools, no durable state or unsafe permissions. The same model looks much better when the harness improves.

The harness has two parts:

| Part | Who builds it | Contains |
|---|---|---|
| **Inner harness** | The agent platform (examples: Agensia, Claude Agent SDK, OpenAI Agents SDK, ChatGPT) | Prompt assembly, retrieval over knowledge, capability routing, the workflow or orchestration engine, decision services, connectors and the runtime that executes them |
| **Outer harness** | The builder, with these skills: the **design pack** | The project folder, confirmed research, the requirements pack, knowledge packs, capability definitions, workflow specifications, harness levels, approvals, validators, golden sets and the change process |

A well-built outer harness raises the chance that the Pod gets it right **and** gives it feedback that corrects mistakes before a human has to. On Agensia the inner harness is the platform (role System Message generation, ontology retrieval, Talent routing, Workflow engine, Decision Desk, Composer, connectors); elsewhere it is whatever your platform provides.

## 2. Six phases, one loop

```mermaid
flowchart LR
  P0["0 Scope<br/>research-pod D0–D3"] --> P1["1 Design<br/>spec-pod R0–R3"]
  P1 --> P2["2 Build<br/>make-pod G0–G6"]
  P2 --> P3["3 Verify<br/>make-pod G7"]
  P3 --> P4["4 Operate<br/>make-pod G8 + handoff"]
  P4 --> P5["5 Evolve<br/>change + steering"]
  P5 -. "repeated issue → better guide or sensor" .-> P1
  P5 -. .-> P2
  P5 -. .-> P3
```

*Figure 1 — The Agensia Harness Lifecycle. Phase 5 feeds back into design, build and verification.*

| Phase | Work | Skill and gates | Project folder | Exit artefact |
|---|---|---|---|---|
| 0 Scope and readiness | Discover what the client needs and whether the work is harnessable | research-pod D0–D3 | `0-research/` | Confirmed playback and `handoff/research-index.yaml` |
| 1 Design | Specify the agent as testable requirements and human handover documents | spec-pod R0–R3 | `1-requirements/` | `requirements.yaml` baselined as B1 |
| 2 Build | Design the agent: identity, capabilities, authority, escalation, persona, knowledge packs, workflows | make-pod G0–G6 | `2-pod/` | Agent spec and instructions for the chosen platform profile, ETCLOVG harness spec, knowledge packs, `workflows.yaml` (Agensia profile: Pod spec, ontology packs, flat upload set) |
| 3 Verify and evaluate | Prove the Pod against signed owner goals | make-pod G7 | `3-verify/` | Golden sets, run records, verification log |
| 4 Operate and observe | Hand over and run in an authorised, verified non-production target | make-pod G8 and handoff | `4-operate/` | Pod Contract (B2: the signed agent contract), deployment handoff, operating playbook, trace ledger |
| 5 Evolve | Change safely and learn from every failure | Change control and the evaluation loop | `5-evolve/` | CR log, steering log, HL history |

Each phase has explicit artefacts and exit criteria. The chain is recommended, not mandatory: any skill can start a project, and the first one to run creates the project folder (see `project-layout.md`).

## 3. Phase by phase

### Phase 0 — Scope and readiness (research-pod)

- **Harnessability audit.** Score how well the client process suits an agent: written testable rules, structured inputs, systems of record with connectors, accountable owners, reversible actions, volume, data quality and existing controls. The audit informs the tier and the expected harness-level band. It decides neither.
- **Failure-mode inventory.** List what goes wrong today and what could go wrong with an agent (premature completion, superseded source, unsafe write, approval bypass, invented record, missed escalation, drift). Each `FM-###` must later map to a guide and a sensor.
- **Baseline metrics.** Record current KPIs, or record why none exist.
- **Confirmed intent.** Nothing becomes a requirement until the accountable person confirms it.

### Phase 1 — Design (spec-pod)

- Treat requirements as source code: one canonical `requirements.yaml`, generated human views, stable IDs, one testable "shall" per requirement, tests for every acceptance criterion, a lint gate and a frozen, fingerprinted baseline.
- Decide each layer of the harness on paper before building: roles and lanes, process steps, checkpoints, data and integrations, proposed authority, outputs and tests. Requirements describe the need, not a platform: do not name platform features in them.
- Give every outcome a **Pod type** at R0 (knowledge, decision, workflow, setup, drafting, monitoring, intake or coordinator), name each Pod after its main outcome and record the Pack main type, its Setup companion and the typed Pod list in `requirements.yaml`. Create each Pod's type artefacts under `1-requirements/pod-type-artefacts/<pod-slug>/` in that type's lint format; `podkit check --scope spec` rules PT001-PT008 flag violations (section 4).
- Budget the trade-off: richer context, stronger verification and safer environments improve reliability but cost time, tokens and effort. More tools and autonomy raise coverage and also the blast radius.

### Phase 2 — Build (make-pod G0–G6)

- Build in three reinforcing layers: **constraints** that narrow the solution before the agent acts (knowledge-pack rules, decision tables, permissions), **feedback** whose messages tell the agent how to correct itself (validators, read-back, review notes), and **quality gates** that stop non-compliant work (approval gates, decision-service acceptance, blocking checks; on Agensia `human_request` approvals and Decision Desk acceptance).
- Guardrails apply to calls **and** responses: block reads and writes outside scope, and keep secrets and restricted data out of what the agent sees.
- One reusable workflow per repeatable named output. A typed Pack keeps one Setup Pod. Every Pod carries example prompts; the test set stays outside its knowledge.

### Phase 3 — Verify and evaluate (make-pod G7)

Every score is a property of the **Pod–harness–environment** combination: if the knowledge, workflow, model or environment changes, the measurement changes. Before a run, check readiness (environment, versions, golden set, judge). After it, judge three levels: the **outcome**, the **trajectory** (tools, approvals, resulting state) and the **evaluator** itself. Attribute each failure to a layer.

### Phase 4 — Operate and observe (make-pod G8 and handoff)

Observability is a control surface, not a log. A trace should answer: what did the agent see, decide, call and change; what failed or retried; what did a human approve. Production overrides and incidents become regression cases.

### Phase 5 — Evolve

Humans steer by improving the harness. Every change is classified against the baseline; every repeated issue becomes a better guide or sensor (section 7). Re-run the golden sets after every model, knowledge, workflow or harness change.

## 4. Pod types and typed outcomes

Every outcome carries one **Pod type**; the Pod is named after its main outcome's type. A Pack ships one **Setup** Pod alongside the work Pods. Every Pod carries **golden prompts**: good and bad example prompts. A predicted next step after each chat answer is optional: the owner is asked for each Pod, and it is never used in workflows. Types are set with the owner at spec-pod gate R0.

| Type | Ends with | Highest authority | Notes |
|---|---|---|---|
| **Knowledge** | A cited answer, or "not in the sources" | HL0 read only | Answers from approved sources; changes nothing |
| **Decision** | Options checked against set criteria, with one suggested | HL2 prepares for approval | A named person commits the choice |
| **Workflow** | One named output, plus a receipt for any change made | HL2 prepares for approval | Same approved steps each time; pauses at checkpoints |
| **Setup** | A working workspace and a setup record | HL2 prepares for approval | One per Pack; runs at subscription and after settings change |
| **Drafting** | A draft for a person to edit and approve | HL1 advises | Content changes with each request |
| **Monitoring** | An alert or digest, or "nothing to report" | HL0 read only | Watches agreed limits; never changes records |
| **Intake** | A sorted, labelled and routed request | HL1 advises | Unsure items go to a person |
| **Coordinator** | A request passed to the right sub-Pod | HL1 advises | Front door of a Pack with several everyday Pods; never approves, decides or writes |

`Assurance` is reserved for later and is not accepted by the linter yet.

- **Classify at R0.** Record `pack.pod_type` (one of the four core types), `companions: [setup]`, `main_outcome` and `pack.pods` (each Pod's type, main outcome, outcomes, `hl_cap`, agent role) and every output's `outcome_type`. The full format is in `spec-pod`'s `references/pod-types.md`.
- **Lint format per type.** A Pod's artefacts live in `1-requirements/pod-type-artefacts/<pod-slug>/` and must contain the files and format sections its type requires (for example a Knowledge Pod's source register and answer format, a Decision Pod's SOP and parameters, a Workflow Pod's workflow, template and rules, and golden prompts for every Pod). `podkit starter` creates these files with fixed headings, and `spec-pod` has one guide per type with a filled example. `podkit check --scope spec` rules PT001-PT008 flag missing fields, role or ceiling mismatches, missing files, topics or headings, and a wrong Pod family; A009 notes a missing user matrix and flags human access to restricted data that is outside the proposed ladder, unless an approved client matrix is recorded.
- **Type ceiling.** A type caps the proposed harness level of its outcomes (knowledge and monitoring HL0; intake, drafting and coordinator HL1; workflow, decision and setup HL2). Type never raises authority. A Pod may be capped below its ceiling. make-pod G3 confirms every HL within the ceiling.
- **Large Pods.** Split files by topic first. Split the Pod when owner, audience, access or authority differs. One Coordinator may route to sub-Pods, one level deep; authority is never inherited.
- **Consistency.** For typed outcomes, a case counts as consistent only when all three runs pass; `tests` and per-outcome test sets seed make-pod G7. A script or a person scores them, and golden prompts are never used as tests. When no user matrix is supplied, spec-pod builds a synthetic eight-level access-right-to-role ladder (levels 1-8; restricted information is closed for every level and opens only for a recorded job need) and labels it proposed. An approved client matrix replaces the ladder.

## 5. ETCLOVG: the seven harness layers

*Source: the seven layers come from Junjie Li and others, [Agent Harness Engineering: A Survey](https://picrew.github.io/LLM-Harness/) (2026). The columns for guides, sensors and gates are ours.*

The first four layers are the structural core (where the agent runs, what it can call, what it sees, how work flows). The last three are the control plane (whether it can be inspected, measured and governed). The Components column is platform-neutral; the last column shows the same layer on Agensia.

| Layer | Components | Agensia example | Designed in | Typical guides | Typical sensors |
|---|---|---|---|---|---|
| **E** Execution environment | Workspace and environment, runtime or sandbox, connector environments, non-production verification | Workspace and environment, Converse, connector environments | spec-pod FDS §9; make-pod G0 | Target-verification checklist, environment rule | Target read-back, environment label and resource checks |
| **T** Tool interface | Connectors, tools, workflow step kinds, MCP servers | Connectors, Workflow task kinds, MCP servers | spec-pod IR/AG; make-pod G3, G6 | Capability tool limits, step templates | Permission-denial tests, call and receipt logs, read-back after each write |
| **C** Context and memory | Knowledge packs, instructions, capability procedures, collections, role-binding source | Ontology packs, role System Message, Talent Operations, Collections | spec-pod outputs and decisions; make-pod G5, G6 | Competency questions, decision tables, lexicon, exemplars | Citation validity, retrieval hit, superseded-source check |
| **L** Lifecycle and orchestration | Role and specialists, capability routing, saved workflows, schedules, decision-service return | Role and sub-roles, Talent routing, saved Workflows, Blueprints, Decision Desk return | spec-pod swimlanes and story cards; make-pod G2, G4, G6 | "Use when…" triggers, workflow step order, escalation table | Routing tests, workflow run state, decision-service round-trip check |
| **O** Observability and operations | Run and step IDs, human receipts, dashboards, case views, trace ledger | Run and step IDs, human receipts, Composer views, case overview | make-pod G8, Phase 4 | Trace and receipt specification | Trace completeness, dashboard freshness |
| **V** Verification and evaluation | Golden sets, acceptance plan, PROMOTE/HOLD/BLOCK gate, platform pre-checks, `podkit check` | Same, with Agensia platform pre-checks | spec-pod RP-06; make-pod G7 | Signed owner goal, strata quotas | Paired comparison, evaluator audit, regression suite |
| **G** Governance and security | Harness levels HL0–HL4, control envelope, approval gates, RACI, role-permission matrix, change control, production prohibition | Control Envelope, `human_request` gates | spec-pod user matrix; make-pod G3, G4 | May and Must-not lists, approval tiers | Approval-bypass tests, override rate, CR log |

A change to one layer is rarely local: a new tool changes what context is needed; a new governance rule changes what counts as done. Record cross-layer impact in the change request.

## 6. Guides and sensors

*Source: guides, sensors, computational and inferential controls and the steering loop (section 7) come from Birgitta Böckeler, [Harness engineering](https://www.martinfowler.com/articles/harness-engineering.html) (2026). We adapted them to Pods.*

Every control is either a **guide** (feedforward: steers before the Pod acts) or a **sensor** (feedback: observes after and lets the Pod or a human correct). Each is either **computational** (deterministic: permission, schema, validator, script) or **inferential** (semantic: review by a person or an evaluator model).

| | Computational | Inferential |
|---|---|---|
| **Guide** | Decision tables, permission scopes, templates, required input lists | Knowledge-pack procedures, capability instructions, role messages, exemplars |
| **Sensor** | Validators, read-back checks, golden-set scoring, `podkit check` | Human review at a checkpoint, evaluator-model judgement, owner playback |

Rules:

- Pair them. A sensor with no guide finds the same fault again tomorrow. A guide with no sensor leaves you hoping. Every failure mode needs at least one of each.
- Write sensor messages for the reader that must act on them: say what is wrong and how to fix it. A good validator message is a positive prompt.
- A prompt rule is a guide, never a control. Anything irreversible, financial, legal, clinical or personal needs a computational sensor or a human gate as well.
- Watch for **sensor suppression**: a Pod or a person learning to silence a check instead of fixing the cause. Treat a suppressed check as a failure.

## 7. The steering loop

```mermaid
flowchart LR
  S[Signal: incident, override, CR, eval failure, score gap] --> T{Seen twice?}
  T -- no --> L[Log it]
  T -- yes --> E[Steering entry STR-###]
  E --> G1[Note in knowledge-pack or rule text<br/>guide]
  G1 --> G2[Validator or approval gate<br/>computational sensor]
  G2 --> G3[Golden regression case<br/>verification]
  G3 --> B[New baseline after PROMOTE]
```

*Figure 2 — The steering loop. When documentation falls short, promote the rule into a control.*

Also run a recurring freshness review: sources past their review date or effective-to date, and documents that no longer match the saved configuration, become steering entries.

## 8. Metrics that show harness health

| Metric | What it tells you |
|---|---|
| Outcome success rate per golden set version | Headline result, only meaningful with the readiness record |
| Rework rate | How often output fails a check and loops back: the guides or sensors need work |
| Human-intervention burden | Approvals, redirects and fixes per case; harness work exists to reduce the avoidable ones |
| Override and rejection rate at checkpoints | Zero overrides with heavy volume suggests rubber-stamping |
| Escalation precision and recall | Whether the agent asks for help when it should, and only then |
| Trace completeness | Whether a run can be explained after the fact |
| Failure attribution | Whether each failure is located in a layer (E, T, C, L, O, V or G) |
| Cost and latency per case | Where the cost–quality–speed trade-off has landed |

## 9. Anti-patterns

- **The 1,000-page manual.** One giant instruction or knowledge file. Use a short map and small, single-purpose, versioned sources.
- **Rules without enforcement.** "Follow the policy" in a prompt is probabilistic. Add the validator, permission or gate.
- **Knowledge outside the project.** Decisions in chat, email or someone's head are invisible to the agent and to the next builder. Put them in the project folder with IDs.
- **One-shotting and premature completion.** Building everything at once, or declaring done without passing tests. Work story by story; a story is done only when its tests pass with evidence.
- **Undisclosed-harness evaluation.** A score moved because a source, workflow or judge changed, not because the Pod improved. Record readiness metadata with every run.
- **Trusting generated tests alone.** Add human-like end-to-end checks of the resulting state.
- **Over-constraining.** Rules so tight that valid work fails. Start narrow, measure, then widen.

## 10. Production boundary

These skills never create or push changes to production: on the target platform (Agensia or any other) or any downstream system. Lifecycle phases 2–5 describe design, verification and operation in a verified **non-production** target only; production release is a separate human-controlled process outside the skills. No gate, phase or lifecycle step waives this boundary.
