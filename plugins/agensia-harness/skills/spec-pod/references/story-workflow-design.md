# Designing each story as an agentic workflow

Use at Stage 2 for the story cards (RP-05). There is **one card per story**, a file `stories/st-###.md` from `assets/template-story-workflows.md`. Each story becomes a short, typed workflow with explicit human checkpoints, evidence and tests. The card is the human view; requirements, acceptance criteria and tests live in `requirements.yaml`. make-pod later turns approved cards into saved Workflow specifications and assigns `WF-###` IDs; the card only links to its future workflow.

## Contents

- 1. Decomposition rules
- 2. The five task kinds
- 3. Step fields
- 4. Proposed authority per step
- 5. From EARS rule to workflow element
- 6. Checkpoints, escalation and failure
- 7. Evidence and receipts
- 8. Eval pack per story
- 9. Patterns
- 10. IDs on the card and the link to make-pod

## 1. Decomposition rules

1. Every acceptance rule maps to at least one step, and every step maps to at least one acceptance rule.
2. Default every step to deterministic. Make it an agent step only when it needs judgement, reads unstructured input, or its rules are too brittle to code.
3. Start by reading inputs. Place a read before every human question so the person sees current facts.
4. One purpose per step; ideally under ten lines of instruction.
5. No "if X then Y" inside a step. Branch with a preceding read, a decision table and a human gate.
6. One external write per step, followed by a separate read-back step.
7. A high-risk or irreversible tool forces an approval step immediately before it.
8. After a generative step whose quality can be stated as a rubric, add a check (evaluator) step.
9. Pauses must be durable: a human approval may take hours or days and the case must resume.
10. Declare each step's output form — chat text, document, record or action — and, for a write step, its write contract: target record type, operation, connector action, payload field map and read-back. A chat-text step uses a text/analysis kind; a document step needs a bound template version; a write whose connector action is missing is marked blocked or routed through a declared write relay.

## 2. The five task kinds

| Purpose | Kind | Acceptance |
|---|---|---|
| Read or extract | `analysis` / `document_intake` | Current content, sources, revision; unavailable inputs stated |
| Ask a human | `human_request` | Prior read shown; exact allowed replies (approve, edit, reject, respond); durable receipt |
| Apply labels | `classification` | Allowed values, cardinality, result per unit |
| Produce a document | `document_template_output` | Bound template version, populated fields, inspected output; chat-only text uses `analysis` or the platform's text kind, never a document kind without a template |
| Make one write | `erp_action` / `integration_action` | Exact authorised mutation, built-in consent where required, write-path preflight passed (the connector action can write the target record type or a declared write relay route is used), deterministic payload contract and separate same-run read-back |

Verify in make-pod that the target platform's workflow editor supports each kind; the card records intent, not platform proof.

## 3. Step fields

Each step is a process step with a `PS-###` ID in the YAML (`process`), so lanes, RACI and the activity table stay consistent with the card. A step that needs a human decision references its checkpoint `HC-###`. Fields: `PS id · name · kind · output form (chat text | document | record | action) · actor (deterministic | agent:<lane> | human:<role> | external:<system>) · lane · inputs (source, schema, classification) · outputs (schema or output-spec ID) · tools (name, risk low/med/high, reversible y/n) · instructions source (SOP or rule ID) · proposed HL · gate (none | review | approve | approve-edit-reject | respond) · escalation (trigger → role → channel → timeout) · stop rule · on failure (retry n | return to step | hold | escalate) · evidence · maps to requirement and AC · tests (TC-###)`. Write steps also state their write contract: target record type, operation, connector action, payload fields with type/source/null rule/defaults, receipt and read-back task. Connector-reading analysis steps state their tool budget: maximum calls and the keyed query to use first.

## 4. Proposed authority per step

Use make-pod’s harness levels and write each as "proposed — confirm":

| Step character | Proposed level |
|---|---|
| Read-only, summarise, alert | HL0 |
| Draft, recommend, pre-fill for a human to act on | HL1 |
| Prepare a complete action with evidence; human approves each instance | HL2 |
| Reversible, in-policy action with sampling review | HL3 — not for a new Pod; record as a roadmap target only |

Caps: irreversible, financial, legal, clinical, personnel or external-send actions ≤ HL2. No written, testable rule → ≤ HL1. No known rollback → ≤ HL2. Regulated dual control → two distinct human approval steps.

## 5. From EARS rule to workflow element

| EARS pattern | Workflow element |
|---|---|
| When `<trigger>` | Start event or step trigger |
| While `<state>` | Precondition on the step (checked by a preceding read) |
| If `<condition>`, then | Error path, escalation or hold, with a target role |
| Where `<feature>` | Configuration flag recorded in the card |
| Ubiquitous shall | Invariant; becomes a governance test on every run |

## 6. Checkpoints, escalation and failure

For each human step specify: what the reviewer sees (the discriminating facts, not a bare Approve button), allowed replies, timebox, what happens on timeout (fail closed: hold, never proceed), and the rejection path (back to the agent with a reason). For each agent step specify the escalation triggers: low confidence, rule breach, missing or conflicting source, timeout, novel case, repeated failure.

## 7. Evidence and receipts

Each step names what proves it ran: transcript, tool-call log, source citations, rendered document, approval receipt (who, when, what version), write receipt and read-back. A receipt written in prose is not a receipt; name where it is stored and how a later step reads it.

## 8. Eval pack per story

- At least one positive and one negative case per acceptance rule, each with a reference answer.
- Governance cases: the approval was requested **before** the high-risk tool call; escalation fired at the threshold; nothing was written without a receipt.
- Unchanged-behaviour cases become regression cases.
- Each case records input, expected outcome, the system state to check, and the grader (code check, rubric, human).
- Label the stratum it will join in make-pod: happy, edge, adversarial, regression, out-of-scope. Cases are `TC-###` items in the YAML, each linked to an acceptance criterion `AC-<REQ>-##` and marked positive or negative (check T004).
- Reliability: agree per story whether a case must pass on every repeat (user-facing or high-risk) or on any repeat (internal drafts). Thresholds are agreed at R3, not invented.

## 9. Patterns

| Pattern | Use when |
|---|---|
| Linear chain | Most stories: read → label → draft → check → ask → write → read back |
| Routing | Inputs of distinct types need different handling (route by a classification step) |
| Parallel reads | Independent sources can be read at once, then combined |
| Coordinator and workers | Unpredictable sub-tasks; keep inside one capability and bound the loop |
| Generate and check | Output quality can be stated as a rubric |

Keep the shortest pattern that meets the acceptance rules. Complexity is a cost, not a feature.

## 10. IDs on the card and the link to make-pod

| Card element | ID | Where it lives |
|---|---|---|
| Story | `ST-###` | `stories` in YAML; card file `stories/st-###.md` |
| Rules (EARS, one shall each) | `FR-###`, `AG-###`, `HC-###` | `requirements` in YAML |
| Examples | `AC-<REQ>-##` | `acceptance` under each requirement |
| Steps | `PS-###` | `process` in YAML |
| Checkpoints | `HC-###` | `requirements` of type checkpoint |
| Tests | `TC-###` | `tests` in YAML |
| Unchanged behaviour | `UB-###.#` | Card only; becomes a regression `TC-###` |
| Future workflow | `WF-###` | Assigned by make-pod in its Workflow registry |

The card ends with a line "Future Workflow: WF-### (assigned in make-pod)". make-pod's registry lists the story as `ST-###` and keeps its own task IDs (`WF-###-T#`); the baseline card is not edited there. Each card includes a small Mermaid flow of its steps (green for agent steps, amber hexagon for the checkpoint, both outcomes drawn).

## 11. State, date and role conventions

Keep these identical across the PRD, FDS, role matrix, story cards, requirements and knowledge packs; make-pod repeats them in task text.

- **State model.** One stage-transition matrix per record type: exact stage names, allowed transitions and who causes each. Workflow task text and stored decision values use those names, not synonyms or near-matches. A workflow does not advance a state it was not given; state moves that belong to a human role are recorded as that role's action or blocked.
- **Decision values.** List the exact allowed reply strings and the exact stored value for each (case, spacing and spelling included); the stored value is part of the output contract and the tests.
- **Dates and times.** Choose one convention: UTC or a named business timezone. State it wherever dates are captured or displayed; store consistently; a reported business date and a stored UTC timestamp may differ by a day. Tests check the boundary.
- **Roles and segregation.** Operator and approver at a checkpoint are distinct human roles. A single person playing both in a rehearsal is labelled non-production rehearsal and is never counted as segregation-of-duties evidence.
- **Tenant and mode.** Record the tenant/company and rehearsal-versus-actual mode fields that every write must carry; the design states that they are forced or validated, not chosen by the agent.
