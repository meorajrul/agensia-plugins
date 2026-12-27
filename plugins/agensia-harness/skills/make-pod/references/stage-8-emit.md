# Stage 8 — Emit

Part of `make-pod`. The production prohibition, operating rules and gate rules in [SKILL.md](../SKILL.md) apply here too. Paths such as `references/…` and `assets/…` are relative to the skill folder.

Produce, in order, in the project folder:

1. **Agent spec** (`2-pod/agent-spec.md`, `assets/template-agent-spec.md`) with identity, prompt framework coverage, outcomes, capabilities, authority, escalation, knowledge scope, goals and approval log. On Agensia, the Pod spec (`assets/template-pod-spec.md`) plays this role.
2. **Instructions, capability cards, tools and permissions, environments** (`instructions.md`, `capabilities/`, `tools-and-permissions.yaml`, `environments.yaml`).
3. **Harness spec** (`2-pod/harness.md`, `assets/template-harness-spec.md`): control envelope (Know, Decide, Do, Prove, Escalate, Learn) per capability, ETCLOVG table, guides-and-sensors register, control verification. With no prior documentation, also emit the process card (`assets/template-process-card.md`).
4. **Decision SOP** for each Decision Pod outcome (`decision-sop-<slug>.md`, `assets/template-decision-sop.md`), stored with that outcome’s knowledge pack.
5. **Knowledge packs** (`2-pod/knowledge/`; `2-pod/ontology/` on Agensia) with their quality-gate tables, and the **workflow registry**.
6. **Golden sets** (`3-verify/goldens/`) with the signed goal, seeded cases, blank baseline columns and the declared minimum detectable effect.
7. **Profile outputs**: the adapter or platform fields the chosen profile specifies (`references/profile-*.md`) — generated from the files above, never a second source of truth.
8. **Consultant-mode files** when `builder_is_owner: false`: charter, SIPOC and RACI, data and connector catalogue, signed Pod Contract with its playback log (design baseline B2, in `4-operate/`).
9. **Deployment handoff and operating playbook** (`4-operate/`; `references/platform-evidence-and-onboarding.md`): target and actors, knowledge and connectors, configuration read-back, availability, user acceptance, action controls, operational ownership — each specified, verified, blocked or not applicable with reason. Start `trace-ledger.md`, `5-evolve/steering-log.md` and `hl-history.md` (`assets/template-trace-ledger.md`, `assets/template-steering-log.md`). Preparing these does not deploy anything.
10. **Open items**: every `INF`/`ASM` value, TBD, knowledge gap, unsigned goal and next step (e.g. "run the baseline before go-live").

The **steering loop**: an issue seen twice becomes a steering entry and is promoted note → knowledge or rule text (guide) → validator or approval gate (sensor) → golden regression case; source freshness reviews feed the same log. Build the human handover with `python3 -I <skill-dir>/scripts/podkit.py handover <project-root>`; Word or PDF copies use the host’s document capability on request. Formats and schemas: `references/file-schemas.md`, `references/project-layout.md`. Calibration example (Agensia): `references/example-invoice-approval.md`.

**→ Gate G8 — Emit and readiness.** Run the profile pre-checks and `podkit check --scope pod`, show the results and list each file with its approval-log entry. Only after G8 approval set `status: reviewed` and hand the package over. Report design completeness separately from runtime readiness: unrun baselines and unverified required controls remain open and prevent claiming go-live readiness. Any authorised entry, upload, scoring or submission is limited to a verified non-production target.
