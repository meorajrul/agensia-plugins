# Agensia profile

Use when the Pod will run on the **Agensia platform** (`project.platform: agensia`). This file holds every Agensia-specific rule for make-pod: the four-step creation wizard, the field mapping, the flat ontology upload set, Decision Desk, Converse operation, the approval identity default and the platform pre-checks. The neutral method in `SKILL.md` always applies first; this profile adds to it and never relaxes it. Neutral vocabulary and the other profiles: `platform-profiles.md`.

## Contents

- 1. Term mapping
- 2. Reading list for Agensia projects
- 3. Gate-to-wizard mapping
- 4. Platform pre-checks
- 5. Ontology upload set rules
- 6. Emit: platform field mapping and role System Message block
- 7. Approval identity default
- 8. Repeatable operation and central workspace
- 9. Outputs in the project folder
- [Optional compliance](#optional-compliance)

## 1. Term mapping

| Neutral term | Agensia |
|---|---|
| Pod / agent | Pod (Role) |
| Specialist | Sub-role |
| Capability | Talent ("Use when…" description + Operation) |
| Knowledge pack | Ontology pack, uploaded as a flat source set in ontology groups |
| Instructions | Eight System Message sections generated per role and sub-role |
| Approval gate | `human_request` Workflow task with a durable receipt |
| Decision service | Decision Desk (native solve, acceptance, return to the originating Workflow) |
| Workflow | Saved Workflow |
| User surface | Converse; outputs rendered in Composer |
| Platform evaluation | Wizard scores (Completeness, Uniqueness, Usability) — design hints, not acceptance |

design convention on Agensia: **Outcome #n ↔ Talent #n ↔ Sub-role #n**, at least one ontology pack per outcome, one saved Workflow per repeatable output. This is a convention, not a verified platform restriction.

## 2. Reading list for Agensia projects

| File | Read when |
|---|---|
| `agensia-platform-walkthrough.md` | Always at Stage 0 and before every gate that feeds a platform step |
| `agensia-harness-model.md` | Stage 0, G3, G6, G8 — platform components as harness parts, Workflow shape, failure attribution |
| `platform-knowledge-and-uat.md` | G0, G7 — component selection, acceptance coverage |
| `platform-evidence-and-onboarding.md` | G0, G8 — actor and access map, verification ledger, handoff |
| `talent-operation-framework.md` | Stage 2 and G5/G6 — specialist and coordinator Talent sections |
| `ontology-design.md` | Always at Stage 6 |
| `workflow-execution-contract.md` | G0, G6, G8 for repeatable or decision-bearing work |
| `write-relay-pattern.md` | G0, G3, G6, G8 — write-path preflight, payload contracts and the write relay fallback (ERP task-queue example in `example-erp-write-relay.md`) |
| `converse-operating-process.md`, `converse-prompt-playbook.md` | G0, G8 and when revising a deployed process |
| `configuration-verification.md` | Revising or scoring configurations |
| `case-operations-contract.md` | Database-backed case work |
| `elicitation-cards.md` | Consultant mode — questions per Agensia component |
| `example-invoice-approval.md` | First Agensia run in a session — calibrates depth |

## 3. Gate-to-wizard mapping

| Gate | Stage | Feeds platform step | Must be true to pass |
|---|---|---|---|
| G0 | Intake | — | Activity table confirmed; platform guide read; target/workspace named and non-production verified before operations; in consultant mode, Pod Charter drivers/goals/owner confirmed and SIPOC drafted |
| G1 | Identity | 4 Pod Hierarchy (Role, Sub-Role) | Role = a job role (digital twin), not an operation; one-sentence mission; RACI has one human A per activity and no agent A |
| G2 | Skills → Talents and Outcomes | 1 Overview (Outcomes) · 3 Talent (Names) | Outcome #n ↔ Talent #n ↔ Sub-Role #n chain; ≤7 talents; each outcome ends in one named output; no overlaps |
| G3 | Authority | Talent Operation · Guardrails | Every HL confirmed by the user; consequential actions ≤HL2; stop rules set |
| G4 | Escalation | Pod Hierarchy (Escalation) · Decision Desk | Trigger → role → channel → timeout per HL1+ talent; Human decision route named; native Desk route for required calculated choices |
| G5 | Persona, audience, format | 4 Pod Hierarchy (8 System Message sections) | All eight sections drafted; no knowledge or procedures inside the role |
| G6 | Ontology packs | 2 Ontology (groups + upload set) | Promise-to-source check passes; 14-point quality gate passes; upload list is flat, dated, diagram-free |
| G7 | Golden set | — (evaluation) | Owner goal signed (goal, primary metric, target, floor, δ); cases seeded across five strata |
| G8 | Emit and submission readiness | All four steps + Submit | Every earlier gate approved; platform pre-checks all pass or are waived by the user in writing; no *must* requirement left `INF`/`ASM`; Pod Contract signed in consultant mode; user confirms they will Submit |

G3 (authority) is the harness-level decision. G8 is the final gate: it releases the paste-ready package. After G8, authorised non-production configuration may proceed after target verification; inspect the actual supported scoring and submission controls. If the platform scores any section below Satisfactory, bring the "Gap to improve" text back to the matching gate, revise, and re-approve.

## 4. Platform pre-checks


Use these to check the design before non-production configuration; they do not predict an exact platform score.

**Seen in the Workflow editor (preprod, 27 December 2026; check again on your version):**

- Editing a task can attach Pods to it again. After each edit, reopen every task and remove Pods you did not choose.
- Text in angle brackets can be cut when a task is saved. In task text, write placeholders in square brackets, such as `[record id]`, and compare the saved text with your draft.
- Long payloads are cut off on the confirmation card. Check the full text in the target system before approval.
- A waiting run sometimes ignored the first reply after the page was reloaded. Check that the run moved on.

**Seen in Edit as new version (preprod, 28 December 2026; check again on your version):**

- Adding a source can rewrite the Talents, add a Talent and offer a new role message. Compare them with the old version and restore any rule that changed before you submit.
- A new version can go live about a minute after Submit, without a separate approval. Finish the review first.
- When the owner chose `next_step: yes`, `golden-prompts.md` as a source was enough to get the ending in the Talent and role message (guide: `spec-pod`, `references/golden-prompts.md`).

1. **Promise-to-source check (Steps 1–2).** List every promise in each outcome: output format, chart, audience, criterion, standard. Each one needs at least one source in an ontology group that defines it. An uncovered promise is a completeness gap; do not predict an exact platform score. Either add the source or cut the promise.
2. **Outcome form (Step 1).** Each outcome names the user, the task or decision, what it does not do, and exactly one output. It does not overlap another outcome, and it is not already covered by a Pod in Browse (Uniqueness).
3. **Ontology group text (Step 2).** Each group answers "What do these sources help determine?" in one or two sentences tied to one outcome.
4. **Talent form (Step 3).** Name = a capability. Description starts **"Use when …"** and lists the trigger situations and phrases, so routing picks it when a user just asks. Operation = purpose, required inputs (ask if missing), rule tables, steps, exact output template, escalation, exclusions. A visual output names the Composer chart or layout to render.
5. **Hierarchy form (Step 4).** Values cover the eight generated sections: Identity, Audience, Voice and Tone, Response Format and Depth, Authority and Boundaries, Escalation, Guardrails, Skills (talent names).
6. **Decision routing.** Name the human request and durable receipt for ordinary review. For a required calculated choice, define options, constraints, approved policy and approver; verify native Desk solve/result and return to the originating Workflow. A flag, green tick or chat arithmetic does not pass that gate. Do not promise results or enforcement until observed.
7. **Write-path preflight.** For every write task, name the target record type, operation and connector action, and confirm the action can write that record type: a read action does not imply a write action. If the action is absent, mark the write blocked with the missing prerequisite or declare an owner-approved write relay (`write-relay-pattern.md`); never substitute another record type or chat. Also confirm the saved task kind matches its output form — text in chat uses a text/analysis kind, a generated file needs a bound template version.

For each outcome detected as a [Decision Pod](decision-pod.md), write the standing rules in the [decision SOP](../assets/template-decision-sop.md) and add it to that outcome’s ontology group. Use the [Decision Desk comparison](decision-desk.md) at G4. Carry the parameter list, conditions, evidence, preference rules and human checkpoint into the [review form](../assets/template-decision-review.md). Test a failed condition, unknown evidence and changed inputs before relying on the result.

## Optional compliance

| Scope | Default | What it can restrict | Safe response |
|---|---|---|---|
| Company | Off | All Pods, for example “Do not share attendee details outside the company” | Remove personal details or stop the share |
| Pod | Optional, off until selected | This Pod only, for example “Do not book rooms” | Show the room details for a person to book |

Apply active rules together. A Pod can add limits even when Company Compliance is off. A Pod exception or human approval cannot cancel a company prohibition. Turning either option off leaves normal permissions, approval requirements and production limits in force.

For each rule record its owner, source, version, trigger, prohibited action, safe alternative and where it is enforced. Check before comparing options and again before acting. A breach blocks the action. Unclear applicability or missing enforcement evidence puts the affected action on hold for the rule owner. Verify settings in a test environment before claiming enforcement.

## 5. Ontology upload set rules

- **Flat filenames in the upload set, always.** Every file in `2-pod/upload/`, and every file reference inside an uploaded source, is a bare name — `as9100.md`, never `./ontology/as9100.md`. Assume the Pod has no folder structure, including during local simulation. Resolve sources by exact bare filename and provenance metadata; ontology groups are logical labels, not directories. Missing or ambiguous sources hold dependent work. The upload set is ingested flat, so folder structure does not survive. Standards take the instrument's short name and are shared across packs; pack-local sources are suffixed with the outcome slug (`decision-rules-invoice.md`) so three packs don't all ship a `decision-rules.md`. Authoring files in the project folder (`2-pod/ontology/`, `1-requirements/`) may use project-relative paths; they are not uploaded.
- **The text uploads, the picture does not.** The STE step text is an ontology source and goes into the Step 2 upload set. Any BPMN or flowchart of it is rendered on request with the host’s available diagram capability (following the workspace diagram rule when present), saved beside the pack, stamped **`DO NOT UPLOAD — human reference only`**, and excluded from the upload set. Say this to the user each time you produce one.

Copy the flat upload set to `2-pod/upload/`. `podkit check --scope pod` rule P003 rejects subfolders and diagram or image files there. Remind the user they upload by drag and drop at G6.

## 6. Emit: platform field mapping and role System Message block

At Stage 8, in addition to the neutral outputs, produce:

5. **Platform Field Mapping** — paste-ready values in the platform's four creation steps, which this design convention maps 1:1 (not a verified platform requirement: **Outcome #n ↔ Talent #n ↔ Sub-Role #n**, each from one activity cluster, with **≥1 ontology pack per outcome**): **Step 1 Overview** — Pod Name + Outcome Definitions, one per cluster, each a self-contained paragraph stating what it does, what it does NOT do, ending with exactly one named output; no overlaps. **Step 2 Ontology** — the upload set from each pack's Part 1E source inventory, grouped, each group stating "what these sources help determine", each source carrying its version, effective dates, jurisdiction and authority rank; small single-purpose files with flat, collision-free names (`decision-rules-<outcome>.md`, `glossary-<outcome>.md`, `lexicon-<outcome>.md`, `report-layout-<outcome>.md`, `as9100.md`), never a monolithic PDF, and no diagrams. **Step 3 Talent** — one talent per outcome with Name, Description ("Use when…" + trigger phrases), and a full Operation spec (purpose, required inputs, rule tables from decision_rule, exact output layout, what it does NOT do, edge cases) — this is where most writing lives. **Step 4 Pod Hierarchy** — one Role (the lane) + one Sub-Role per talent, plus values for the eight System Message sections the platform generates per role/sub-role: **Identity, Audience, Voice and Tone, Response Format and Depth, Authority and Boundaries, Escalation, Guardrails** (absolute never-do rules) and **Skills** (the talent names). The platform scores Outcome–Ontology alignment and each ontology group on Completeness/Uniqueness/Usability (x/5); all sections must reach satisfactory to proceed.
6. **Role System Message block** — ready-to-paste values for the eight sections: Identity, Audience, Voice and Tone, Response Format and Depth, Authority and Boundaries (May/Must-not/HL statement), Escalation, Guardrails, Skills (Talent names). Refuse and escalate outside the envelope. Keep procedures, knowledge content and tool instructions in their mapped ontology/Talent fields; do not concatenate every framework item into this block.

Save the Pod spec from `assets/template-pod-spec.md` as `2-pod/pod-spec.md` and the paste-ready values as `2-pod/platform-fields.json`. If the platform scores any section below Satisfactory after an authorised non-production entry, bring the "Gap to improve" text back to the matching gate, revise and re-approve.

## 7. Approval identity default

Default identity model: CONNECTOR_OWNER. Use the authenticated connector account email as the acting identity; require it to match the live assigned reviewer/approver and verify scoped write access. Separate Agensia session email is not required. Typed email or display name is not identity evidence. Shared connections attribute actions to the connector owner; record this limitation, not independent chat-person verification. A shared connection never proves who approved: if more than one person can use it, hold the action until the approver confirms in the system of record under their own sign-in. Preserve explicit human decisions, review-before-approval, case/revision checks, durable receipts and read-back. Client policy may explicitly require a stricter identity model.

## 8. Repeatable operation and central workspace

For configuration revisions or score-guided improvement, read [configuration verification](configuration-verification.md). Commit each edited stage, save/reopen and compare actual fields before evaluation or submission. Reconcile regenerated Talents and roles, verify Workflow bindings separately, and distinguish helper advice, saved-state evidence and runtime proof. Missing case evidence is an open dependency, never permission to invent facts or guarantee a maximum score.

Read `converse-operating-process.md` at G0 and when revising a deployed process. For repeatable or decision-bearing work use [Workflow execution contract](workflow-execution-contract.md) at G0/G6/G8: map SIPOC/BPMN and human RACI, then allocate one reusable saved Workflow per named repeatable output. The Pod coordinates; ontology supplies procedures/templates; Workflows execute; a required calculated Decision Desk result returns to the originating flow. Ordinary human review is not automatically a Desk calculation. One Talent need not equal one Workflow.

Carry data contracts, capability preflight, saved task/source bindings, human provenance and dashboard checks through the gates. At G8 include an **Operating playbook** using `converse-prompt-playbook.md`: sequential prompts, Workflow/output registry, independently bound templates and an acceptance ledger. Collections, Blueprints and schedules are optional; add a Desk route for required calculations. Define prerequisites, result, stop condition and acceptance evidence. Preparing the playbook does not execute or activate it.

Bind all placeholders before marking an execution prompt ready. Preserve the builder-only default, separately authorised operations, approved authority and runtime human gates. In-chat decision recording requires verified identity, assignment, case/revision, integration access and a durable receipt; it is not autonomous approval. Keep unsupported controls blocked. Reopen and compare every role and Talent before submission; any failed persistence check blocks submission. A score is not runtime acceptance.

For database-backed case work, read [case operations contract](case-operations-contract.md) at G0/G6 and deployment handoff. Separate reusable procedure, deployment bindings and case facts; specify one bootstrap route, a bounded schema/full-source catalogue, a recorder with recoverable writes, and a derived Case Overview. Keep evidence acceptance upstream of dependent calculations and business decisions. Treat these as proposed controls until the target runtime verifies them; no native schema, atomic lock or automatic cross-object routing is implied.

Workflow binding on Agensia: before binding a Workflow task to a Pod, verify the Pod is selectable in the target. If it is not, save the Workflow, mark the binding `blocked` and record the dependency. At Stage 2, separate specialist Talent sections 1, 2 and 6 from coordinator-owned shared sections 3, 4, 5 and 7 (`talent-operation-framework.md`), verify shared-protocol retrieval and handoff, and do not assume cross-Talent inheritance.

## 9. Outputs in the project folder

`2-pod/`: `pod-spec.md`, `harness.md`, `process.md`, consultant-mode files, `ontology/ontology-<outcome>.md`, `workflows/workflows.yaml`, `upload/` (flat), `platform-fields.json`. Verification, operation and evolution files follow the neutral layout in `project-layout.md`.
