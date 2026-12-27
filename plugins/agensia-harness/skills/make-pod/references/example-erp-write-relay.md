# Example: ERP task-queue write relay

This is an **ERP implementation example** of the generic [write relay pattern](write-relay-pattern.md). It shows one way to meet the criteria when an ERP connector can write standard task records but cannot write a custom business record type. Adapt names, fields and states to your ERP; the generic rules and acceptance checks stay in the main reference.

**Production prohibition applies.** Build and test this only in a verified non-production ERP and tenant, with synthetic fixtures.

## Contents

- When this example fits
- 1. Queue container and states
- 2. One task per write
- 3. Payload example
- 4. Automation rule and parser
- 5. Workflow read-back
- 6. Example acceptance set
- 7. Evidence to keep

## When this example fits

- The connector can read the custom record type but exposes no create or update action for it.
- The ERP has a standard task or activity record the connector can create with a long-text description.
- The ERP has a native automation rule (server-side trigger) that can create or update the custom record when a task is approved or created.
- The owner approves the relay and a dedicated queue project or list exists for it.
- The ERP can restrict who creates tasks in the queue and who approves them.

## 1. Queue container and states

- Create one dedicated project or list in the target tenant, for example `Write Relay (rehearsal)`. Do not reuse a shared operational list whose tasks already mean something else.
- Add states `Awaiting approval` (default landing state), `Approved`, `Processed` and `Failed`. Only the approver group may move a task to `Approved`; only the rule may set `Processed` or `Failed`. Keep `Processed` and `Failed` folded or archived so only exceptions need attention.
- Add a state `Not approved` for refusals. Tell approvers to use the row of states at the top of the task. Many ERPs also show a small status button that says "Approved"; it must not trigger the rule.
- Give normal users read-only access to the custom records. Keep edit rights for a named admin group and delete rights for nobody.
- Allow only the connector's service identity to create tasks in this container. Lock the description once the task is `Approved`.
- The automation rule runs in this container only, when a task moves to `Approved` and its description contains the marker `RELAY_WRITE`. This is the approval-on-the-item route in the [main reference](write-relay-pattern.md). If approvals are stored as separate ERP records, the rule may run on creation and look up `APPROVAL_REF` instead.

## 2. One task per write

The workflow write task calls the connector's standard task-create action with three values and nothing else:

| Connector field | Value |
|---|---|
| Title | `RELAY_WRITE <target record type> <create or update> <short reference>` |
| Project or list | The dedicated relay container id |
| Description | The plain-text payload (section 3), copied verbatim, no markdown or commentary |

Task text for the workflow step states the payload block verbatim and tells the agent to fill placeholders only from the preceding confirmed step. Do not ask the agent to "write the record" in prose: when the direct action is missing it will improvise.

Platform consent prompts: many platforms ask the operator to confirm a prepared tool call before the connector runs. That confirm click is execution consent for one call, separate from the business approval gate in the preceding `human_request` task. Record both, and count the click in flow time. Neither replaces the approval that the ERP rule checks: the approver may see the same facts in both places, but only the ERP record proves approval to the rule.

## 3. Payload example

```text
RELAY_WRITE v1
TARGET: supplier_invoice
OP: update
RECORD_ID: 1042
APPROVAL_REF: HC-001-20260304-01
DATA:
status: approved
approved_on: 2026-03-04
amount: 1250.00
note: Matched to the purchase order.
```

Payload rules:

- One item per line; `TARGET`, `OP` (create or update), `RECORD_ID` (update only), `APPROVAL_REF` and the optional `CLEAR` (update only) sit before `DATA:`. `APPROVAL_REF` links the task to the workflow's human decision; on its own it proves nothing.
- After `DATA:`, every line is `field: value` for an allowlisted field. An unrecognised or repeated line fails the task; it never joins the previous value.
- Leave out unconfirmed fields. An empty or `null` value fails the task. To empty a stored field, name it in `CLEAR:` with approval. Never send `0` for an unknown amount; never send a computed total where two separate amounts belong.
- Every value in the confirmed step is copied exactly; colons inside a value are allowed after the first separator; dates use one stated format.

## 4. Automation rule and parser

Attach one active server-side code action to the rule. The action runs in the acting person's transaction or as its own configured user, depending on the ERP; record which. Running with higher rights than the creator is why steps 2 and 3 come before any parsing.

Defensive parser outline (adapt to ERP scripting limits; many runtimes restrict imports):

1. Guard: if the receipt field is already filled, do nothing. Only the rule can write that field. This is safer than a state check alone, because a new task may already default to a processed state if no default state exists. Fail a task whose description contains `RELAY RESULT:`; text from outside must not look like a receipt.
2. Check the origin: read the system-set creator and fail the task unless it is the allowed service identity.
3. Check the approval: confirm that the person who moved the task to `Approved` is in the approver group and is not the creator, and that the description has not changed since.
4. Strip the rich-text wrapper and HTML entities; treat `<br>` and closing paragraph tags as line breaks; strip remaining tags.
5. Read known headers before `DATA:` and `field: value` lines after it. Fail the task on any other non-blank line, a repeated header or field, an empty or `null` value, or a field name that is not a safe identifier on the allowlist.
6. Build a values map and cast by target field type: integer, decimal, boolean, date, date-time, reference id, selection, text.
7. Validate target and field allowlist, required fields, tenant and mode before writing.
8. Refuse a `create` when the business key already has a record, and refuse an `update` when the record changed after the task was created. Set the "given or missing" field beside each number.
9. Apply one write: create the target record for `create`, or browse by `RECORD_ID`, confirm it belongs to the tenant and write only the fields in `DATA:` and `CLEAR:` for `update`.
10. Catch errors, set the task state to `Processed` or `Failed`, and write `RELAY RESULT: OK - updated record id 1042` or `RELAY RESULT: FAILED - <reason>` in the receipt field. Never delete the task.

Safety rules built into the action:

- Never take the creator, the approver or the approval result from the task text.
- Allowlist target record types and writable fields; reject anything else with a failed receipt.
- Force tenant/company and rehearsal-vs-actual mode from task defaults; always reject cross-tenant updates and non-rehearsal modes. No approval changes this.
- Fail a task whose `APPROVAL_REF` already has a processed task in the queue.
- Validate required fields before create so missing data gives a failed receipt, not a database error or partial write.
- One active rule per queue; when editing the rule, update the existing action instead of adding a second one. Two active actions process the task twice.
- Never execute or evaluate field text; only cast and assign values.

## 5. Workflow read-back

The workflow waits until the relay task is `Processed`, `Failed` or `Not approved`; if approval does not arrive by the deadline, the write is reported as not done. Its next task then reads the target record through the connector (reads usually work on the custom record type) and compares every confirmed field with the operator-confirmed values: field-by-field match or mismatch, fields left out unchanged, write receipt present, and the record's stage unchanged if the workflow was not authorised to change it. A relay task in `Processed` state alone is not acceptance.

## 6. Example acceptance set

| Case | Task payload | Expected |
|---|---|---|
| Create | `OP: create` with all required fields | Task `Processed`, receipt has new id, read-back equals payload |
| Update | `OP: update`, `RECORD_ID` of an existing non-production record, one stored field left out | Task `Processed`, only named fields changed, the field left out keeps its value, read-back equals payload |
| Not approved | Valid payload, task still `Awaiting approval` | Nothing changed |
| Refused | Approver moves the task to `Not approved` | Nothing changed; the workflow reports NOT SAVED |
| Wrong control | Approver uses the status button, not the state | Nothing changed; the task still waits |
| Second record | `OP: create` for a key that already has a record | Task `Failed`, receipt names the existing record |
| Record changed while waiting | Target record edited after the task was created | Approval refused, newer data kept |
| Wrong creator | Valid payload created by a person or another integration | Task `Failed`, nothing changed |
| Self-approval | Creator moves the task to `Approved` | Move refused or task `Failed`, nothing changed |
| Edited after approval | Description changed after `Approved` | Edit refused or task `Failed`, nothing changed |
| Missing required field | `OP: create` without a required key | Task `Failed`, receipt names the missing keys, no record created |
| Wrong tenant / mode | `TARGET` in another tenant or non-rehearsal mode | Task `Failed`, receipt rejects, nothing changed |
| Unknown field or bad type | Field not on allowlist or non-numeric amount | Task `Failed`, nothing changed |
| Unrecognised or repeated line | Extra text line, or `amount` sent twice | Task `Failed`, nothing changed |
| Empty value | `amount: null` or `amount:` | Task `Failed`, stored value kept |
| Replay | Same payload task created and approved twice with one `APPROVAL_REF` | Second task `Failed` or no-op; no duplicate record |
| Self-trigger | Rule changes the task state and receipt field | No second processing; the filled receipt field stops recursion |
| Imitated receipt | A note in the payload contains `RELAY RESULT: OK` | Task `Failed`, nothing changed |

## 7. Evidence to keep

Record in the data and connector catalogue: ERP tenant and environment, relay list and id, default and processed/failed state ids, trigger rule reference, action code version, allowlist, allowed creator identity, approver group, owner role, test results and date. When the connector later offers a direct write action for the target record type, switch the workflow task in a new version and retire the rule only after direct-path tests pass.
