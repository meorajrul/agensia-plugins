# Stage 0 — Intake

Part of `make-pod`. The production prohibition, operating rules and gate rules in [SKILL.md](../SKILL.md) apply here too. Paths such as `references/…` and `assets/…` are relative to the skill folder.

Read `references/platform-profiles.md`, the chosen profile, `references/prompt-framework.md` and, with a project folder, `references/requirements-pack-intake.md`. Locate or create the project folder. Establish what exists: (a) process card, (b) harness spec, (c) BPMN diagram, (d) SOP or document, (e) nothing written, or (f) research-pod or spec-pod files — import them (`process` → activity table, `roles` + `raci` → RACI, stories + outputs → outcome candidates, `FM-###` → guides-and-sensors register), carrying IDs and provenance tags. For (c)–(e), run rapid capture: process name and trigger; 3–10 activities in order with the role that does each; decision points and their rules ("IF amount ≤ X AND match passes THEN…"); systems touched; failure and exception paths; volumes. Build and confirm the activity table (`id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence`). Read `references/bpmn-capture.md` for real BPMN or multi-lane processes.

List environments in `environments.yaml` and mark production entries. Extract the seven framework items into the coverage table at process level. Identify source and tool availability without assuming access. In consultant mode, draft the charter, as-is and to-be process, SIPOC and data and connector catalogue, and direct each open question to the right role.

**Detect Decision Pods.** Read `references/decision-pod.md` and run its three-question check on every outcome candidate. When an agreed rule or calculation decides which option qualifies and a person commits it, use `assets/template-decision-sop.md` for that outcome. This is required, including in one-shot mode and when reviewing an existing SOP. State the result and reason at G0. Ordinary sign-off does not need a decision SOP.

**→ Gate G0 — Intake.** Also confirm the platform profile and target environment, and record execution attachment as specified, verified or blocked.
