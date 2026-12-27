# Stage 3 — Authority

Part of `make-pod`. The production prohibition, operating rules and gate rules in [SKILL.md](../SKILL.md) apply here too. Paths such as `references/…` and `assets/…` are relative to the skill folder.

Per capability: proposed HL | why | what the human does. Derive the headline HL, the May list, the Must-not list (policy and regulatory constraints included) and stop rules that freeze the Pod to observe-only. For regulated industries read `references/standards-registry.md`.

Translate **Scope + Authority** into `tools-and-permissions.yaml` (`assets/template-tools-permissions.yaml`) and the control verification table in the harness spec: action and target, preconditions, approval, enforcement location (tool availability, permission rule, per-call gate, approval gate, server-side check or environment boundary — `references/platform-profiles.md` §4), failure behaviour and evidence. Mark unavailable or untested controls explicitly; never present instruction wording as proof that a write is blocked. Fill the gap matrix and the HL roadmap: each capability gets a launch HL, its next HL and the evidence gate to move.

Fill the harness spec’s **ETCLOVG table** and **guides-and-sensors register** (`GS-###`): every failure mode `FM-###` and every irreversible or consequential action gets at least one guide and one sensor, with a computational sensor or human gate where an instruction would be the only control (`references/agensia-harness-model.md` §5). One-sided coverage is an open item.

**Typed outcomes** imported from spec-pod: every outcome carries a Pod type (`knowledge`, `decision`, `workflow`, `setup`, `uat`, `drafting`, `monitoring`, `intake`, `coordinator`). The type ceiling caps every proposed HL for that outcome: knowledge and monitoring HL0; intake, drafting, UAT and coordinator HL1; workflow, decision and setup HL2. Type never raises authority; if a desired action exceeds the ceiling, change the outcome type or split the outcome. A Pack keeps exactly one Setup Pod and one UAT Pod; the UAT Pod carries a separate test set for each outcome. A **Coordinator** only routes to its sub-Pods, one level deep: give it its own agent role and read-only access, and keep every approval and write in the sub-Pod. Record the handoff as manual until a non-production test proves that the platform lets one Pod call another.

**→ Gate G3 — Authority.** The user confirms every HL by name. No HL is carried forward on silence.
