---
doc_id: <project-key>-agent-spec
title: Agent spec — <agent name>
artifact: agent-spec
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <agent working name>
platform: <generic | agensia | claude-agent-sdk | openai-agents | chatgpt>
gate: {G0: open, G1: open, G2: open, G3: open, G4: open, G5: open, G6: open, G7: open, G8: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Outcomes, value: "<n>"}
  - {label: Capabilities, value: "<n>"}
  - {label: Headline HL, value: "<HL0-HL2>"}
---

<!-- Project path: 2-pod/agent-spec.md. Neutral design record, written for every profile except `agensia` (which uses pod-spec.md).
     It is the human-readable index of the pack. It is not loaded at run time; the platform adapter is generated from the neutral files it links.
     Index canonical files by link and rule ID; do not copy policy into this file. Keep gaps visible as open items.
     "Pod" means the governed agent you design: a Pod on Agensia, an agent, assistant or GPT elsewhere. -->

> **Non-production only.** Never create or push changes to production — on the target platform (Agensia or any other) or any downstream system. Verify the platform and every downstream resource first. Unknown targets block operations. No design approval waives this rule.

# Agent spec — <agent name>

> **At a glance.** <agent name> serves <audience> by producing <named outputs>. It holds <n> capabilities at a headline level of <HL>. Biggest open item: <item>. Platform profile: <profile>; design status: <draft | reviewed>; nothing has been applied to any target.

## 1. Document control

| Field | Value |
|---|---|
| Document ID | <doc_id> |
| Version / status | <0.1 / draft> |
| Owner (accountable role) | <role> |
| Reviewers | <roles> |
| Gate reached | <G0–G8, with date> |
| Upstream | <requirements baseline, research index, or none> |
| Change history | <link to change log, or "see git history"> |

## 2. Overview diagram

```mermaid
flowchart LR
  U["Audience: <role>"] --> A["Agent: <name>"]
  A --> C1["Capability C1"]
  A --> C2["Capability C2"]
  C1 --> K["Knowledge packs"]
  C2 --> T["Tools (see tools-and-permissions.yaml)"]
  T --> G{"Approval gate HC-###"}
  G -->|approved| W["Write, then read-back"]
  G -->|rejected or expired| E["Escalate to <role>"]
  A --> D["Decision service DS-###"]
```
*Figure 1 — Replace the nodes with this agent's real capabilities, gates and services. Keep one box per capability.*

## 3. Identity and mission

- **Name and role:** <e.g. "Accounts Payable Assistant">
- **Mission (one sentence):** <the outcome this agent exists to deliver>
- **Specialists in the role:** <none, or names; see section 7>
- **Out of scope for the whole agent:** <what it never does>

## 4. Audiences

| Audience | Needs | Reading level and language | Channel |
|---|---|---|---|
| <role> | <what they need from the agent> | <level, language> | <chat, email, ticket> |

## 5. Outcomes

One named output per outcome. Add a row only when the output is named.

| ID | Outcome | Beneficiary | Named output | Exclusions | Owner goal (target / floor) | Golden set |
|---|---|---|---|---|---|---|
| OUT-01 | <result> | <who> | <the single output> | <what is not included> | <metric, target, floor> | <3-verify/goldens/… or not yet> |

## 6. Capabilities

Each capability has a card in `capabilities/<name>.md`. The "Use when…" text is what a platform reads to decide whether to invoke it, so keep it specific.

| ID | Name | Use when… | Procedure | Output | HL proposed | HL confirmed |
|---|---|---|---|---|---|---|
| CAP-01 | <name> | <trigger sentence> | [capabilities/<name>.md](capabilities/<name>.md) | OUT-01 | HL1 | not yet |

## 7. Specialists

| ID | Name | Delegate when… | Instructions | Tool subset | Model tier | Returns |
|---|---|---|---|---|---|---|
| SP-01 | <name or "none"> | <trigger> | <link or section> | <tools from the registry> | <tier> | <final message or typed result> |

## 8. Knowledge packs

Authoring view in `knowledge/<pack>/`. A pack is versioned, owned and ranked; see the profile for how a platform holds it.

| Pack | Serves | Owner | Version | Effective from / to | Authority rank | Conflict policy | Refresh rule |
|---|---|---|---|---|---|---|---|
| <pack id> | CAP-01 | <role> | <vX.Y> | <date / date> | <rank> | <rule> | <when re-checked> |

## 9. Tools and permissions

Canonical file: [tools-and-permissions.yaml](tools-and-permissions.yaml). Summarise here; do not duplicate.

| Tool | Effect (read / write / irreversible) | Environment | HL | Approval | Enforced by |
|---|---|---|---|---|---|
| <tool name> | read | <env id> | HL0 | none | tool-availability |

Permission modes that bypass approvals must not be used for this agent.

## 10. Authority and escalation

| Case | Agent may | Agent must not | Escalate to | Channel | Timeout behaviour |
|---|---|---|---|---|---|
| <trigger> | <action> | <action> | <role> | <channel> | <fails closed: hold, then re-route> |

Stop rules and kill switch: <who may freeze the agent to HL0, how, and the review time>. Authority statements in `instructions.md` are guides; the controls that enforce them are listed in `harness.md`.

## 11. Approval gates

| ID | Before this action | Approver role | Evidence shown | Replies | Expiry | Receipt | Enforcement location |
|---|---|---|---|---|---|---|---|
| HC-001 | <irreversible or consequential action> | <role> | <what the approver sees> | approve / reject / request changes | <duration; expiry fails closed> | <where the durable record lands> | <approval-gate or per-call-gate> |

## 12. Decision services

| ID | Decision | Options and constraints | Policy source (pack and version) | Solver or tool | Approver | Returns to |
|---|---|---|---|---|---|---|
| DS-001 | <or "none"> | <summary> | <source> | <deterministic tool> | <role> | <workflow step> |

For each calculated choice, attach the review form with parameter classes, units, rules, sources, missing evidence, options and trade-offs. Keep the recommendation pending until the assigned human responds. Record the receipt separately from any later action.

## 13. Workflows

Registry: [workflows/workflows.yaml](workflows/workflows.yaml).

| Workflow | Output | Trigger | Approval step | Read-back | Status |
|---|---|---|---|---|---|
| WF-001 | OUT-01 | <event, request or schedule> | HC-001 | <what is compared> | specified |

## 14. Evaluation goals

| Outcome | Primary metric | Target | Floor | Strata (happy, edge, adversarial, out of scope) | Harness used | Run record |
|---|---|---|---|---|---|---|
| OUT-01 | <metric> | <value> | <value> | <counts> | <external tool> | <not run> |

Golden-set runs and the promote / hold / block gate run outside the platform. Evidence words are `specified`, `saved`, `verified`, `blocked`, `not run`.

## 15. Observability

| Record | Field | Where it lands | Retention | Redaction |
|---|---|---|---|---|
| Run | run or case ID, agent version, instruction version | <log or trace store> | <period> | <rule> |
| Approval | approver identity, decision, time, action parameters | <receipt store> | <period> | <rule> |
| Environment | environment ID and verification evidence | <log> | <period> | <rule> |

## 16. Environments

Registry: [environments.yaml](environments.yaml). Production entries are never a tool target.

| Environment | Kind | Verified | Evidence | Checked |
|---|---|---|---|---|
| <env id> | non-production | false | <none yet> | <date> |

## 17. Platform mapping

| Item | Value |
|---|---|
| Profile | <generic | agensia | claude-agent-sdk | openai-agents | chatgpt> |
| Profile reference | <references/profile-….md> |
| Adapter folder | `adapters/<profile>/` |
| Vendor documentation checked | <date, or n/a> |
| Adapter status | <not generated | generated, not applied | verified in non-production> |
| Known platform gaps | <e.g. no run IDs, no per-call gate> |

## 18. Open items

| ID | Item | Owner | Needed by gate | Status |
|---|---|---|---|---|
| OI-001 | <gap, unverified control or unrun baseline> | <role> | <G#> | open |

## 19. Approval

One row per gate, added when the gate is approved. An empty cell means not approved.

| Gate | Role | Name | Decision (approve / request changes) | Date | Version approved |
|---|---|---|---|---|---|
| G0 | Accountable owner | | | | |
| G8 | Governance reviewer | | | | |

Design approval covers the design only. It does not authorise any production change and it is not a runtime approval.
