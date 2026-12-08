# Generic profile — a platform-neutral agent design pack

Use when the platform is not chosen yet, or has no profile of its own (LangGraph, Copilot Studio, n8n, an in-house runtime). Every other profile also starts here: the generic pack is the single source, and platform adapters are generated from it. Vocabulary and the platform comparison: `platform-profiles.md`.

## Contents

- 1. What the pack contains
- 2. Gate-by-gate outputs
- 3. File rules
- 4. Generic pre-checks
- 5. Handing the pack to a builder

## 1. What the pack contains

All paths are inside `2-pod/` of the project folder (`project-layout.md`).

| File | Template | Holds | Settled at |
|---|---|---|---|
| `agent-spec.md` | `assets/template-agent-spec.md` | Identity and mission, audiences, outcomes (one named output each), capability index, specialists, authority summary, approval gates, decision services, evaluation goals, environments, platform mapping, approval log | G1–G8 |
| `instructions.md` | `assets/template-instructions.md` | System instructions in eight sections: identity, audience, voice and tone, response format and depth, authority and boundaries, escalation, guardrails, capabilities. No knowledge or procedures. | G5 |
| `capabilities/<capability>.md` | `assets/template-capability-card.md` | One card per capability: trigger ("Use when…"), inputs, knowledge sources, typed steps, rule tables, output template, exclusions, escalation, harness level, approval gate, evidence, tests | G2, G3, G6 |
| `knowledge/<pack>/` | `assets/template-ontology-pack.md` (same four parts) | One knowledge pack per outcome: provenance header, knowledge and standards, procedure and approval steps, harness rules, language and format; plus the source files themselves | G6 |
| `tools-and-permissions.yaml` | `assets/template-tools-permissions.yaml` | Every tool: effect (read, write, irreversible), system, environment, harness level, approval gate, where it is enforced, read-back | G3 |
| `environments.yaml` | `assets/template-environments.yaml` | Every environment: production or non-production, resources, credential scope, verification evidence and date | G0, G8 |
| `workflows/workflows.yaml` | `assets/template-workflow-registry.yaml` | One repeatable workflow per named output; approval before each irreversible write; read-back after | G6 |
| `harness.md` | `assets/template-harness-spec.md` | Control envelope per capability, the seven harness layers, guides-and-sensors register, control verification | G3, G6, G8 |
| `adapters/<profile>/` | Generated | Platform configuration produced from the files above | G8 |

Consultant-mode files (charter, SIPOC and RACI, data and connector catalogue, role binding, contract) are platform-neutral and apply to every profile.

## 2. Gate-by-gate outputs

| Gate | Generic output |
|---|---|
| G0 Intake | Activity table; environments listed and production entries marked; target verification status |
| G1 Identity | Agent role (a job role, not an operation), specialists, one-sentence mission, RACI with one human Accountable per activity |
| G2 Capabilities and outcomes | Outcome ↔ capability chain; at most seven capabilities; each outcome ends in one named output |
| G3 Authority | Harness level per capability confirmed by the user; `tools-and-permissions.yaml`; stop rules; guides and sensors per failure mode |
| G4 Escalation | Trigger → role → channel → timeout per capability at HL1+; approval gates; decision services for calculated choices |
| G5 Persona and format | `instructions.md` in eight sections |
| G6 Knowledge | Knowledge packs per outcome with the promise-to-source check and the 14-point quality gate; workflow registry |
| G7 Evaluation | Signed owner goal; golden sets across five strata |
| G8 Emit | Complete pack; generic pre-checks pass or are waived in writing; adapter generated for the chosen profile, if any |

## 3. File rules

- **One source of truth.** Platform adapters are generated from the generic files. Change the generic file, then regenerate; never edit an adapter by hand unless the profile says so.
- **Knowledge sources are small and single-purpose.** Version, owner, effective dates, authority rank and conflict policy for each. If the target platform ingests a flat file set, use bare, collision-free filenames (`decision-rules-<outcome>.md`) and no diagrams in that set.
- **Instructions are guides.** Anything that must be enforced also appears in `tools-and-permissions.yaml` with an enforcement location and a test.
- **Environments are explicit.** A tool whose environment is production, unknown or unverified is an error; dependent operations stop.

## 4. Generic pre-checks (before G2, G5, G6 and G8)

1. **Promise to source.** Every format, chart, audience, criterion or standard promised by an outcome is defined by a knowledge source. Add the source or cut the promise.
2. **Outcome form.** Each outcome names the user, the task or decision, what it does not do, and exactly one output; no overlap with another outcome.
3. **Capability form.** Name is a capability; the trigger starts "Use when…" and lists situations and phrases; the procedure has inputs, rules, steps, output template, escalation and exclusions.
4. **Instruction form.** All eight sections present; no knowledge or procedures inside.
5. **Enforcement.** Every write or irreversible tool has an approval gate or a harness level that does not need one, an enforcement location other than the prompt, a read-back, and a non-production environment.
6. **Decision routing.** Ordinary review is an approval gate with a receipt; a required calculated choice is a decision service with options, constraints, policy, approver and return to the calling workflow.

`python3 -I <skill-dir>/scripts/podkit.py check <project-root> --scope pod` checks the machine-readable parts (P001–P003, P005–P008).

## 5. Handing the pack to a builder

The generic pack is a specification, not running code. Hand it to the team or tool that builds on the chosen runtime with: the pack, the golden sets and acceptance plan, the open items list, and the statement that every control is `specified` until a test on the built system marks it `verified`. Production release stays a separate human-controlled process.
