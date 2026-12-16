# Harnessability and failure modes — Phase 0 of the Agensia Harness Lifecycle (platform-neutral)

Use at Stage 4, before Gate D2. Phase 0 asks, before anything is designed: how well can this process be governed by a harness, what can go wrong, and what is the baseline we will measure against. It does not design the Pod and does not decide tier or autonomy.

Related: `evidence-and-verification.md`, `ideation-directions.md`, and the lifecycle model `harness-lifecycle.md`. Templates: `assets/template-harnessability.md`, `template-failure-modes.md`.

## Contents

- 1. Why Phase 0
- 2. Harnessability audit method
- 3. From score to a suggestion
- 4. Failure-mode inventory
- 5. Baseline metrics
- 6. How an FM later maps to a guide and a sensor
- 7. Handing over to the next steps
- 8. Common mistakes

## 1. Why Phase 0

An agent is a model plus a harness. The agent platform is the inner harness (examples: Agensia, Claude Agent SDK, OpenAI Agents SDK, ChatGPT), and the design pack (knowledge packs, capability definitions, workflows, validators, goldens, gates) is the outer harness the builder assembles. Some client processes are easy to wrap in a harness: written rules, structured inputs, clean systems, clear owners. Others are not. Finding out now saves a Pod that cannot be controlled, and gives the failure-mode list that the harness must answer.

```mermaid
flowchart LR
  A["Audit ambient affordances (8 x 0-2)"] --> S["Score and suggestion"]
  F["Failure-mode inventory (FM)"] --> H["Later: harness spec"]
  B["Baseline metrics (KPI)"] --> E["Later: evaluation"]
  S --> D["Directions: expected HL band and tier"]
  F --> D
```
*Figure 1 — Phase 0 outputs and where they go.*

## 2. Harnessability audit method

Audit the client's **process as it is today**, not the Pod. The eight ambient affordances, each scored 0, 1 or 2 with evidence (CLM ids):

| # | Affordance | What to look for |
|---|---|---|
| A1 | Written, testable rules | Thresholds, decision tables, versioned procedures; who last changed them |
| A2 | Structured inputs | Forms, fields, standard documents rather than free text and scans |
| A3 | Systems of record with APIs or connectors | Where the truth lives, and whether the Pod can read it (and, later, write to it) |
| A4 | Clear accountable owners | A named role with decision rights and an escalation path |
| A5 | Reversibility of actions | Which actions can be undone, and how |
| A6 | Volume and repetition | Enough repeatable cases to design and test against |
| A7 | Data quality and classification | Completeness, accuracy, sensitivity labels, access control |
| A8 | Existing controls | Segregation of duties, approvals, audit trail |

Method:
1. Collect evidence from existing claims; ask the missing questions (the probes "where is that rule written?" and "what happens when it goes wrong?" are useful).
2. Score each affordance. **No evidence means 0**, and the gap becomes an open question.
3. Optionally score per process step, because rules and reversibility vary step by step.
4. Write the result in `synthesis/harnessability.md`, each score with its CLM ids.

## 3. From score to a suggestion

| Total (of 16) | Reading | Suggested expected band | Suggested tier |
|---|---|---|---|
| 0–5 | Low: mostly observe and advise | HL0–HL1 | Bronze if internal |
| 6–10 | Medium: advice solid; preparing for approval where rules are written | HL1–HL2 | Silver |
| 11–16 | High: structured enough to prepare actions for approval | HL2 | Silver; Gold only if regulated |

The score only **suggests**. These rules always apply, whatever the score:
- New Pods launch at HL0–HL2. Higher authority needs operating evidence and a governed review later.
- Irreversible, financial, legal, clinical or personnel actions stay at HL2 or below: a human clicks the final button.
- No written rule for a step means that step is advice (HL1) at most.
- No system of record with access means no write tasks for that system.
- Tier follows the harness level and the client type (internal, external, regulated); the later design step sets it.

Say plainly in the document: "suggested, not decided". The accountable owner and the design step make the decisions.

## 4. Failure-mode inventory

A failure mode (`FM-###`) is something that goes wrong, with a cause, a layer and a consequence. Collect two kinds:

**Process failures today:** where the current process breaks (wrong approver, lost document, duplicated payment, SLA breach). Source: interviews, incident stories, document review. Each cites claims that show it happens.

**Likely agent failure modes:** how an agent would fail in this process. Start from the catalogue in `assets/template-failure-modes.md`:
premature completion, wrong source or superseded rule, unsafe write, approval bypass, hallucinated record, escalation missed, drift, tool misuse, missing context, silent failure, environment mix-up, sensitive data exposure. Keep the ones that apply and cite the claim that shows the exposure.

For each FM record:
- description and trigger,
- **ETCLOVG layer:** E execution environment, T tool interface, C context and memory, L lifecycle and orchestration, O observability and operations, V verification and evaluation, G governance and security,
- severity (high, medium, low) and likelihood,
- evidence (an observed incident, a baseline figure, or "none: inferred"),
- **control needed later**: a guide and a sensor (§6).

A layer with no FM is "not examined", not "safe".

## 5. Baseline metrics

Record what exists today so the Pod's benefit and harm can be measured later: time, cost, volume, error and rework rates, SLA, backlog. For each KPI candidate give value, unit, period, method and source claim. If no baseline exists, record that as absent with the reason and how it could be measured. Never invent one. Baselines feed `KPI-###` blocks (baseline, target, unit, timeframe) and, later, the acceptance plan and golden sets.

## 6. How an FM later maps to a guide and a sensor

The later design step (make-pod) writes a harness specification organised by the seven ETCLOVG layers. Every FM from research appears in at least one control row there, with **a guide and a sensor**.

| Kind | Role | Computational (deterministic) | Inferential (judged) |
|---|---|---|---|
| Guide (feedforward) | Steers before the agent acts | Permission, schema, required field, decision table, limit | Instruction, example, checklist the model reads |
| Sensor (feedback) | Observes after, enables correction | Validator, read-back, diff, alert, test | Review, LLM judge, human spot-check |

Guidance for the "control needed later" columns:
- Always propose both. Feedback alone repeats mistakes; guidance alone is never verified.
- Prefer a computational control for a high-severity FM. A prompt rule is not a control.
- When you can only think of "tell the agent", say so; the design step will look for a sensor.
- Typical mapping by layer:

| Layer | Typical guide | Typical sensor |
|---|---|---|
| E | Environment rule, target check | Environment label check, read-back |
| T | Tool and operation limits | Permission-denial tests, call receipts |
| C | Source inventory, vocabulary, exemplars | Citation validity, superseded-source check |
| L | Triggers, task order, escalation table | Routing tests, run-state check |
| O | Trace schema, receipt spec | Trace completeness check |
| V | Owner goal, strata quotas | Paired comparison, regression suite |
| G | May and must-not lists, approval tiers | Approval-bypass tests, override rate |

Later, a failure seen twice in operation is promoted up a ladder: note, then a rule in the knowledge pack (guide; an ontology rule on Agensia), then a validator or approval gate (computational sensor), then a golden regression case. Phase 0 gives the first rung of that ladder.

## 7. Handing over to the next steps

- The requirements step reads the audit and FMs to propose agent authority and checkpoints, and writes acceptance criteria with negative tests for high-severity FMs.
- The design step maps each FM to a guide and sensor, sets harness levels, and checks the tier.
- Evaluation uses the baseline metrics as its starting line.

## 8. Common mistakes

| Mistake | Fix |
|---|---|
| Treating the score as a decision | It only suggests; caps always apply |
| Scoring the Pod instead of the process | Audit today's process |
| Scoring without evidence | No evidence is 0 plus an open question |
| Listing only agent failures | Include today's process failures: they are the strongest evidence |
| "The agent will be told not to" as the control | Propose a computational sensor as well |
| Invented baseline | Record absence and how to measure |
| Only high-level failures | Keep each FM specific enough to test |
