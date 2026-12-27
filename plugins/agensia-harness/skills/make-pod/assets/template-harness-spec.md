---
artifact: harness-spec
framework: agensia-harness
version: "0.1"
status: draft
owner: <accountable role>
updated: <YYYY-MM-DD>
name: <e.g. "AP Invoice Processing Agent Harness">
processes: [process-<apqc>-<slug>.md]
headline_hl: HL2
policy_constraints:
  - <e.g. "Payment release is human-only regardless of HL">
evidence_store: <where prove-records land>
review_cadence: monthly
kill_switch_roles: [<role 1>, <role 2>]
project: <pod-project.yaml, or none>                 # optional: Agensia Harness Lifecycle project manifest
requirements_baseline: <requirements pack version, e.g. B1 v1.0.0, or none>   # optional
---

> **Non-production only.** Verify the platform and downstream resources before operations. Never create or push changes to production on the target platform (Agensia or any other) or any downstream system; no production uploads, publication, edits, deletions, runs, schedules or connector writes. Unknown targets block operations. No design approval waives this rule.

# Harness Spec — <name>

## Harness layers (ETCLOVG)

> Agent = model + harness. The agent platform (Agensia, Claude Agent SDK, OpenAI Agents, ChatGPT or other) is the inner harness; this file specifies the outer harness. One row per layer. A layer with no guide or no sensor is an open item, not a pass. `verified` needs observed evidence for this configuration; `specified` is designed only; `blocked` is unavailable or failed.

| Layer | Platform components used | Design decision | Canonical artefact (file in the project) | Guides (feedforward) | Sensors (feedback) | Status |
|---|---|---|---|---|---|---|
| E Execution environment | <workspace, environment, connector environments> | <verified non-production target; label check> | <pod-spec.md#environment> | <GS-###> | <GS-###> | specified |
| T Tool interface | <connectors, Workflow task kinds, Talent Operation tool limits> | <which tools, which rights> | <workflows/workflows.yaml> | <GS-###> | <GS-###> | specified |
| C Context and memory | <ontology packs, role System Message, Collections, role-binding> | <sources, authority rank, freshness rule> | <ontology/ontology-<outcome>.md> | <GS-###> | <GS-###> | specified |
| L Lifecycle and orchestration | <Pod hierarchy, Talent routing, saved Workflows, schedules, Decision Desk return> | <routing, triggers, escalation> | <pod-spec.md, workflows/workflows.yaml> | <GS-###> | <GS-###> | specified |
| O Observability and operations | <run/step IDs, human receipts, Composer views, trace ledger> | <what is recorded, by whom> | <4-operate/trace-ledger.md> | <GS-###> | <GS-###> | specified |
| V Verification and evaluation | <golden sets, acceptance plan, promotion gate, platform pre-checks> | <owner goal, strata quotas> | <3-verify/goldens/goldens-<outcome>.md> | <GS-###> | <GS-###> | specified |
| G Governance and security | <HL0–HL4, control envelope, human_request gates, RACI, permissions, change control> | <HL per skill, approval tiers, kill switch> | <this file, Control verification table> | <GS-###> | <GS-###> | specified |

## Guides and sensors register

> A **guide** steers before the agent acts (rule text, template, permission scope). A **sensor** observes after and enables correction (validator, read-back, judge, review). Each is **computational** (deterministic: schema, script, permission, validator) or **inferential** (LLM judge, human review). Every failure mode (FM-###) from research appears in at least one guide row and at least one sensor row; feedback-only or feedforward-only coverage for an FM is an open item. A prompt rule is a guide, never a control. IDs are never reused.

| GS id | Kind (guide / sensor) | Mode (computational / inferential) | Layer | Control (what, where) | Failure mode addressed (FM-###) | Requirement / HC ids | Test ids | Status |
|---|---|---|---|---|---|---|---|---|
| GS-001 | guide | inferential | C | <ontology rule text, pack + section> | FM-001 | FR-001 | TC-001 | specified |
| GS-002 | sensor | computational | T | <read-back after write, Workflow task WF-001-T5> | FM-001 | HC-001 | TC-002 | specified |

## Skills covered

| Skill | From activity | Name | HL |
|---|---|---|---|
| S1 | A2 | | HL2 |

## Know — knowledge & data access

| Skill | KB / knowledge sources | Data objects (read) | Explicitly excluded |
|---|---|---|---|
| S1 | | | |

## Decide — autonomous decision scope

| Skill | May decide alone | Rule source | May NOT decide |
|---|---|---|---|
| S1 | | | |

## Do — permitted actions

| Skill | Action | Target system | System write cap | Mode at HL |
|---|---|---|---|---|
| S1 | | | HL2 | prepared, human approves |

## Prove — evidence requirements

| Skill | Evidence captured | Where | Retention |
|---|---|---|---|
| S1 | | | |

### Control verification

> This table is the sensor evidence for G-layer controls: cross-reference the GS ids from the register above in the first column (e.g. `C1 / S1 / GS-002`). One row per required enforcing control. A prompt instruction is not enforcement. Status: `specified` = designed but untested; `verified` = evidence for this configuration/version; `blocked` = unavailable or failed. Revalidate on relevant changes. G0–G8 approve the design; runtime approval authorizes only the recorded action within its scope.

| Control ID / skill | Rule + action / target | Preconditions / approval evidence | Enforcement location + owner | Denial / rejection / expiry / failure behavior | Test ID + observed call/state evidence + config/version/date | Status |
|---|---|---|---|---|---|---|
| C1 / S1 / GS-002 | <read/write/action limits> | <inputs, permission, approver, specific action parameters> | <tool scope / validator / approval gate; not prompt-only> | <hold / escalate / bounded recovery> | <not run until observed> | specified |

**Context and tool-loop limits:** <relevant source retrieval; source locators retained; tool-call/retry/output budgets; recover authoritative evidence/approval after context loss or hold the action>

## Escalate — triggers, targets, channels

| Trigger | From skill | Escalate to | Channel | Timeout behavior |
|---|---|---|---|---|
| | S1 | | | |
| rule breach / novel case | any | | | freeze skill to HL0 |

## Learn — feedback loop

| Signal | Captured how | Feeds into |
|---|---|---|
| Approval/rejection outcomes | checkpoint records | KB update proposals (human-reviewed) |
| Corrections (≥3 similar) | corrections log | process card version bump |

## HL change history

| Date | Skill | From → To | Evidence / approver |
|---|---|---|---|
| | | | |
