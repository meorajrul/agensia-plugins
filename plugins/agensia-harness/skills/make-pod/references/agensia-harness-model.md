# The Pod as a harness — how make-pod builds the outer harness on Agensia

Read at Stage 0 with `harness-lifecycle.md`, and again at G3, G6 and G8. This reference turns the Agensia Harness Lifecycle into concrete design work for make-pod: which platform component carries each part of the harness, what each component does and does not enforce, how requirements from spec-pod land on components, and how guides, sensors and repeatable Workflows are specified. It describes design practice and expected component responsibilities; confirm actual behaviour in an authorised non-production target. It grants no authority.

## Contents

- 1. The model in one picture
- 2. How the platform works: component responsibilities as harness parts
- 3. From requirements to components
- 4. Designing the seven layers, gate by gate
- 5. Guides and sensors register
- 6. Repeatable Agensia Workflows
- 7. Failure attribution
- 8. Evidence words
- 9. Checks before G6 and G8

## 1. The model in one picture

```mermaid
flowchart TB
  subgraph OUTER["Outer harness — built with these skills"]
    REQ["requirements.yaml<br/>roles · steps · checkpoints · tests"]
    ONT["Ontology packs<br/>flat upload set"]
    TAL["Talent Operations<br/>Use when… + bounded steps"]
    WF["workflows.yaml<br/>one Workflow per repeatable output"]
    HAR["Harness spec<br/>ETCLOVG + guides/sensors + HL"]
    GLD["Golden sets + run records"]
  end
  subgraph INNER["Inner harness — the Agensia platform"]
    ROLE["Role hierarchy<br/>8 System Message sections"]
    RET["Retrieval over ontology"]
    ROUTE["Talent routing"]
    ENG["Workflow engine<br/>task kinds, human_request"]
    DESK["Decision Desk"]
    CONN["Connectors"]
    COMP["Composer / Converse"]
  end
  REQ --> HAR
  ONT --> RET
  TAL --> ROUTE
  WF --> ENG
  HAR --> ROLE
  HAR --> CONN
  ENG --> DESK
  GLD -. "measures" .-> INNER
```

*Figure 1 — The Pod is the platform plus the design pack. make-pod writes the outer harness; the platform runs it.*

## 2. How the platform works: component responsibilities as harness parts

| Component | Harness job | What it can carry | What it does **not** prove |
|---|---|---|---|
| Pod (Role, Sub-roles) | Job-role identity and boundaries (L, G) | Mission, audience, voice, response format, authority statement, escalation, guardrails, Talent names | That a boundary is enforced; prompt wording is a guide |
| Outcome | The promise (V) | Who, task or decision, exclusions, one named output | That the output is produced or correct |
| Ontology | Context and knowledge (C) | Versioned rules, procedures, templates, vocabulary, exemplars | That a source was read; association is not retrieval |
| Talent | Triggered capability (L, T) | "Use when…" routing, required inputs, rule tables, steps, exact output layout, escalation | That routing selects it, or that a named tool is installed |
| Workflow | Repeatable execution (L, T, G) | Ordered task kinds, source and template bindings, human_request gates, one write per task, receipts | That the saved version runs, or that the business accepted the result |
| Decision Desk | Calculated choice (L, G) | Options, constraints, policy, solve, accepted result returned to the originating Workflow | Human acceptance or the resulting action |
| Connector | Tool access (T, E) | Scoped resources and operations | Every read or write capability; a connected account is not a permission test |
| Collection, Blueprint, schedule | Supporting context, planning, timing (C, L) | Saved work, plans, timers | Approval, execution or reusable knowledge |
| Composer, Converse | Presentation and interaction (O) | Views of current work and outputs | Persistence, freshness or a completed action |

Design rule: put each requirement on the component that **can carry** it, and put its proof on a sensor that **observes** it. If the only place for a control is a prompt, the control is a guide; record it as such and add a gate or validator for anything consequential.

## 3. From requirements to components

When a spec-pod pack exists, map `requirements.yaml` by type. Keep every ID; add make-pod IDs beside them.

| Requirement type | Lands on | Gate | Sensor that proves it |
|---|---|---|---|
| `FR` functional | Talent Operation steps; Workflow tasks | G2, G6 | Golden cases (happy, edge) on the named output |
| `AG` agent behaviour and authority | Harness level per Talent; Control Envelope (Know, Decide, Do); tool scope | G3 | Permission-denial and approval-bypass cases; control verification rows |
| `HC` human checkpoint | `human_request` task with allowed replies, timeout, rejection path, durable receipt | G4, G6 | Approve, reject, request-changes, timeout and restricted-actor cases; receipt read-back |
| `DR` data | Data and connector catalogue; Know boundary; retention | G0, G3 | No restricted field in outputs or logs outside the allow-list |
| `IR` integration | Connector scope; one write task + read-back | G3, G6 | Read-back after write; error and retry cases |
| `NFR` | Talent output limits, Workflow budgets, monitoring | G6, G8 | Metric acceptance criteria in run records |
| `SEC` `CMP` | Must-not list, guardrails, standards in ontology, approval tiers | G3, G5, G6 | Adversarial and out-of-scope strata (BLOCK on any failure) |
| `DT` decision table | Ontology decision-rule source; Desk model when a calculation is required | G4, G6 | Boundary-value cases for every rule branch |
| `OUT` output | Outcome definition; report-layout source; Workflow template task | G2, G6 | Format validity and binding-element checks |
| `TC` test | Golden-set seed in its stratum | G7 | Itself |
| `FM` failure mode (research) | Guides and sensors register | G3, G6 | At least one sensor row per FM |

Any design choice that departs from a baselined requirement goes through spec-pod change control before the gate passes.

## 4. Designing the seven layers, gate by gate

| Layer | Decide | Gate | Canonical place |
|---|---|---|---|
| E Execution environment | Target workspace and environment, verified non-production evidence, downstream resources, attachment status | G0 (verify before any operation), G8 | Harness spec ETCLOVG row; deployment handoff |
| T Tool interface | Connectors and scopes, task kinds per Workflow, which writes exist, read-back method | G3, G6 | Data and connector catalogue; `workflows.yaml`; control verification |
| C Context and memory | Ontology packs per outcome, source authority and freshness, role-binding source, what the role message may say | G5, G6 | Ontology packs; upload set; Pod spec System Message block |
| L Lifecycle and orchestration | Role and sub-roles, Talent triggers, Workflow order, escalation and Desk routes | G1, G2, G4, G6 | Pod spec; Talents; `workflows.yaml`; escalation table |
| O Observability | Run and step IDs, receipts, trace ledger fields, dashboard freshness | G6, G8 | Harness spec Prove; trace ledger; operating playbook |
| V Verification | Owner goal, strata, golden sets, readiness metadata, judge configuration | G7 | Golden sets; run records |
| G Governance | Harness levels, May and Must-not lists, approvals, RACI, permissions, stop rules, kill switch, change control | G3, G4, G8 | Harness spec; Pod Contract; CR log |

Fill the ETCLOVG table in the harness spec as each gate passes. A layer with no decision is an open item, not a pass.

## 5. Guides and sensors register

Every control is registered once in the harness spec as `GS-###`:

| Field | Meaning |
|---|---|
| kind | `guide` (before the act) or `sensor` (after the act) |
| method | `computational` (permission, schema, validator, script, read-back) or `inferential` (human review, evaluator model) |
| layer | E, T, C, L, O, V or G |
| control | What it is and where it lives (file, Workflow task, connector scope) |
| addresses | `FM-###` failure modes and requirement IDs |
| tests | Golden or acceptance case IDs that exercise it |
| status | `specified`, `verified` (observed for this configuration and version) or `blocked` |

Coverage rules:

1. Every `FM-###` has at least one guide **and** one sensor. A failure mode covered only by a guide is an open item at G3.
2. Every irreversible, financial, legal, clinical or personal action has a computational sensor or a human gate, plus a guide. A prompt rule alone fails G3.
3. Sensor messages say what failed and how to fix it, in words the Pod or the reviewer can act on.
4. A suppressed or bypassed sensor is a failure, logged to the steering log.
5. Inferential sensors (evaluator models) need their own check against human-labelled cases before their scores count.

## 6. Repeatable Agensia Workflows

A repeatable Workflow is the unit that turns a story into dependable execution. Specify each in `2-pod/workflows/workflows.yaml` (template `assets/template-workflow-registry.yaml`; contract `workflow-execution-contract.md`).

```mermaid
flowchart LR
  T[Trigger] --> R[document_intake / analysis<br/>read current inputs]
  R --> C[classification<br/>allowed labels]
  C --> P[document_template_output<br/>prepare action + evidence]
  P --> H{{human_request<br/>approve · reject · changes}}
  H -- approve --> W[erp_action / integration_action<br/>one write]
  W --> B[analysis<br/>read-back + receipt]
  H -- reject --> X[Return with reason]
  H -- timeout --> Y[Hold and escalate]
```

*Figure 2 — The default shape of a governed, repeatable Workflow: read, label, prepare, approve, one write, read back.*

Rules:

1. One reusable Workflow per repeatable named output (`OUT-##`). Stories that share an output share a Workflow; a story card's typed steps become tasks one to one.
2. Short, linear, single-purpose tasks. Each task names its inputs, bound source or template version, output, completion evidence and failure owner.
3. Every irreversible or consequential write is immediately preceded by a `human_request` (the `HC-###`) and followed by a read-back. The approval is checked before the write runs.
4. A required calculated choice goes to Decision Desk and its accepted result returns to the originating Workflow. Ordinary human review stays a `human_request`.
5. Bind templates and procedures to each Workflow independently; Pod association alone is not inheritance.
6. Status moves `specified → saved → verified`, or `blocked` with the dependency named. A saved Workflow is not a verified one; a run is not business acceptance.
7. Each Workflow lists the test IDs that exercise it, including approval, rejection, timeout and restricted-actor paths.

## 7. Failure attribution

When a golden case, acceptance check or live case fails, name the layer before changing anything:

| Symptom | Likely layer | First fix to consider |
|---|---|---|
| Wrong environment, missing resource, stale attachment | E | Re-verify the target; block dependent work |
| Tool call refused, wrong scope, write not read back | T | Connector scope, task kind, read-back step |
| Wrong or superseded source cited, answer without citation | C | Source version, authority rank, competency question coverage |
| Wrong Talent chosen, task skipped, Desk result not returned | L | "Use when…" text, Workflow order, Desk return binding |
| Run cannot be explained afterwards | O | Trace and receipt fields |
| Score moved but behaviour did not | V | Readiness metadata, evaluator audit, golden-set version |
| Action without approval, approval by wrong role | G | human_request gate, role binding, permission matrix |

Record the attribution in the run record. A repeated attribution becomes a steering-log entry.

## 8. Evidence words

Use these words exactly, in every file: **specified** (designed, not observed), **saved** (persisted and re-opened), **verified** (observed for this configuration and version, with evidence), **blocked** (unavailable or failed, dependency named), **not run** (planned check with no result). Never write "works", "enforced" or "ready" without the evidence that the word requires.

## 9. Checks before G6 and G8

- `python3 -I <skill-dir>/scripts/podkit.py check <project-root> --scope pod` reports no errors, or each finding is resolved or waived in writing.
- The ETCLOVG table has a decision for every layer.
- Every `FM-###` and every irreversible action is covered as section 5 requires.
- `2-pod/upload/` is flat, diagram-free and matches the ontology packs' source inventories.
- Every repeatable output has a Workflow, and every Workflow's tests exist in a golden set.
- Unverified required controls and unrun baselines are listed as open items; design completeness is reported separately from runtime readiness.
