# Stage 0 — Intake

Part of `make-pod`. The production prohibition, operating rules and gate rules in [SKILL.md](../SKILL.md) apply here too. Paths such as `references/…` and `assets/…` are relative to the skill folder.

Read `references/platform-profiles.md`, the chosen profile, `references/prompt-framework.md` and, only when research or requirements files exist, `references/requirements-pack-intake.md`. Locate or create the project folder. Establish what exists: (a) process card, (b) harness spec, (c) BPMN diagram, (d) SOP or document, (e) nothing written, or (f) research-pod or spec-pod files — import them (`process` → activity table, `roles` + `raci` → RACI, stories + outputs → outcome candidates, `FM-###` → guides-and-sensors register), carrying IDs and provenance tags. For (c)–(e), run rapid capture: process name and trigger; 3–10 activities in order with the role that does each; decision points and their rules ("IF amount ≤ X AND match passes THEN…"); systems touched; failure and exception paths; volumes. Build and confirm the activity table (`id | name | bpmn_type | lane | systems | data | decision_rule | hl | escalate_to | evidence`). Read `references/bpmn-capture.md` for real BPMN or multi-lane processes.

List environments in `environments.yaml` and mark production entries. Extract the seven framework items into the coverage table at process level. Identify source and tool availability without assuming access. In consultant mode, draft the charter, as-is and to-be process, SIPOC and data and connector catalogue, and direct each open question to the right role.

**Detect Decision Pods.** Read `references/decision-pod.md` and run its three-question check on every outcome candidate. When an agreed rule or calculation decides which option qualifies and a person commits it, use `assets/template-decision-sop.md` for that outcome. This is required, including in one-shot mode and when reviewing an existing SOP. State the result and reason at G0. Ordinary sign-off does not need a decision SOP.

**Sensitive information: decide before you design.** If a source holds health, pay, discipline, identity or other information about people, stop and ask:

1. **Is it needed?** Prefer a result over the record: "fit to return: yes, no or not confirmed" instead of the medical note.
2. **Who may use it, for which task, and until when?** A senior title is not a task. Closed is the default for every role, including directors.
3. **Who confirms that this use is allowed?** Name the data owner and the privacy or legal adviser. Do not answer this yourself.

Until those answers exist, record the source as `restricted`, give nobody access and do not connect or read it. A missing result is shown as "not confirmed", never as a pass.

**What Stage 0 leaves behind:** the activity table, the charter (consultant mode), SIPOC and RACI, the list of sources and tools, `environments.yaml`, and the open questions with the role that must answer each. With a project folder these go in `2-pod/`.

**→ Gate G0 — Intake.** Also confirm the platform profile and target environment, and record execution attachment as specified, verified or blocked.
