# Agensia Harness

The plugin is `agensia-harness`. It has three skills that form the Pod chain: `research-pod` (Step 1), `spec-pod` (Step 2) and `make-pod` (Step 3). Invoke them as `agensia-harness:<skill>`.

**In one line:** find out what the client wants, agree it in a signed requirements pack, then turn it into a governed Agensia Pod. Every answer is traced to who said it, every agent action has an explicit harness level, and every outcome has a test set. Nothing goes live without a named human approving it.

Download installable ZIPs from [GitHub Releases](https://github.com/meorajrul/agensia-plugins/releases/latest). [Installation guide](../../docs/INSTALL.md).

## Pod chain · 1.3.0 · 2026-12-04

Steps 1 and 2 are new and **recommended, not mandatory**: `make-pod` still runs on its own. Use them for external clients, vague requests, or when the builder is not the process owner. The signed baseline gives the delivery team documentary evidence when the client later asks for changes.

```mermaid
flowchart LR
  subgraph S1[Step 1 research-pod]
    I1[Ingest material] --> I2[Ranked interview rounds]
    I2 --> I3[Approved research plan]
    I3 --> I4[Multi-source research]
    I4 --> I5[2-3 Pod outcome options]
    I5 --> I6[Client playback D2]
  end
  subgraph S2[Step 2 spec-pod]
    R1[PRD - R1] --> R2[FDS swimlanes + RACI + permissions]
    R2 --> R3[Output specs + story-workflow cards - R2]
    R3 --> R4[Acceptance plan + RTM]
    R4 --> R5[Signed baseline B1 - R3]
  end
  subgraph S3[Step 3 make-pod]
    G0[G0 imports pack] --> G8[G0-G8 design gates]
  end
  I6 --> R1
  R5 --> G0
  R5 -. later requests .-> CR[Change request: classify vs baseline]
  CR -. reopens .-> G8
```

| Step | Skill | Produces | Gates |
|---|---|---|---|
| 1 | `research-pod` | Discovery brief with claim register (`OWN` `DOC` `SME` `OBS` `WEB` `INF` `ASM` `SIM`), clarification log, research plan and dossier, candidate Pod directions, client playback | D0 intake · D1 research plan · D2 playback confirmed |
| 2 | `spec-pod` | RP-01 PRD · RP-02 FDS · RP-03 expected-output specs · RP-04 story-workflow cards · RP-05 acceptance plan · RP-06 RTM · RP-07 baseline record and CR log | R0 pack plan · R1 outcome and scope · R2 design · R3 baseline B1 |
| 3 | `make-pod` | Pod spec, harness, ontology packs, golden sets, Workflow specs, Pod Contract (design baseline B2) | G0–G8 |

**What changed in behaviour:** research-pod will not let inference, web findings or simulated stakeholders count as client confirmation. spec-pod writes one testable requirement per row, designs each user story as a typed agentic workflow with human checkpoints, separates binding output structure from variable wording, refuses to record signatures without evidence, and classifies later requests as change, defect, clarification, failed assumption or supplier-initiated. make-pod imports an existing pack at Stage 0, keeps every harness level proposed for G3, and routes departures from a baselined requirement to change control.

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

| File | Purpose |
|---|---|
| `pod-charter-<slug>.md` | Why: drivers, goals, stakeholders, scope (consultant mode) |
| `process-<apqc>-<slug>.md` + `sipoc-raci-<slug>.md` | How the work runs today and who decides |
| `pod-<role>-<subrole>.md` | The Pod spec and paste-ready platform fields |
| `harness-<slug>.md` | Control Envelope and control verification |
| `data-connector-<slug>.md` | Data objects, connectors, environments |
| `ontology-<outcome>.md` | Knowledge pack per outcome + flat upload set |
| `goldens-<outcome>.md` | Signed goal + test cases per outcome |
| `role-binding-<slug>.md` | Role → current holder and cover (uploaded as a source) |
| `pod-contract-<slug>.md` | Playback log and signed design agreement |
| `discovery-brief-<slug>.md`, `discovery-playback-<slug>.md` | research-pod: confirmed client intent and playback |
| `prd-`, `fds-`, `output-spec-`, `story-workflows-`, `acceptance-plan-`, `rtm-<slug>.md` | spec-pod: requirements pack volumes RP-01 to RP-06 |
| `baseline-<slug>.md`, `cr-log-<slug>.md` | spec-pod: signed baseline B1, manifest and change requests |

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

Catalog fingerprint: `56a145c37e4680356a233c93511e39465248bbcee0c08b493787311cbd5db635`.
<!-- END SKILL CATALOG -->
