# Platform profiles — one method, any agent platform

Read at Stage 0 of make-pod, before any platform-specific step. make-pod designs a governed agent ("Pod") the same way on every platform: outcomes, capabilities, authority, escalation, knowledge, workflows, tests and handoff. A **platform profile** then maps that neutral design onto one product's configuration. The method, gates (G0–G8), evidence rules, harness levels and production prohibition never change with the profile.

## Contents

- 1. Choose the profile
- 2. Neutral vocabulary
- 3. Concept × platform summary
- 4. Where an enforced control can live
- 5. What no platform enforces for you
- 6. Never change production — layered recipe
- 7. Adding a profile

## 1. Choose the profile

Ask at G0 which platform the agent will run on, and record it in `pod-project.yaml` as `project.platform` (`podkit init --platform …`). If the user does not know yet, use `generic`; the design converts later without rework.

| Profile | Use when | Reference | Main outputs in `2-pod/` |
|---|---|---|---|
| `generic` | Platform not chosen, or one without its own profile (LangGraph, Copilot Studio, n8n, in-house) | `profile-generic.md` | `agent-spec.md`, `instructions.md`, `capabilities/`, `knowledge/`, `tools-and-permissions.yaml`, `environments.yaml`, `workflows/workflows.yaml`, `harness.md` |
| `agensia` | Agensia platform | `profile-agensia.md` | Pod spec with paste-ready four-step fields, ontology packs, flat `upload/` set, Workflow registry, Decision Desk routes |
| `claude-agent-sdk` | Claude Agent SDK, Claude Code subagents/skills, Claude Managed Agents | `profile-claude-openai.md` | Generic pack plus a Claude adapter: system prompt, subagents, skills, permission rules, hooks |
| `openai-agents` | OpenAI Agents SDK or Responses API | `profile-claude-openai.md` | Generic pack plus an OpenAI adapter: agents, tools, handoffs, approvals, guardrails |
| `chatgpt` | ChatGPT plugins, skills or workspace agents | `profile-claude-openai.md` | Generic pack plus ChatGPT settings: skills, knowledge files, actions with confirmation |

Every profile starts from the **generic design**. Platform-specific values are an adapter on top, generated from the neutral files and never edited by hand where the profile says they are generated.

## 2. Neutral vocabulary

Skill files use the left column; profile files translate it.

| Neutral term (used in make-pod) | Meaning | Agensia | Claude Agent SDK | OpenAI Agents SDK |
|---|---|---|---|---|
| Pod / agent | An accountable job role with a mission and capabilities | Pod (Role) | Agent with system prompt | `Agent` |
| Specialist | Narrower delegated identity | Sub-role | Subagent (`agents`) | Handoff agent or agent-as-tool |
| Outcome | Who it serves, task or decision, exclusions, one named output | Outcome | Outcome (in spec) | Outcome (in spec) |
| Capability | Trigger ("Use when…") + bounded procedure + output | Talent + Operation | Skill (`SKILL.md`) or subagent | Tool / handoff description + procedure |
| Knowledge pack | Versioned, owned sources, rules and templates | Ontology pack + upload set | Skill `references/`, files, retrieval server | File search / vector store with attributes |
| Harness level HL0–HL4 | Which effects need which gate | Same | Permission rules, hooks, modes | Tool set, `needs_approval`, guardrails |
| Approval gate | Pause before an effect; approve, reject or request changes; expiry fails closed | `human_request` | `PreToolUse` hook / `canUseTool` / ask rules | `needs_approval` → interruption → approve/reject |
| Decision service | Deterministic calculation under approved policy, returned to the caller | Decision Desk | Custom tool with structured output | Function tool with typed output |
| Workflow | Repeatable ordered steps for one named output | Saved Workflow | Application code / workflow tool | Application code around the runner |
| Guides and sensors | Preventive and detective controls | Same | Same | Same |
| Golden set | Stratified test cases with signed target and floor | Same | External eval harness | External eval harness |
| Run record | Run ID, versions, calls, approvals, resulting state | Same | Session and tool-use IDs, telemetry | Traces, stored run state |

## 3. Concept × platform summary

| Concept | Generic artefact | Agensia | Claude Agent SDK | OpenAI Agents SDK | ChatGPT |
|---|---|---|---|---|---|
| Role and instructions | `instructions.md` (8 sections) | Pod Hierarchy system message | System prompt | `instructions` | Skill / agent instructions |
| Capabilities | `capabilities/<name>.md` | Talents | Skills or subagents | Tools, handoffs | Skills |
| Knowledge | `knowledge/<pack>/` + provenance | Ontology upload set (flat) | Files / skill references / MCP retrieval | File search | Knowledge files |
| Tools and permissions | `tools-and-permissions.yaml` | Connectors + Talent scope | Allow/deny rules, tool list | Agent tool list, MCP allowed tools | Actions, connectors, domain allow-list |
| Approval before action | Approval gates in `workflows.yaml` | `human_request` task | Hook or permission callback | `needs_approval` | Confirmation on consequential actions |
| Workflow | `workflows/workflows.yaml` | Saved Workflow | Your code + hooks | Your code + runner | Skill procedure (guide only) |
| Tracing | `observability` section of `harness.md` | Run IDs, receipts | Session IDs, telemetry | Built-in tracing | Not exposed |
| Evaluation | `3-verify/goldens/` | Golden sets (+ platform scores as hints) | External harness | External harness | Manual tests |
| Environments | `environments.yaml` | Verified non-production workspace | Workspace keys, sandbox | Projects, scoped keys | Workspace settings |

Profile files hold the exact field and API names. They change faster than this method; check the vendor's current documentation and record the date you checked.

## 4. Where an enforced control can live

A prompt rule is a guide. A control is enforced only when it lives in one of these places, and it is `verified` only when a test observed it working on this configuration:

1. **Tool availability** — the agent never receives the tool (strongest).
2. **Permission rules** — allow, ask or deny by tool and argument pattern.
3. **Per-call gate** — code that inspects each call before it runs and fails closed on error.
4. **Approval gate** — a pause that only a named human role can release.
5. **Server-side check** — the system being called refuses out-of-policy requests whatever the agent says.
6. **Environment boundary** — credentials and network that cannot reach production.

Record the location for every control in the harness spec's guides-and-sensors register and control verification table.

## 5. What no platform enforces for you

Keep these in the design pack and in external code or process, on every platform:

- Approver identity, role binding, separation of duties, approval expiry and durable receipts.
- Whether a downstream resource is production.
- Read-back after each write, idempotency and rollback of external systems.
- Knowledge versioning, supersession and authority ranking.
- Decision-service semantics (options, constraints, policy, acceptance, return).
- Golden-set runs, paired comparison and the promote / hold / block gate.
- Evidence for raising a harness level.

## 6. Never change production — layered recipe

The prohibition applies to **the target platform's production and every downstream production system**, whichever profile you use. No single setting proves it; layer it:

1. The agent holds only non-production credentials.
2. Network egress excludes production hosts.
3. Production tools and servers are absent from the agent's tool set.
4. A per-call check compares each target with `environments.yaml` and denies unknown or production targets, failing closed.
5. The called system refuses production writes server-side.
6. Every run record carries the environment ID and the verification evidence.

If any layer cannot be verified, the target is treated as unknown and dependent operations stop.

## 7. Adding a profile

A new profile is one reference file with: when to use it; the mapping of every row in sections 2–3 to exact current configuration names; where each enforced control can live; what must stay external; the adapter files it produces in `2-pod/adapters/<profile>/`; profile-specific pre-checks; and the date the vendor documentation was checked. It may add checks; it may never relax the method, the gates or the production prohibition.
