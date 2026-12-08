# Agensia Harness

Turn a client's business need into a governed, tested agent design for any agent platform.

**Agensia Harness** is a plugin with three skills. Use them in order, or on their own. The governed agent you design is called a **Pod**: a Pod on Agensia, an agent, assistant or GPT on other platforms.

| Skill | Phase | Use it when | Gates |
|---|---|---|---|
| [`research-pod`](skills/research-pod/SKILL.md) | Discover | A new client need, a vague request, or you are not the process owner | D0 Intake · D1 Research plan locked · D2 Evidence and directions · D3 Playback confirmed |
| [`spec-pod`](skills/spec-pod/SKILL.md) | Specify | You need a PRD, FDS, role matrix, user stories, acceptance criteria, a sign-off or a change request | R0 Pack plan · R1 Outcome and scope · R2 Design review · R3 Baseline B1 |
| [`make-pod`](skills/make-pod/SKILL.md) | Build, verify, operate, evolve | You need to design, review or change the agent: outcomes, authority, knowledge, capabilities, workflows, tests | G0 Intake … G8 Emit and submission readiness |

Invoke them as `agensia-harness:research-pod`, `agensia-harness:spec-pod` and `agensia-harness:make-pod` (the exact form depends on your host). Installation for Claude, OpenAI Codex, ChatGPT, Gemini CLI, Copilot, Cursor and others: [docs/INSTALL.md](../../docs/INSTALL.md).

## How it works

```mermaid
flowchart TB
  subgraph S1["Step 1 · research-pod"]
    direction LR
    A1["Register sources<br/>user research · transcripts · web"] --> A2["Quote → finding<br/>with provenance"]
    A2 --> A3["Verify, benchmark,<br/>readiness audit"]
    A3 --> A4["2–3 directions<br/>+ client playback"]
  end
  subgraph S2["Step 2 · spec-pod"]
    direction LR
    B1["requirements.yaml<br/>(single source)"] --> B2["Lint + generate<br/>tables and diagrams"]
    B2 --> B3["PRD · User matrix · FDS<br/>stories · acceptance"]
    B3 --> B4["Signed baseline<br/>with hash receipt"]
  end
  subgraph S3["Step 3 · make-pod"]
    direction LR
    C1["Identity, outcomes,<br/>capabilities"] --> C2["Authority HL0–HL4<br/>escalation"]
    C2 --> C3["Knowledge packs,<br/>workflow registry"]
    C3 --> C4["Golden tests,<br/>contract, handoff"]
  end
  S1 -- "research-index.yaml" --> S2
  S2 -- "requirements.yaml" --> S3
  S3 -. "change requests diffed<br/>against the baseline" .-> S2
```

**What makes it different**

- **Nothing is assumed.** Every fact carries who said it (`OWN` owner, `DOC` document, `SME` expert, `OBS` observed, `WEB` web, `INF` inferred, `ASM` assumed, `SIM` simulated). Inferred, assumed, web or simulated facts can never justify a *must* requirement.
- **Requirements are code.** One `requirements.yaml` holds roles, process steps, requirements, acceptance criteria and tests. Documents, traceability tables and diagrams are generated from it, so they cannot drift.
- **Authority is explicit.** Every agent action has a harness level (HL0–HL4), an accountable human and an escalation path. Enforcement comes from permissions, validators and approval gates, never from prompt wording alone.
- **Every outcome is tested.** Each acceptance criterion has positive and negative tests; each agent outcome has a golden test set with an owner-signed target and floor.
- **Humans get readable documents.** One consistent, diagram-first template for the PRD, User and Role Matrix and FDS, rendered into a single HTML handover. Word or PDF copies are made on request.

## Platform profiles

`make-pod` designs the agent once, in platform-neutral files, then maps it onto one platform through a **profile**. Choose the platform at gate G0 and record it with `podkit init --platform <profile>`; if it is not decided yet, use `generic` and convert later without rework. The method, gates, evidence rules, harness levels and production prohibition are the same in every profile.

| Profile | Use when | Reference | Main outputs in `2-pod/` |
|---|---|---|---|
| `generic` | Platform not chosen, or one without its own profile (LangGraph, Copilot Studio, n8n, in-house) | [profile-generic](skills/make-pod/references/profile-generic.md) | `agent-spec.md`, `instructions.md`, `capabilities/`, `knowledge/`, `tools-and-permissions.yaml`, `environments.yaml`, `workflows/workflows.yaml`, `harness.md` |
| `agensia` | Agensia platform | [profile-agensia](skills/make-pod/references/profile-agensia.md) | Pod spec with paste-ready four-step fields, ontology packs, flat `upload/` set, Workflow registry, Decision Desk routes |
| `claude-agent-sdk` | Claude Agent SDK, Claude Code subagents and skills, Claude Managed Agents | [profile-claude-openai](skills/make-pod/references/profile-claude-openai.md) | Generic pack plus a Claude adapter: system prompt, subagents, skills, permission rules, hooks |
| `openai-agents` | OpenAI Agents SDK or Responses API | [profile-claude-openai](skills/make-pod/references/profile-claude-openai.md) | Generic pack plus an OpenAI adapter: agents, tools, handoffs, approvals, guardrails |
| `chatgpt` | ChatGPT plugins, skills or workspace agents | [profile-claude-openai](skills/make-pod/references/profile-claude-openai.md) | Generic pack plus ChatGPT settings: skills, knowledge files, actions with confirmation |

```mermaid
flowchart LR
  G["Generic design<br/>agent spec · instructions · capabilities<br/>knowledge · tools and permissions<br/>environments · workflows · harness"]
  G --> A1["adapters/agensia<br/>Pod spec · ontology · upload set"]
  G --> A2["adapters/claude-agent-sdk<br/>prompt · subagents · hooks · rules"]
  G --> A3["adapters/openai-agents<br/>agents · approvals · guardrails"]
  G --> A4["adapters/chatgpt<br/>skills · knowledge · actions"]
  G --> A5["Other platforms<br/>use the generic pack as is"]
```

Adapters are generated from the neutral files into `2-pod/adapters/<profile>/` and a human applies them in a verified non-production target. Vendor field names change quickly, so each profile records the date it was checked.

## When to use which skill

```mermaid
flowchart TD
  Q1{"Is the client need<br/>clear and confirmed?"}
  Q1 -- No --> R["research-pod"]
  Q1 -- Yes --> Q2{"Do you need signed,<br/>testable requirements?"}
  Q2 -- Yes --> S["spec-pod"]
  Q2 -- "No, internal and simple" --> M["make-pod"]
  R --> S --> M
  E{"Changing an existing Pod<br/>or a signed requirement?"} -- "Requirement" --> S
  E -- "Pod design" --> M
```

| Situation | Start with |
|---|---|
| New external client, unclear request | `research-pod` |
| Client meeting transcripts to make sense of | `research-pod` |
| Need a PRD, FDS, swimlanes or user matrix for sign-off | `spec-pod` |
| Client asks for something new after sign-off | `spec-pod` (change request) |
| Internal process, owner available, small scope | `make-pod` |
| Review or improve an existing agent | `make-pod` (retrofit review) |
| Did a change to the agent actually help? | `make-pod` (evaluation) |

## What you get

All files live in one project folder, created on first use. Full tree and naming rules: [project layout](skills/make-pod/references/project-layout.md).

| Folder | Contents |
|---|---|
| `0-research/` | Raw inputs (never edited), source register, quotes and findings, tensions, benchmark of similar projects, readiness audit, failure modes, candidate directions, playback, generated research index |
| `1-requirements/` | `requirements.yaml`; RP-01 PRD; RP-02 User and Role Matrix; RP-03 FDS (overview, Level 0, Level 1, swimlanes, checkpoint sequences, states, decision tables); RP-04 output specs; RP-05 story cards; RP-06 acceptance plan; RP-07 traceability; RP-08 baseline record; frozen versions |
| `2-pod/` | Agent spec, instructions, capability cards, knowledge packs, tools and permissions, environments, workflow registry, harness spec, and an adapter per platform (on Agensia: Pod spec with paste-ready fields, ontology packs, flat upload set) |
| `3-verify/` | Golden test sets, run records, verification log |
| `4-operate/` | Pod contract, deployment handoff, operating playbook, trace ledger |
| `5-evolve/` | Change requests, steering log, harness-level history |
| `handover/` | Single-file HTML handover pack |

## Key concepts

### What a Pod is made of

The terms below are platform-neutral; Agensia names are in brackets.

```mermaid
flowchart TB
  POD["Pod = one job role"] --> OUTC["Outcomes: one named output each"]
  OUTC --> ONTO["Knowledge pack (ontology): versioned sources, rules, templates"]
  OUTC --> TAL["Capabilities (Talents): 'Use when…' + procedure"]
  POD --> ROLE["Role and specialists (sub-roles): eight instruction sections"]
  TAL --> ENV["Permissions and control envelope + harness level"]
  TAL --> WFL["Workflow (saved Workflow) per repeatable output"]
  WFL --> HR["Human approval gate + receipt"]
  WFL --> DD["Decision service (Decision Desk) for calculated choices"]
  OUTC --> GOLD["Golden set: goal, target, floor"]
```

### Harness levels

| Level | Agent may | Human |
|---|---|---|
| HL0 Observer | Read, summarise, alert | Uses the output |
| HL1 Advisor | Draft, recommend | Does everything |
| HL2 Preparer | Prepare complete actions with evidence | Approves each action |
| HL3 Bounded executor | Reversible, in-policy actions | Reviews samples |
| HL4 Delegated operator | End to end within the envelope | Owns the risk; never for a new Pod |

New Pods start at HL0–HL2. Irreversible, financial, legal, clinical or personnel actions are never above HL2.

### The Pod as a harness

On any platform, the platform or SDK is the inner harness and your design pack is the outer harness. `make-pod` describes the outer harness in seven layers and lists, for each failure mode found in research, the **guides** that steer the agent beforehand and the **sensors** that check it afterwards.

| Layer | What it covers | Agensia example |
|---|---|---|
| Execution environment | Where the agent runs; verified non-production targets | Workspace, Converse, connector environments |
| Tools | What the agent can call | Connectors, Workflow task types |
| Context | Instructions, knowledge, capability procedures | Ontology packs, role messages, Talent Operations |
| Orchestration | Specialists, routing, workflows, decision services | Role hierarchy, Talent routing, Workflows, Decision Desk |
| Observability | Run IDs, receipts, traces | Run IDs, receipts, trace ledger |
| Verification | Golden sets, acceptance plan, promote / hold / block gate | Same |
| Governance | Harness levels, approvals, RACI, permissions, change control | Same |

When the same issue happens twice, it is logged and promoted: from a note, to a rule, to a validator or approval gate, to a regression test. Details: [platform profiles](skills/make-pod/references/platform-profiles.md) and [lifecycle](skills/make-pod/references/harness-lifecycle.md); the Agensia example is in the [Agensia harness model](skills/make-pod/references/agensia-harness-model.md).

### Working as a consultant

Most Pods are built by someone who is not the process owner. The skills tell you which role to ask, record who answered, play inferences back for confirmation and log every approval.

| Ask this role | For |
|---|---|
| Sponsor | Drivers, business goal, KPI baseline |
| Process owner | Outcomes, rules, harness levels, approvers, targets, signature |
| Performer or expert | Steps, inputs, volumes, exceptions, real cases |
| Data or system owner | Systems of record, classification, connector scope |
| Risk or compliance | Binding rules, prohibitions, retention |

A [TOGAF crosswalk](skills/make-pod/references/togaf-crosswalk.md) maps the deliverables to enterprise-architecture phases for teams that need it.

## Project toolkit

Each skill bundles `scripts/podkit.py` (Python 3.10+; a pure-Python YAML reader is bundled, so PyYAML is optional). Run it from your workspace:

```sh
python3 -I <skill-dir>/scripts/podkit.py <command> <project-folder> [options]
```

| Command | What it does |
|---|---|
| `init <dir> --key <slug> --title <t> --client <c> [--platform <profile>]` | Create the project folder for a platform profile (default `generic`); never overwrites |
| `status <dir> [--write]` | Phase, gates, counts, next step; `--write` refreshes the project README |
| `index <dir>` | Build the research index and benchmark matrix |
| `check <dir> --scope research\|spec\|pod\|all [--strict]` | Validate; every finding has a stable code and a fix. Exit 1 on errors, 2 if it could not assess |
| `generate <dir>` | Rebuild traceability, role matrices, PRD and FDS tables and diagrams |
| `baseline <dir> --version 1.0.0 [--finalise]` | Freeze the requirements with a SHA-256 receipt; finalise once signatures are recorded |
| `diff <dir> --from 1.0.0` | Compare against a baseline by requirement ID, with impact |
| `handover <dir>` | Build the HTML handover pack |

The handover page renders Markdown and diagrams with libraries loaded from `cdn.jsdelivr.net`; offline it shows the Markdown source.

## Production boundary

**Agensia Harness never creates or pushes changes to production, on the target platform (Agensia or any other) or in any downstream system.** That covers uploads, submissions, publication, edits, deletions, runs, schedules and writes through connected systems, whether by UI, API, script, connector or delegated agent. Platform operations need separate authorisation and verified non-production targets for the platform and every downstream system; unknown targets block the operation. No gate approval or user request waives this. Production release is a separate, human-controlled process outside these skills.

## Reference guides

| Guide | Use for |
|---|---|
| [Platform profiles](skills/make-pod/references/platform-profiles.md) | Choosing a profile, neutral vocabulary, where enforced controls live |
| [Generic profile](skills/make-pod/references/profile-generic.md) | The neutral design pack that every platform starts from |
| [Agensia profile](skills/make-pod/references/profile-agensia.md) | Pod spec, ontology packs, upload set, Workflows on Agensia |
| [Claude and OpenAI profile](skills/make-pod/references/profile-claude-openai.md) | Claude Agent SDK, OpenAI Agents SDK and ChatGPT adapters |
| [Project layout](skills/make-pod/references/project-layout.md) | Folder tree, rules, ID scheme, toolkit commands |
| [Harness lifecycle](skills/make-pod/references/harness-lifecycle.md) | Phases, harness layers, guides and sensors, steering loop |
| [Agensia harness model](skills/make-pod/references/agensia-harness-model.md) | Agensia components as harness parts; repeatable Workflows |
| [Agensia platform guide](skills/make-pod/references/agensia-platform-walkthrough.md) | Agensia Pod components and four-part configuration |
| [Transcript processing](skills/research-pod/references/transcript-processing.md) | Turning meetings into cited findings |
| [Benchmark method](skills/research-pod/references/benchmark-method.md) | Researching similar projects |
| [Evidence and verification](skills/research-pod/references/evidence-and-verification.md) | Provenance, verification, research checks |
| [Requirements as code](skills/spec-pod/references/requirements-as-code.md) | `requirements.yaml`, IDs, lint rules, baselines |
| [Diagram standard](skills/spec-pod/references/diagram-standard.md) | The ten required diagrams |
| [Handover documents](skills/spec-pod/references/handover-documents.md) | The consistent document template |
| [Workflow contract](skills/make-pod/references/workflow-execution-contract.md) | Workflow tasks, bindings, approvals, recovery |
| [Evaluation](skills/make-pod/references/pod-evaluation.md) | Owner goals, paired comparison, regression gates |

Release history: [CHANGELOG.md](CHANGELOG.md). Concepts and inspiration: [ATTRIBUTION.md](ATTRIBUTION.md). Licence: [Apache-2.0](../../LICENSE).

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

Catalog fingerprint: `c8ffcb685bf8528d592f916e01927f6a0a71f4c0d1915d64339b4d0203edb101`.
<!-- END SKILL CATALOG -->
