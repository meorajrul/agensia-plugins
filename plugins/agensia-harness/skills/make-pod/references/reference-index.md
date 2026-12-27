# Reference files: when to read each one

Read a file when its row applies, not upfront. Paths are relative to the skill folder.

| File | Read when |
|---|---|
| `references/lite-path.md` | A small, low-risk internal assistant: one page, 20 tests, two approvals |
| `references/stage-<n>-<name>.md` | Before you start that stage |
| `references/consultant-mode.md` | Stage 0, unless the owner is building it |
| `references/anti-patterns.md` | Someone asks for a shortcut, and when reviewing a design |
| `references/platform-profiles.md` | **Always at Stage 0** — choose the profile; neutral vocabulary; where controls can be enforced; what stays external; layered production recipe |
| `references/profile-generic.md` | Generic profile, and the base pack for every other profile |
| `references/decision-pod.md` and `assets/template-decision-sop.md` | **Always at Stage 0** — detect Decision Pod outcomes; then define the standing rules of each decision, G0–G7 |
| `references/decision-desk.md` and `assets/template-decision-review.md` | Classify parameters and prepare an evidence-backed choice for a person at G4 |
| `references/profile-agensia.md` | Agensia profile — wizard mapping, pre-checks, flat upload set, field mapping, Decision Desk, Converse operation, identity default |
| `references/profile-claude-openai.md` | Claude Agent SDK, OpenAI Agents or ChatGPT profile — configuration names, enforcement points, adapters |
| `references/harness-lifecycle.md` | Stage 0, and whenever the user asks where work sits — phases, ETCLOVG, guides and sensors, steering loop |
| `references/agensia-harness-model.md` | G3, G6, G8 — components as harness parts, requirement-type mapping, guides-and-sensors register, repeatable workflow shape, failure attribution, evidence words (Agensia examples; the method is general) |
| `references/project-layout.md` | **Before saving any file** — project tree, rules, ID scheme, `podkit` commands |
| `references/requirements-pack-intake.md` | **Stage 0 whenever research-pod or spec-pod files exist** |
| `references/prompt-framework.md` | **Always at Stage 0**; at every gate and when evaluating a change |
| `references/elicitation-cards.md` | G0 in consultant mode and before every playback |
| `references/retrofit-review.md` | Improving or rebuilding an existing Pod |
| `references/togaf-crosswalk.md` | Client expects enterprise-architecture deliverables |
| `references/ontology-design.md` | **Always at Stage 6** — knowledge pack structure, tiering, authority ladder, quality gate |
| `references/workflow-execution-contract.md` | G0/G6/G8 for repeatable or decision-bearing work |
| `references/write-relay-pattern.md` | G0/G3/G6/G8 for any write task — write-path preflight, deterministic payload contract, write relay fallback (ERP task-queue example in `example-erp-write-relay.md`), receipts and acceptance tests |
| `references/pod-evaluation.md` | **Always at Stage 7**, and whenever a live Pod changes |
| `references/harness-levels.md`, `references/assignment-method.md` | HL disputes, level changes, large processes |
| `references/bpmn-capture.md` | Real BPMN or multi-lane processes |
| `references/standards-registry.md` | Regulated industries and industry reference models |
| `references/file-schemas.md` | Emitting or validating project files |
| `references/example-invoice-approval.md` | First run in a session — calibrates depth (Agensia example) |

Agensia-specific operating references (`agensia-platform-walkthrough.md`, `platform-knowledge-and-uat.md`, `platform-evidence-and-onboarding.md`, `talent-operation-framework.md`, `configuration-verification.md`, `converse-operating-process.md`, `converse-prompt-playbook.md`, `case-operations-contract.md`) are listed with their timing in `references/profile-agensia.md` §2.
