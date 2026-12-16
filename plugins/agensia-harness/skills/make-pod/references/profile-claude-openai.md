# Profile — Claude Agent SDK, OpenAI Agents SDK and ChatGPT

Read at Stage 0 when `project.platform` is `claude-agent-sdk`, `openai-agents` or `chatgpt`, again at G3, G4, G6 and G8, and before any adapter is written. This file maps the neutral design (see `platform-profiles.md`) onto three vendor families. The method, gates G0–G8, evidence words, harness levels HL0–HL4 and the production prohibition are unchanged: this profile may add checks and never relaxes one.

> **Vendor names change quickly.** Every vendor field, API, flag or limit below was read in the vendor's own documentation and marked **checked 8 Dec 2026 — verify current docs**. Where a name could not be confirmed it is marked *unverified*. Nothing here was executed. Pin SDK versions in the adapter README and re-check before each G6 and G8.

> **Non-production only.** Never create or push changes to production — on the target platform (Agensia or any other) or any downstream system. This profile produces design and configuration text for a human to review and apply in a verified non-production target. No design approval waives this rule.

## Contents

- 1. When to use each platform
- 2. What the generic pack produces first
- 3. Neutral concept to configuration: Claude Agent SDK
- 4. Neutral concept to configuration: OpenAI Agents SDK
- 5. Neutral concept to configuration: ChatGPT
- 6. Where enforced controls live (ordered)
- 7. HL0–HL4 to configuration
- 8. What must stay external
- 9. Adapter files in `2-pod/adapters/<profile>/`
- 10. Profile pre-checks before G6 and G8
- 11. 2026 changes: retired and shut-down services
- 12. Uncertainties
- 13. Sources

## 1. When to use each platform

| Profile value | Choose it when | Do not choose it when |
|---|---|---|
| `claude-agent-sdk` | The agent runs as your own application or as Claude Code subagents and skills, and you can write hooks and orchestration code. Also covers the Claude API and Claude Managed Agents (beta) where noted. | You need a no-code builder only (then compare `chatgpt`, or use `generic`). |
| `openai-agents` | The agent runs as your own application on the OpenAI Agents SDK or the Responses API, with code you control for approvals, guardrails and storage of run state. | You planned to use Agent Builder, the Assistants API or Evals: all are shut down (section 11). |
| `chatgpt` | The agent lives inside ChatGPT: a plugin with skills, or a Workspace Agent. The audience is ChatGPT users and you accept that step order, output schemas, run IDs and evaluation are not native. | The agent must be able to prove deterministic step order or hold run IDs: build the runner in code (`openai-agents` or `claude-agent-sdk`) and expose it to ChatGPT as a tool. |

The three profiles share one reference because they share one design pack and most of the same external controls. If you are unsure, start with `generic`, finish the neutral design, then convert.

Custom GPTs are retiring (section 11). For new work use a ChatGPT plugin or a Workspace Agent, and treat GPT-specific settings below as migration notes only.

## 2. What the generic pack produces first

Every profile starts from the generic design: see [`profile-generic.md`](profile-generic.md). Complete these neutral files in `2-pod/` first, and review them at G3–G6 before generating any adapter:

| Neutral file | Holds |
|---|---|
| `agent-spec.md` | Identity, audiences, outcomes (one named output each), capabilities, specialists, authority, gates, decision services, evaluation, observability, environments |
| `instructions.md` | Eight-section system instructions: no knowledge, no procedures |
| `capabilities/<name>.md` | One capability card each: trigger, inputs, steps, rules, output template, exclusions, escalation, HL |
| `knowledge/<pack>/` | Versioned sources with provenance (authoring view) |
| `tools-and-permissions.yaml` | Every tool, its effect (`read`, `write`, `irreversible`), environment, HL, approval ID and enforcement location |
| `environments.yaml` | Environment registry with verification evidence |
| `workflows/workflows.yaml` | Workflow registry, approval and read-back steps |
| `harness.md` | ETCLOVG table, guides and sensors register, control verification table |

The adapter is generated from these files. Never edit an adapter file by hand to change behaviour: change the neutral file, regenerate, and re-verify the control.

## 3. Neutral concept to configuration: Claude Agent SDK

Applies to the Claude Agent SDK (Python and TypeScript) and, where stated, to Claude Code settings, the Claude API and Claude Managed Agents. All names **checked 8 Dec 2026 — verify current docs**.

| Neutral concept | Configuration or API name | Notes and limits |
|---|---|---|
| Agent and instructions | `systemPrompt` (TypeScript) or `system_prompt` (Python): a string, or a preset object `{type: "preset", preset: "claude_code", append: …}`. Python also accepts a file form. `CLAUDE.md` loads only through `settingSources` (`"project"`, `"user"`). Managed Agents: the agent's `system` field. | If you omit the system prompt you get a minimal one without the preset's safety instructions. State the prompt explicitly. Instructions are a guide, not a control. |
| Specialists | `agents: {name: AgentDefinition}` with `description`, `prompt`, `tools`, `disallowedTools`, `model`, `skills`, `mcpServers`, `permissionMode`, `maxTurns`, `background`. Invoked through the `Agent` tool (shown as `Task` in `system:init`). File form: `.claude/agents/*.md`. Managed Agents: `multiagent`. | Context is isolated: only the final message returns. Spawn depth and concurrency are capped by `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (default 3) and `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`. A subagent is chosen by its `description`, so write it as "Use when…". |
| Capabilities | Agent Skill: `skills/<name>/SKILL.md`, model-invoked from frontmatter `description` / `when_to_use`; `/name` dispatches directly; `disable-model-invocation`, `user-invocable`; the `skills` option is an allow-list (`"all"` or names). | Skills load only through `settingSources` or `plugins`. The file name `SKILL.md` keeps its upper case. A skill is a guide: its procedure steers and does not enforce. |
| Knowledge | Files read with `Read`, `Grep`, `Glob`; skill `references/` (loaded as needed); an MCP retrieval server; `CLAUDE.md`. Managed Agents: skills plus Files API mounts (`mount_path`). | No managed retrieval index was found in the SDK documentation (*unverified* absence). Skills have no version field (only free-form `metadata`), so knowledge versioning, supersession and authority ranking are yours: keep only current sources in the path the agent can read. |
| Tools and permissions | Built-ins (`Read`, `Edit`, `Write`, `Bash`, `WebFetch` …). Custom tools: `tool()` or `@tool` wrapped by `createSdkMcpServer` / `create_sdk_mcp_server`, passed through `mcpServers`. Names follow `mcp__<server>__<tool>`. Annotations `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`. Availability: `tools`, bare name in `disallowedTools`. Rules: `allowedTools` / `disallowedTools` with patterns, and settings `permissions.allow`, `ask`, `deny`. Modes: `default`, `dontAsk`, `acceptEdits`, `plan`, `auto`, `bypassPermissions`. | Annotations are metadata, not enforcement. Deny rules match **as written**: `Bash(rm *)` can be slipped by `/bin/rm`, and an `Edit(...)` deny does not stop a script the agent runs. Use the sandbox for OS-level limits. **Bypass modes must not be used for these Pods** (section 6). |
| Approval gate | `PreToolUse` hook returning `hookSpecificOutput.permissionDecision` of `allow`, `deny`, `ask` or `defer` (with `permissionDecisionReason`, `updatedInput`). `canUseTool` (Python `can_use_tool`) callback returning allow or deny. `permissions.ask` rules. TypeScript custom tool `permission_policy: "always_ask"` (version 0.3.301 or later). `defer` ends the turn with `stop_reason: "tool_deferred"` so a long wait can exit the process. Managed Agents: `permission_policy: always_ask`, then `session.status_idle` with `requires_action`, then the client sends `user.tool_confirmation` with allow or deny. | The callback and hook carry **no approver identity**: you supply it. `canUseTool` is never reached for calls already approved by `allowedTools`, `acceptEdits` or `bypassPermissions`. Python needs streaming input and a dummy `PreToolUse` hook as the documented workaround. Custom tools in Managed Agents run client-side and are **not** governed by permission policies. |
| Escalation | No native escalation to a named human role. Use: deny with a message; `AskUserQuestion` (1–4 questions, **not available inside subagents**); `PermissionRequest` and `Notification` hooks to alert a channel; a custom tool that opens a ticket. | Escalation routing, role, channel and timeout are specified in `agent-spec.md` and implemented in your code. |
| Decision service | No native equivalent. A custom tool returns `structuredContent` (TypeScript) or JSON text; validate with `outputFormat`; gate acceptance with a hook. | Decision semantics (options, constraints, policy, acceptance, return) stay in the neutral decision-service specification. |
| Workflow | Your application code around `query()` or `ClaudeSDKClient`, plus hooks. TypeScript `Workflow` tool (0.3.149 or later) for script-orchestrated multi-agent jobs. Managed Agents: scheduled deployments. | A skill holds procedure text (a guide). Order of approval and read-back must be enforced by code and hooks. |
| Output schema | `outputFormat: {type: "json_schema", schema}` (Python `output_format`) returning `structured_output`; JSON Schema draft-07. Failure result `error_max_structured_output_retries`. Claude API: `strict: true` on tools. | `format` keywords are not enforced. Keep human-readable templates in skill `references/`. |
| Tracing | Stream fields `session_id`, `tool_use_id` (pairs `PreToolUse` and `PostToolUse`), `parent_tool_use_id`, `agent_id` (TypeScript). OpenTelemetry: `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `OTEL_TRACES_EXPORTER`, `OTEL_METRICS_EXPORTER`, `OTEL_LOGS_EXPORTER`; traces are beta and need `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`. Spans include `claude_code.interaction`, `.llm_request`, `.tool`, `.tool.blocked_on_user`, `.tool.execution`, `.hook`. Events `claude_code.tool_decision`, `claude_code.tool_result`. `OTEL_RESOURCE_ATTRIBUTES` carries attributes such as `enduser.id`. | Content is redacted by default. Add the environment ID and case ID as resource attributes or in your own log. |
| Evaluation | No hosted agent-regression gate found. The Console Evaluation tool is prompt-level. Use an external harness; Promptfoo has an `anthropic:claude-agent-sdk` provider. | Golden sets, paired comparison and the promote / hold / block gate run outside the SDK. |
| Environments | Console workspaces with workspace-scoped API keys, spend and rate limits. `sandbox.enabled`, `sandbox.network.allowedDomains`, `sandbox.filesystem.*`. Managed Agents environments (cloud or self-hosted sandbox). Org policy: `deniedMcpServers`, `allowedMcpServers`. | The sandbox proxy filters by hostname without TLS inspection, so domain fronting is possible. Pair it with credentials that cannot reach production. |
| Versioning | Your application release in git. Plugin `version` in `.claude-plugin/plugin.json`. Managed Agents: `version` starts at 1 and increments; `agents.versions.list`; a version mismatch returns 409; running sessions keep their toolset; `archive` is read-only and irreversible. | Whether a Managed Agents session without overrides pins an agent version is not stated (*unverified*). |
| Read-back and receipts | `PostToolUse` hook can add `additionalContext` or replace output (`updatedToolOutput`). A real read-back is a separate read call ordered by your code. Receipts: hook logs keyed by `tool_use_id` plus the OpenTelemetry events. | `enableFileCheckpointing` with `rewindFiles(uuid)` covers only Write, Edit and NotebookEdit in the main conversation; it is not Bash, not subagent edits, and not a reversibility guarantee. |

Run-time limits worth recording in the adapter: `maxTurns`, `maxBudgetUsd` (result `error_max_budget_usd`). Freeze switch: `setPermissionMode("dontAsk")` turns every prompt into a denial, which gives an observe-only state.

## 4. Neutral concept to configuration: OpenAI Agents SDK

Applies to the OpenAI Agents SDK (Python and JavaScript) and the Responses API. All names **checked 8 Dec 2026 — verify current docs**.

| Neutral concept | Configuration or API name | Notes and limits |
|---|---|---|
| Agent and instructions | `Agent(name=…, instructions=…, model=…, model_settings=…)`. | Reusable prompt objects (`v1/prompts`) are shut down: keep instructions in your own version-controlled files. |
| Specialists | Handoffs: `handoffs=[agent]` or `handoff()`, with `handoff_description`. Manager pattern: `agent.as_tool(tool_name, tool_description, needs_approval=…)`. Agents API: `multi_agent: {enabled, max_concurrent_subagents}`. | Handoffs transfer control; `as_tool` keeps the manager in charge. Tool guardrails do not cover handoffs (section 6). |
| Capabilities | The tool `description` (a `function_tool` docstring) and `handoff_description`, plus instructions. The Agents API loads skills from `environment.capability_directories`. | No native `SKILL.md` loader was found in the Agents SDK (*unverified*). Compile each capability card into a tool or handoff description and the agent instructions. |
| Knowledge | `FileSearchTool` (hosted) with vector stores: Responses form `{type: "file_search", vector_store_ids, max_num_results, filters, ranking_options}`. Vector-store file `attributes` can carry version, effective-date and authority metadata for filters. `vector_stores.search` is the retrieval API. | No native supersession. Use `attributes` plus `filters` to exclude superseded sources, and verify with a test that a superseded source is never returned. |
| Tools and permissions | `function_tool`; hosted `WebSearchTool`, `FileSearchTool`, `CodeInterpreterTool`, `HostedMCPTool`, `ImageGenerationTool`; `ShellTool`, `ApplyPatchTool`, `ComputerTool`; local MCP `MCPServerStdio`, `MCPServerSse`, `MCPServerStreamableHttp`. Responses `{type: "mcp", server_label, server_url, allowed_tools, require_approval}`. | The agent's `tools` list is the allow-list. MCP `allowed_tools` narrows a server. Project API keys and service-account keys scope the credential. |
| Approval gate | `needs_approval=True` or an async callable on `function_tool`, `Agent.as_tool`, `ShellTool`, `ApplyPatchTool`. MCP `require_approval`. `HostedMCPTool(tool_config={"require_approval": "always"}, on_approval_request=…)`. The run pauses with `result.interruptions` (`ToolApprovalItem`); then `state.approve()` or `state.reject(…, rejection_message=…)`; then resume with `Runner.run(agent, state)`. Responses: `mcp_approval_request` and `mcp_approval_response{approve, approval_request_id}`. | Malformed or non-object arguments force manual approval, so the base state fails closed. `on_approval` alone does **not** switch approval on. `always_approve` and `always_reject` are sticky: do not use them for Pods. You supply approver identity and store the receipt. |
| Escalation | Handoffs are agent-to-agent. Human escalation is an approval interruption or a tool that opens a ticket. A guardrail tripwire raises `InputGuardrailTripwireTriggered` and halts the run. | Route, role, channel and timeout are specified in the neutral pack and coded by you. |
| Decision service | No native equivalent. A `function_tool` with a typed return; `output_type` for structured output. | Semantics stay in the neutral specification. |
| Workflow | Your code: `Runner`, agents and `RunState`. Agent Builder workflows are gone. Agents API sessions (beta). | Approval semantics of the Agents API are not documented on its overview page (*unverified*). |
| Output schema | `output_type=<Pydantic model>` for structured outputs. | Generate the model from the neutral JSON Schema, not the other way round. |
| Tracing | On by default. `trace(workflow_name, trace_id="trace_<32 alphanumerics>", group_id, metadata)`. Span types: agent, generation, function, guardrail, handoff, custom. `add_trace_processor()` and `set_trace_processors()`. Off switch `OPENAI_AGENTS_DISABLE_TRACING=1`. | `trace_include_sensitive_data` defaults to **true**: set it deliberately. Tracing is not available for zero-data-retention organisations. Use `group_id` for the case or run ID. |
| Evaluation | External harness only. OpenAI points to Promptfoo. | The Evals API, dashboard and graders are shut down. A Promptfoo provider for Agents SDK apps was not verified. |
| Environments | API projects isolate resources, membership and usage. Project service accounts and scoped keys. | One project per environment. |
| Versioning | Your code and git. Store your own code version with a serialised `RunState`. | Agents API definitions are passed inline; versioning is undocumented (*unverified*). |
| Read-back and receipts | `tool_output_guardrails` inspect results. A read-back is a separate call ordered by your code. Receipts: stored `RunState` JSON plus function and guardrail spans. | You own retention of the stored state. |

## 5. Neutral concept to configuration: ChatGPT

Applies to a ChatGPT plugin, a Workspace Agent, and (while it lasts) a custom GPT. All names **checked 8 Dec 2026 — verify current docs**.

| Neutral concept | Configuration name | Notes and limits |
|---|---|---|
| Agent and instructions | Workspace Agent: instructions set in the builder. Plugin: the instructions become a `skills/<name>/SKILL.md` (frontmatter `name`, `description`). GPT: Instructions field (an 8,000-character limit is community-reported only). | Instructions are a guide. |
| Specialists | None. A plugin bundles several skills, which are not separate agents. Sub-agents in Workspace Agents are not documented (*unverified*). | Model specialists as separate skills and say so in the spec. |
| Capabilities | Plugin skills; Workspace Agent: add, upload or select a skill. GPT conversation starters are examples, not triggers. | Skill text steers and does not enforce. |
| Knowledge | Workspace Agent Files (512 MB per file, 10 GB per agent). Plugin skills carry reference files. GPT Knowledge (up to 20 files, 512 MB each). | Retrieval is opaque with no version filters: upload **only current** files and delete superseded ones. |
| Tools and permissions | Plugin `mcp.json` (MCP servers) and `.app.json`; Workspace Agent tools, apps and custom MCPs; GPT Actions (an OpenAPI schema with auth none, API key or OAuth). Apps declare `readOnlyHint`, `destructiveHint`, `openWorldHint`. Workspace action domain allow-list (Enterprise and Edu). Workspace Agent RBAC toggles ("Enable agents", "Enable agent building", "Enable agent publishing"). Connector Action Constraints ("Add constraint"). | OpenAI states annotations do not replace authorisation, validation or confirmation in your server. Constraints do not filter data a connector returns. Custom GPT actions do **not** transfer to plugins. |
| Approval gate | GPT Action `x-openai-isConsequential: true` makes ChatGPT always ask, with no "Always allow" (default: GET false, other methods true). Workspace Agent write actions: "Always ask" (default), "Never ask", "Custom approval". Apps: confirmation driven by annotations. | **Never choose "Never ask" for these Pods.** Approver identity, expiry and receipts are not exposed. |
| Escalation | None beyond user confirmation. A Workspace Agent can post to Slack channels. | Route the escalation through the backend you control. |
| Decision service | No native equivalent. An Action or MCP tool. Code interpreter is not a policy engine. | |
| Workflow | No deterministic step engine. Skills hold procedure text (a guide). Workspace Agent schedules and channels (ChatGPT, Slack, API). | Enforce step order, approval and read-back server-side. |
| Output schema | None native. Text templates in instructions or knowledge (a guide). | Validate in the backend. |
| Tracing | No exposed run IDs. The Workspace Agent API returns `202 Accepted` with no body and no run ID. Agent Analytics shows counts only. | Keep run IDs, receipts and environment IDs in the MCP server or Action backend logs. |
| Evaluation | None native. Test manually before publishing. | Scripted runs against the backend; record results as evidence. |
| Environments | Workspace-level only. Drafts versus published versions. No development or production tier documented. | Use a separate non-production workspace and a backend that refuses production. |
| Versioning | Workspace Agent: shared draft, publish new versions, version history and republish. Plugin `version` in `plugin.json`. GPT version history. Migration uses the latest published GPT version. | |
| Read-back and receipts | None native. | Backend responsibility. |

Plugin hooks (`hooks/hooks.json`) apply only to plugins installed manually in the Codex desktop client; such plugins cannot be listed in the public directory. Do not count on them for ChatGPT.

## 6. Where enforced controls live (ordered)

Use the generic ladder in `platform-profiles.md` section 4. Here it is with the exact mechanisms, strongest first. A control is `verified` only when a test observed it on this configuration; until then write `specified`.

**Claude Agent SDK**

Permission evaluation order (checked 8 Dec 2026): hooks, then deny rules, then ask rules, then the permission mode, then allow rules, then `canUseTool`. A deny from a hook or a deny rule applies even in `bypassPermissions`. A hook's `allow` does not skip deny or ask rules. When several `PreToolUse` hooks disagree, deny beats defer, which beats ask, which beats allow. From Claude Code v2.1.302 an SDK app starts in `default` mode, which denies any call that needs approval unless a rule, hook, callback or prompt tool approves it.

1. **Tool availability.** `tools`, bare name in `disallowedTools`, `AgentDefinition.tools`. The tool is removed from context. Strongest; fails closed because the tool does not exist.
2. **Deny and ask rules.** `permissions.deny`, `permissions.ask`, `disallowedTools` patterns. Limit: matches as written; not an OS control.
3. **Per-call gate.** `PreToolUse` hook, matched by tool name or regex such as `^mcp__`. It runs for every call, including calls auto-approved by rules. **A crashing hook fails open by default.** Set `onFailure: "block"` (TypeScript 0.3.317 or later) or `on_failure="block"` (Python 0.2.177 or later) so it fails closed, and test the crash case.
4. **Approval gate.** A hook returning `ask` or `defer`, or `canUseTool` for interactive use. A human role must release it, and you must bind identity (section 8). If `canUseTool` is never reached, the gate does not exist, so test that the call reaches it.
5. **Server-side check.** The MCP server or API refuses out-of-policy requests.
6. **Environment boundary.** Workspace-scoped keys, `sandbox.network.allowedDomains`, `deniedMcpServers`, containers or VMs, a credential-injecting proxy outside the boundary.

Organisation-wide policy for Claude Code installs: `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `permissions.disableBypassPermissionsMode`. Set the last one on any machine that runs these Pods.

**Bypass-style modes must not be used for these Pods.** That covers `bypassPermissions`, any "skip permissions" flag, and `auto` where a classifier may approve a write. State the ban in `tools-and-permissions.yaml` notes and check it at G6.

**OpenAI Agents SDK**

1. **Tool set.** `Agent(tools=[…])` and MCP `allowed_tools`: only listed tools exist.
2. **Approval gate.** `needs_approval` on every write tool; MCP `require_approval`; `HostedMCPTool` `require_approval` with `on_approval_request`. Fails closed on malformed arguments. Needs your identity binding.
3. **Per-call argument check.** `tool_input_guardrails` and `tool_output_guardrails` (`ToolGuardrailFunctionOutput.allow()` or `.reject_content()`); `ToolExecutionConfig(pre_approval_tool_input_guardrails=True)` to run before approval. **Limit:** function tools and local MCP tools only. Hosted tools (`WebSearchTool`, `FileSearchTool`, `HostedMCPTool`, `CodeInterpreterTool`, `ImageGenerationTool`), built-in execution tools (`ComputerTool`, `ShellTool`, `ApplyPatchTool`, `LocalShellTool`) and handoffs are not covered, and `Agent.as_tool()` does not expose tool guardrails. Do not put a write behind an uncovered tool type.
4. **Input and output screening.** `input_guardrails` and `output_guardrails` with `GuardrailFunctionOutput(tripwire_triggered=…)`; `run_in_parallel=False` to block before the agent runs. **Limit:** input guardrails run on the first agent only and output guardrails on the last agent only.
5. **Server-side check** in the called system.
6. **Environment boundary.** Separate projects, project service accounts and scoped keys.

OpenAI states that Responses and Agents SDK apps do not inherit Codex auto-review, so enforcement belongs in your own harness.

**ChatGPT**

1. **Tool availability.** Install only the plugin apps and connectors in the design; domain allow-list (zero allowed domains blocks all actions).
2. **Confirmation.** `x-openai-isConsequential: true`; Workspace Agent "Always ask" or "Custom approval"; Connector Action Constraints for coarse narrowing.
3. **Server-side check.** This is the only strong control: authorisation, validation, environment check, idempotency and receipts in the MCP server or Action backend.
4. **Environment boundary.** A non-production workspace and a backend that cannot reach production.

There is no per-call code gate and no fail-closed behaviour you can configure on the ChatGPT side. Say so in the spec and cap the autonomy level accordingly (section 7).

**Layered recipe for "never change production"** — see `platform-profiles.md` section 6. Platform specifics: Claude: workspace key, sandbox allowed domains, `deniedMcpServers` or `disallowedTools` for production servers, `PreToolUse` hook with `onFailure: "block"`; OpenAI: project service-account key, no production tools on the agent, `tool_input_guardrail` against `environments.yaml`; ChatGPT: non-production workspace, domain allow-list, backend refusal. No platform proves a downstream resource is non-production; layers 1, 2 and 5 are external by necessity.

## 7. HL0–HL4 to configuration

Ceiling rules are unchanged (`harness-levels.md`): new Pods launch at HL0–HL2; HL3 needs its evidence; irreversible and consequential actions stay at HL2 or below; HL4 is not for new Pods.

| Level | Claude Agent SDK | OpenAI Agents SDK | ChatGPT plugin / Workspace Agent | Still external |
|---|---|---|---|---|
| HL0 Observer | `tools` limited to read-only built-ins and read MCP tools; `permissionMode: "dontAsk"`; write tools in `disallowedTools` | Only read tools on the agent; MCP `allowed_tools` read-only | Read-only apps and actions; no write connectors | Read-only credentials at the source |
| HL1 Advisor | As HL0; drafts returned as `outputFormat` output, never written | As HL0 plus `output_type` | As HL0 | Same |
| HL2 Preparer | Write tools present but never in `allowedTools`; `PreToolUse` hook returns `ask` or `defer` for writes with `onFailure: "block"`, or `permissions.ask`, or TypeScript `always_ask`; Managed Agents `always_ask` | `needs_approval=True` on every write tool; MCP `require_approval="always"` | Action `x-openai-isConsequential: true`; Workspace Agent "Always ask"; app `destructiveHint: true` | Approver identity, evidence shown, expiry, durable receipt, read-back |
| HL3 Bounded executor | `PreToolUse` hook evaluates the envelope in code (amount, target, environment, reversibility): allow inside, ask or deny outside; scoped allow rules; checkpointing for local files only | `needs_approval` callable that encodes the envelope, plus `tool_input_guardrails` | Workspace Agent "Custom approval" plus Connector Action Constraints (coarse). Treat HL3 as not supported on ChatGPT unless the backend enforces the envelope | Rollback path per external system, sampled review, error budget |
| HL4 Delegated | Not for new Pods. Never `bypassPermissions` | Not for new Pods | Not for new Pods | Risk acceptance, kill switch |

Freeze to HL0: Claude `setPermissionMode("dontAsk")` or interrupt, managed settings, or revoke the workspace key. OpenAI: revoke the project key or service account. ChatGPT: an admin disables the agent or app, or removes access by RBAC.

## 8. What must stay external

On every platform in this profile, keep these in the design pack and in your own code or process. A platform setting does not replace them:

- Approver identity, role binding, separation of duties, approval expiry and durable receipts.
- Whether a downstream resource is production or non-production.
- Read-back after each write, idempotency and rollback of external systems.
- Knowledge versioning, supersession and authority ranking.
- Decision-service semantics (options, constraints, policy, acceptance, return).
- Golden-set runs, paired comparison and the promote / hold / block gate.
- Evidence for raising a harness level.
- On ChatGPT additionally: deterministic step order, output schemas, run IDs, evaluation and environment tiers.

## 9. Adapter files in `2-pod/adapters/<profile>/`

Generated or drafted from the neutral files. Each adapter folder gets a `README.md` stating the platform, the SDK or product version assumed, the date checked, the source neutral file versions, and "not applied to any target". Write text and configuration only; do not write runnable application code.

**`claude-agent-sdk`**

| File | Content |
|---|---|
| `system-prompt.md` | The `instructions.md` text as the `systemPrompt` value, and whether it uses the preset with `append` |
| `agents/<specialist>.md` | One file per specialist: frontmatter `name`, `description` ("Use when…"), `tools`, `disallowedTools`, `model`, `skills`, `permissionMode`, `maxTurns`; body is the specialist instructions |
| `skills/<capability>/SKILL.md` | One per capability card: frontmatter `name`, `description`; body is the procedure; `references/` holds the output template and, where small, knowledge sources |
| `settings.json` | `permissions.allow`, `permissions.ask`, `permissions.deny`, `defaultMode`, sandbox network allowed domains, `deniedMcpServers`; managed-settings keys for the machine owner |
| `hooks-spec.md` | A specification, not code: each `PreToolUse` and `PostToolUse` hook, matcher, decision logic, `onFailure: "block"`, what it logs (`tool_use_id`, environment ID), and the test cases |
| `mcp.json` | MCP servers with allowed tools; no production servers |
| `output-schemas/<output>.schema.json` | JSON Schema draft-07 |
| `observability.md` | OpenTelemetry variables and resource attributes; log fields |
| `README.md` | Version pins, checked date, generated-from versions |

**`openai-agents`**

| File | Content |
|---|---|
| `agents.md` (YAML blocks) | An agents.py-style specification in markdown and YAML, not runnable code: per agent `name`, `instructions` (reference to `instructions.md`), `model`, `tools`, `handoffs`, `handoff_description`, `output_type` (schema reference) |
| `tools.yaml` | Per tool: name, kind, `needs_approval` (true, or a named predicate with its rule), guardrails attached, environment, effect |
| `guardrails.md` | Input, output and tool guardrails: what each checks, `run_in_parallel`, which tool types are covered and which are not, tripwire behaviour |
| `approvals.md` | Interruption handling: who may approve, evidence shown, rejection message, expiry, receipt fields, `RunState` storage |
| `vector-stores.yaml` | Stores, file `attributes` (version, effective dates, authority), `filters`, refresh rule |
| `tracing.md` | `trace_id`/`group_id` mapping, `trace_include_sensitive_data` decision, processors, ZDR note |
| `README.md` | Version pins, checked date, generated-from versions |

**`chatgpt`**

| File | Content |
|---|---|
| `skills/<capability>/SKILL.md` | One per capability card (plugin or Workspace Agent skill) |
| `instructions.md` | The Workspace Agent instructions text |
| `knowledge-list.md` | Each current file with owner, version, effective date, and a note that superseded files are removed |
| `actions.yaml` | Per action or app tool: operation, `x-openai-isConsequential` or approval setting, annotations, auth, domain, environment, effect (consequential flag explicit) |
| `workspace-settings.md` | RBAC, domain allow-list, Connector Action Constraints, sharing, schedules, "Always ask" confirmation |
| `backend-requirements.md` | What the MCP server or Action backend must enforce: authorisation, environment check, idempotency, receipts, run IDs |
| `README.md` | Product tier assumed, checked date, generated-from versions, migration notes if a GPT is involved |

## 10. Profile pre-checks before G6 and G8

Add these to the checks in `agensia-harness-model.md` section 9. Each yields `specified`, `verified`, `blocked` or `not run`.

1. Every vendor name in the adapter appears in section 3, 4 or 5 of this file or is marked *unverified*, and the checked date is within the last 30 days, or the user re-checked the vendor documentation.
2. No bypass-style permission mode, "Never ask" setting, sticky `always_approve`, or skip-permissions flag appears anywhere in the adapter.
3. Every write or irreversible tool in `tools-and-permissions.yaml` has an approval ID, an enforcement location from section 6, and a test case.
4. Claude: the hook fail-closed setting is present and a crash-test case exists; a case shows `canUseTool` is reached where used. OpenAI: no write sits behind a tool type outside guardrail coverage. ChatGPT: every consequential action is flagged and the backend check is specified.
5. Every environment in `environments.yaml` is `verified: true` with evidence before any operation targets it; no production environment is a tool target; unknown means blocked.
6. Approver identity, expiry and receipt storage are specified outside the platform setting (section 8).
7. The evaluation plan names an external harness and, for OpenAI, does not depend on the shut-down Evals service.
8. Observability: a run or case ID, environment ID and receipt can be reconstructed from logs, or the gap is an open item (always on ChatGPT).
9. The adapter folder is labelled "not applied", and nothing was pushed to any target.
10. The headline HL does not exceed what section 7 shows the platform can hold.

## 11. 2026 changes: retired and shut-down services

All dates **checked 8 Dec 2026 — verify current docs**.

| Service | Status | Effect |
|---|---|---|
| OpenAI Agent Builder | Shut down 30 Nov 2026 (notice 3 Jun 2026) | Not a target. Use the Agents SDK or Workspace Agents. |
| OpenAI Evals platform (API, dashboard, datasets, graders for eval workflows, prompt optimiser) | Read-only 31 Oct 2026; shut down 30 Nov 2026 | Run golden sets in an external harness; OpenAI points to Promptfoo. |
| OpenAI `v1/prompts` reusable prompt objects | Shut down 30 Nov 2026 | Keep instructions in version-controlled files. |
| OpenAI Assistants API | Shut down 26 Aug 2026 | Use the Responses and Conversations APIs. |
| ChatGPT custom GPTs | Being retired. Help article dates conflict: creation cutoffs of 25 Sep 2026 (planned) and 26 Oct 2026 (Enterprise); standard retirement 11 Dec 2026; deferral to 28 Feb 2027 for FedRAMP or approved cases; "subject to change" | Do not start new GPTs. Migration turns instructions into a plugin skill; custom actions do not transfer. |
| ChatGPT Workspace Agents | Introduced 22 Apr 2026; announcement copies disagree between "generally available" and "research preview" | Confirm the status for the client's plan before committing. |
| OpenAI Agents API (hosted harness, beta) | Public beta 10 Sep 2026 | Approval and versioning semantics undocumented on the overview page. |
| Claude Managed Agents | Beta (header `managed-agents-2026-04-01`) | Beta behaviour may change; pin it. |
| Agent Plugins 1.0.0 | Published 6 Aug 2026; third parties report working-draft status | Covers skills and MCP only. Hooks, permissions and approvals remain client-specific. Third parties report Claude Code does not document support. |

## 12. Uncertainties

- ChatGPT GPT retirement dates conflict between help articles (section 11). Re-check before advising.
- The 8,000-character GPT instruction limit is community-reported only.
- OpenAI Agents API approvals and versioning; whether trace grading survives the Evals shutdown; and one tracing page could not be fetched (details came from search snippets of the same documentation).
- No native `SKILL.md` loader was found in the OpenAI Agents SDK (absence not proven).
- A Promptfoo provider for OpenAI Agents SDK apps was not verified; the Anthropic and Claude Agent SDK providers were.
- Claude Code support for Agent Plugins 1.0 is reported absent by third parties only.
- Whether a Managed Agents session pins an agent version without overrides is not stated.
- SDK version numbers quoted (for example `onFailure`, `permission_policy`, `Workflow`) must be pinned in the adapter and re-checked.

## 13. Sources

Fetched or searched 7–8 Dec 2026. Verify current docs.

Anthropic and Claude
- https://code.claude.com/docs/en/agent-sdk/permissions
- https://code.claude.com/docs/en/agent-sdk/hooks
- https://code.claude.com/docs/en/agent-sdk/user-input
- https://code.claude.com/docs/en/agent-sdk/subagents.md
- https://code.claude.com/docs/en/agent-sdk/skills.md
- https://code.claude.com/docs/en/agent-sdk/custom-tools.md
- https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts.md
- https://code.claude.com/docs/en/agent-sdk/structured-outputs.md
- https://code.claude.com/docs/en/agent-sdk/sessions.md
- https://code.claude.com/docs/en/agent-sdk/file-checkpointing.md
- https://code.claude.com/docs/en/agent-sdk/observability.md
- https://code.claude.com/docs/en/agent-sdk/secure-deployment.md
- https://code.claude.com/docs/en/skills.md
- https://code.claude.com/docs/en/sub-agents.md
- https://code.claude.com/docs/en/settings.md
- https://code.claude.com/docs/en/settings-reference.md
- https://code.claude.com/docs/en/plugins-reference.md
- https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- https://platform.claude.com/docs/en/managed-agents/overview
- https://platform.claude.com/docs/en/managed-agents/permission-policies
- https://platform.claude.com/docs/en/managed-agents/agent-setup
- https://platform.claude.com/docs/en/test-and-evaluate/eval-tool
- https://platform.claude.com/docs/en/manage-claude/workspaces

OpenAI
- https://developers.openai.com/api/docs/deprecations.md
- https://developers.openai.com/api/docs/guides/evals
- https://developers.openai.com/api/docs/guides/agent-evals/
- https://developers.openai.com/api/docs/guides/agents/guardrails-approvals.md
- https://openai.github.io/openai-agents-python/human_in_the_loop/
- https://openai.github.io/openai-agents-python/guardrails/
- https://openai.github.io/openai-agents-python/tracing/
- https://openai.github.io/openai-agents-python/agents
- https://openai.github.io/openai-agents-js/guides/human-in-the-loop
- https://developers.openai.com/api/docs/guides/tools-file-search
- https://developers.openai.com/api/docs/guides/retrieval.md
- https://developers.openai.com/api/docs/guides/tools-connectors-mcp.md
- https://developers.openai.com/api/docs/guides/agents-api/overview.md
- https://developers.openai.com/api/docs/guides/api-keys
- https://help.openai.com/articles/9186755
- https://developers.openai.com/api/docs/actions/production
- https://help.openai.com/articles/9442513
- https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq
- https://help-lb.openai.com/en/articles/8843948-knowledge-in-gpts
- https://help.openai.com/en/articles/20001143-workspace-agents-in-chatgpt
- https://openai.com/index/introducing-workspace-agents-in-chatgpt/
- https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/apps-sdk/build/mcp-server
- https://developers.openai.com/apps-sdk/app-guidelines

Cross-vendor
- https://agentskills.io/specification
- https://agent-plugins.org/specification
- https://vercel.com/kb/guide/agent-plugins (reported)
- https://flaviocopes.com/ai-glossary/agent-plugins/ (reported)
- https://www.promptfoo.dev/docs/providers/claude-agent-sdk/
- https://promptfoo.dev/docs/providers
