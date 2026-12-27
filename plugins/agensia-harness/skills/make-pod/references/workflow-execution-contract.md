# Workflow execution and capability verification

**Production prohibition:** never create or push changes to production on the target platform (Agensia or any other) or any downstream system, including uploads, submissions, publication, edits, deletions, runs, schedules or connected production writes. Verify the platform and downstream resources are non-production before operations; unknown targets block operations. No approval or delegated tool/agent can waive this rule.

Use at G0/G6/G8 for repeatable or decision-bearing work. Pair with the [operating process](converse-operating-process.md), [case operations contract](case-operations-contract.md) and [prompt playbook](converse-prompt-playbook.md). This is a design and acceptance contract, not a claim that the platform implements every control. It grants no publication, execution or connector authority.

## Contents

- 1. Allocate work before configuring it
- 2. Specify each Workflow and source independently
- 3. Prove the read path before expanding configuration
- 4. Inspect saved definitions, publication and invocation separately
- 5. Verify the native calculated-decision round trip
- 6. Record decisions and mutations once
- 7. Carry the process through outcomes and reporting
- 8. Acceptance and documentation evidence
- 8. Lifecycle and recovery acceptance
- 9. Workflow registry as code
- 10. Write-path preflight, output forms and payload contracts

## 1. Allocate work before configuring it

Map SIPOC or BPMN: suppliers, exact inputs, ordered activities, outputs and customers. Use RACI to name responsible and accountable humans, consulted specialists and informed recipients. Map a supplied enterprise operating model to these appointments separately from AI roles. Do not infer real appointments from generated Talents or fix every process to five Talents.

| Layer | Responsibility | Required proof |
|---|---|---|
| Pod/harness | Coordinate overall role, boundaries, routing and case context | Saved messages, selected version, assignment and actual routing |
| Talent | A triggered capability within that role | Saved trigger/Operation and observed dispatch, not a list of names |
| Ontology | Reusable criteria, procedures, vocabulary and templates | Active versions, actual source-text retrieval and citations |
| Workflow | Execute a repeatable output or decision-bearing operation | Saved task bindings, native gates, actual run and resulting state |
| Decision Desk | Model a required calculated choice under agreed rules | Current model, inputs, solve, result, acceptance and originating return |
| System of record | Case facts, assignments, explicit decisions and receipts | Bounded live reads, permitted writes and read-back |
| Composer | Present current work and next action | Rendered view checked against source state and freshness |

One Talent is not necessarily one Workflow. Create one reusable Workflow per repeatable named output. Split registration, assessment, evidence resolution, calculated recommendation, decision recording, facilitation, outcome confirmation and reporting where they are distinct operations. Ordinary human review uses an explicit human request; it does not automatically require calculated Decision Desk modelling. Collections, Blueprints and schedules serve optional supporting purposes.

## 2. Specify each Workflow and source independently

Registry: purpose/output, trigger, owner, environment/workspace, saved version, visibility, inputs, resource scope, Pod binding, task sources, template version, permissions, completion evidence, failure owner and recovery. Case facts stay in case records/Collections; reusable rules stay in ontology. Bind required templates/procedures independently to each relevant Workflow. Pod association alone does not prove inheritance.

Template registry: version, audience, structure, required fields, source-to-field mappings, units, provenance note, missing-field treatment, branding source and acceptance criteria. Render and inspect completed outputs when required. Template existence is not evidence of retrieval or a completed file.

Use a short linear chain of single-purpose tasks. These kinds are the recorded construction vocabulary; verify the target editor supports each kind rather than assuming an API contract.

| Purpose | Requested kind | Acceptance |
|---|---|---|
| Read/extract | analysis / document_intake | Current content, sources, revision and explicit unavailable inputs |
| Ask a human | human_request | Prior read presented; exact allowed reply and durable human receipt |
| Apply labels | classification | Concrete allowed values, cardinality and result per intended unit |
| Produce a document | document_template_output | Bound template version, populated fields and inspected output; chat-only text uses an analysis/text task, never a document task without a template |
| Make one write | erp_action / integration_action | Exact authorised mutation, built-in consent where required, passed write-path preflight, deterministic payload contract and separate same-run read-back (section 10) |

Task template, ideally fewer than ten lines:

```text
Purpose: [one job and named output].
Inputs: [exact prior result, resource/range and case/revision].
Source: [selected Pod and independently bound procedure/template version].
Output: [schema/document; units/cardinality/allowed labels].
Human reply: [exact requested decision, or not applicable].
Completion: [observed result/receipt and next actor; failure owner].
Write contract: [target record type, operation, action and field map — write tasks only].
Budget: [maximum tool calls and the keyed query to use first — connector-reading steps only].
```

Read before every human question. Use one write per action task followed by a read-back task. Connector action consent and substantive human decisions are distinct; do not insert duplicate case approvals around the same write. Put shared constraints in the Workflow description/procedure. Never embed if/then branching scripts or repeated HOLD walls inside tasks. Define preconditions and supported native gates; text cannot enforce stopping.

Declare each task's output form and verify it survives save (section 4). A task that should answer in chat uses a text/analysis kind and states its format; `document_template_output` is used only with a bound template version, because a document task with no template can fail at runtime instead of returning text. For connector-reading analysis tasks, cap tool calls, query by stable key first and fail with an explicit error when the budget is exhausted or access is denied; never turn a failed or truncated read into an empty result or a no-match answer. Give the three results fixed words, for example `FOUND`, `NO RECORD FOUND` and `READ FAILED`, and let later tasks act only on those words. Put a check that needs its own read, such as "does this record already exist?", in its own read task before the write task.

For a human choice, list the exact replies that count and include an explicit way to refuse a named option, such as `reject 2`. Save the refused option and the full reason, word for word. Any other reply, such as "ok" or "go ahead", is not a choice: ask again. Create no write while a question to the person is still open.

A reply can be lost when a waiting run is reopened. After each reply, check that the run moved on. Sending the same reply again must be safe.

## 3. Prove the read path before expanding configuration

Check: provider connected → resource discovered/opened → returned handle → content reader → actual cited text → relevant task retrieval. A filename, source association, Connected badge or open handle is not readable content. Returned Talent Operations do not establish ontology retrieval. For an authorised isolated probe, put a harmless unique marker only in the source, never in the request or Talent message.

Compare the same approved bounded resource/action in separate contexts when available:

| Context | Record separately |
|---|---|
| External assistant connector | Identity, exposed action and response; not proof of native access |
| Native Converse chat | Selected Pod/version, live read, source text and errors |
| Exact Workflow version/task | Saved bindings, actual type if exposed, read and consent/gate state |

Chat success with Workflow refusal narrows the fault to that execution context; it does not prove a backend cause. A connected document provider exposing handles or only mutation actions does not establish that the provider itself cannot read. Distinguish inspected inventories from assistant reports. Do not prescribe conversion without a format error or verified reader. Do not broaden sharing, introduce dummy writes or silently substitute cached exports to clear failed native gates.

## 4. Inspect saved definitions, publication and invocation separately

Reopen every task. Compare order/count, exact body, requested versus actual kind, selected Pod, Sources, classification values/cardinality and decision flag. Scope inspection to the selected editor; page-wide counts can include hidden controls. Builder narratives and active chat Pods are not saved task bindings. Remove unintended inherited bindings only within authorised scope. Editing a title/body does not prove a native type change; use Not exposed when it cannot be inspected.

Record exact version status and privacy. A family Published badge can refer to an older version. Verify executable workspace attachment and task Pod availability; a personal context may save without a usable workspace ID. Honour the chosen workspace and obtain necessary scope changes rather than silently moving work.

Definition readiness, publication authority, run authority and runtime acceptance are separate. A failed run does not automatically require holding a verified definition in Draft. Publication or automated review does not authorise case decisions, emails or schedules. Verify the selected version in a fresh invocation.

## 5. Verify the native calculated-decision round trip

Use the [decision comparison](decision-desk.md). Show the status and reason for each option to the designated reviewer. Enforce applicable prohibitions before ranking and before any later action. Missing required facts, a changed basis, rejection or timeout prevent the affected action. A calculation alone cannot choose for the reviewer.

Require: originating run/task → case/revision and evidence snapshot → approved policy/weights → native Desk model → actual solve/result → explicit acceptance where required → result linked back to that originating run/task. Record exposed identifiers and payload; mark missing telemetry Not exposed.

A standalone solve proves only that scoped Desk capability, not Workflow handoff/return. A hold-for-evidence model is not weighted fit. One pair is not competitive ranking or calibrated success probability. A decision flag, green tick or Completed run cannot substitute for the result. If later tasks run after a failed read or absent solve, record enforcement failure and stop dependent business writes. Chat arithmetic cannot replace the gate.

## 6. Record decisions and mutations once

Default CONNECTOR_OWNER unless client policy is stricter: authenticated provider email, live assignment/access, current case/revision and evidence basis, explicit human decision, one scoped write and read-back receipt. Shared connections identify the connector owner, not independently the typist. A shared connection never proves who approved: if more than one person can use it, hold the action until the approver confirms in the system of record under their own sign-in. Protected cells/dropdowns do not authenticate a person. Any/all policy and separation of duties come from the owner.

Preserve valid unchanged decisions. Missing context/retrieval does not justify asking again or resending email. New evidence preserves older records, makes dependent calculations stale and reopens only affected decisions. Uploads, consent, publication and agent-authored status are not human approval.

Use a stable operation key, before-values, intended mutation, actual state and receipt. On uncertainty read the ledger and target before retrying. Single writers and running-number ledgers are not atomic locks. Bound ranges to the entire schema including provenance/status. Test dropdowns on populated, blank and new rows; preserve validation/formulas/unrelated records. Protection is not actor authentication.

## 7. Carry the process through outcomes and reporting

Obtain separate party confirmations with evidence, owner and follow-up date. Keep signed deal/commitment value separate from incremental realised receipts. Define reporting date, currency, exchange rule, corrections, refunds and duplicates. Expose discrepancies. Introductions, proposals and grant applications are not realised impact. Generated scenario provenance remains excluded from actual totals even if display mode changes.

Composer shows current stage, evidence coverage, gaps, next actor/action, source/read time and a flowchart with neutral future states. Mark unverified human history Unverified. No decorative approval controls or implied continuous refresh. A calculation-ready workbook is not an end-to-end reporting pass.

## 8. Acceptance and documentation evidence

Maintain an output-by-output ledger: configured, published, invoked, read verified, gate verified, write/read-back verified, human accepted, blocked or not run. Link definitions, runs, results and receipts rather than collapsing them into one green status.

Test happy path plus missing source/identity, wrong actor, duplicate retry, rejection, changed evidence/stale result, failed read that must stop, missing Desk return and reporting exclusion. Use authorised identities/fixtures. No fixture certifies another workspace or production. Seed tests when runtime is unavailable; label them unrun.

For future user documentation retain prerequisites, observed UI steps, expected/actual result, evidence, environment/date, recovery and next owner per feature. Separate owner intent, direct observations, assistant reports and hypotheses. Escalate missing capabilities with the smallest reproducible read/gate/return record; more prompt text is not a backend repair.

## 8. Lifecycle and recovery acceptance

Use [capabilities and acceptance checks](platform-knowledge-and-uat.md) to derive relevant tests; a planned test is not an executed pass. Distinguish saved definition status from run status and inspect version identity on both. After publishing a new version, verify an already-running instance completes on its original version and a fresh run selects the intended version. Creating a new version does not by itself establish in-flight pinning.

Check each required launch path separately: main chat, Collection chat, schedule and pre-attached input. A launch icon or correct extracted answer does not prove all paths, source indexing internals or target-version binding. Record output in chat, timeline status/version and actual task states.

For an authorised controlled failure, verify downstream suspension, Retry step scope and Start over scope. A human wait is a different state and should not be treated as failed-step recovery. Before restarting, reconcile earlier side effects and receipts; starting again must not duplicate a write. Missing recovery controls or unverified suspension remain blockers for the dependent operation.

Test Approve, Reject, request changes, no reply and timeout as distinct results under the agreed policy. A pause alone proves no decision. Inspect actual actor, case/revision, decision value, receipt and resulting continuation; do not translate arbitrary human text, an assistant summary or Completed status into approval. Investigate unexpected approval states without silently repairing history. Native Desk return still needs the separate round-trip evidence in section 5.

For generated documents, verify creation, download/open, native saved-file reread and subsequent task consumption independently. Do not substitute prior chat text or an external assistant's successful file read for failed native handoff. These are acceptance requirements; all newly derived UAT scenarios remain unrun until tested in the authorised target.

## 9. Workflow registry as code

In a lifecycle project the Workflow definitions live in one machine-readable file, `2-pod/workflows/workflows.yaml` (schema `agensia-workflows/1`; skeleton and a commented example in `assets/template-workflow-registry.yaml`). It is the canonical definition; the Pod spec's execution manifest and acceptance ledger summarise it. It holds design intent only: it does not save, publish or run anything on the platform, and it authorises no connector action.

**Fields per Workflow:** `id` (WF-###), `name` (verb first, names the output), `output` (OUT-##), `stories`, `talent`, `trigger`, `owner_role`, `environment`, `status`, `pod_binding`, `sources` (bare upload filenames), `tasks`, `receipts`, `read_back`, `recovery`, `tests`. Each task has `id` (WF-###-T#), `kind`, `purpose`, `inputs`, `source`, `output`, `human_reply`, `completion`, `hl`, `requirements` and, for a human gate, `checkpoint`. Write tasks add `write_contract` (target record type, operation, action, field map, receipt) or are marked `blocked` with the missing action; connector-reading tasks add `budget` (call cap and keyed query); tasks whose output could be mistaken for a document record `output_form` (chat text, document, record or action).

**Derivation from spec-pod story cards:**

- One reusable Workflow per repeatable named output. Merge cards that share an output into one Workflow and list all their stories.
- Task kinds map 1:1 from the card steps: read or extract becomes `analysis` or `document_intake`; labelling becomes `classification`; a document becomes `document_template_output`; a write becomes `erp_action` or `integration_action`; a person's decision becomes `human_request`.
- Every human checkpoint (HC) in the card becomes a `human_request` task that cites the HC id, placed before the write it governs.
- One write per action task, followed by a read-back task. An irreversible or consequential write without a preceding `human_request` and a read-back is a design error.
- Keep tasks short and linear. Shared constraints go in the Workflow description or ontology, not in branching task text.

**Status ladder:** `specified` (designed, not saved) → `saved` (definition saved in the verified non-production target, then reopened and inspected as in section 4) → `verified` (observed run, gate and read-back evidence per sections 3–8) or `blocked` (target unknown, capability unavailable or check failed). Do not skip a step or move a status on narrative alone. `pod_binding` follows the same specified, verified or blocked logic and is checked separately from the definition.

**Check:** run `python3 -I <skill-dir>/scripts/podkit.py check <project> --scope pod`. It resolves every Workflow reference to outputs, stories, requirements, checkpoints and tests (P001), checks the human-request and read-back rule for writes (P002) and warns for a repeatable output with no Workflow (P004). A clean check is not approval and does not prove the platform behaves as specified. The registry records the write contract for every write task (`write_contract`, or `blocked` with the missing action) and the output form for tasks that can be mistaken for a document.

## 10. Write-path preflight, output forms and payload contracts

Before a workflow is published, settle three questions per write task and record the answers in the registry and acceptance ledger. Full pattern and tests: [write path and write relay](write-relay-pattern.md); a worked ERP task-queue implementation is [the ERP write relay example](example-erp-write-relay.md).

1. **Does the write action exist?** Name the target record type, operation, connector action and acting identity, then check the connector's exposed action catalogue. Reading a record type does not prove a write action for it. If the action is missing, mark the write `blocked` with the missing prerequisite, or adopt a declared fallback — the write relay — approved by the owner. Never substitute another record type, a chat note or an unrelated action, and never let the agent improvise a different write at run time.
2. **What exactly is written?** One record, one operation, an allowlisted field map with exact keys, types, sources from the confirmed step, missing-value rules and forced defaults (tenant or company, mode, currency). Blank is never zero; separate amounts are never summed; unconfirmed fields are left out, and a stored value is cleared only by an explicit, approved instruction. The task text carries the payload skeleton verbatim; the agent fills values, it does not choose them. A write uses the connector's action name and payload contract; a platform confirmation click before the call is execution consent, separate from the substantive human decision at the preceding gate.
3. **How is the result proven?** Each write returns a receipt (outcome, record identifier, correlation key) and is followed by a read-back task in the same run that compares every confirmed field and reports differences. A failed write leaves no partial record and a Failed receipt; the dependent steps stop.

**Output form:** a task intended to reply in chat is a text/analysis task with a stated format. A task intended to produce a file is a document task with a bound template version. Check the saved task kind after publication setup; do not rely on the title or the authoring intent.

**Write relay:** when the connector only writes standard record types, create a dedicated queue of that standard record in the target tenant, write the payload into it through the connector's supported action, and let a single automation rule validate and apply the payload to the target record, stamp a Processed or Failed result and append a receipt. The rule confirms the item's creator and a person's approval of that exact write from system records, not from the payload. It also enforces the target and field allowlist, tenant and mode, required fields and no re-processing, and rejects any unrecognised line; the workflow read-back still verifies the target record. The write relay is a controlled write path owned in the data and connector catalogue, not a prompt workaround.
