# Example: ERP task-queue write relay

This is an **ERP implementation example** of the generic [write relay pattern](write-relay-pattern.md). It shows one way to meet the criteria when an ERP connector can write standard task records but cannot write a custom business record type. Adapt names, fields and states to your ERP; the generic rules and acceptance checks stay in the main reference.

**Production prohibition applies.** Build and test this only in a verified non-production ERP and tenant, with synthetic fixtures.

## When this example fits

- The connector can read the custom record type but exposes no create or update action for it.
- The ERP has a standard task or activity record the connector can create with a long-text description.
- The ERP has a native automation rule (server-side trigger) that can create or update the custom record on task creation.
- The owner approves the relay and a dedicated queue project or list exists for it.

## 1. Queue container and states

- Create one dedicated project or list in the target tenant, for example `Write Relay (rehearsal)`. Do not reuse a shared operational list whose tasks already mean something else.
- Add states `New` (default landing state), `Processed` and `Failed`. Keep `Processed` and `Failed` folded or archived so only exceptions need attention.
- The automation rule runs on task creation in this container only and fires when the description contains the marker `RELAY_WRITE`.

## 2. One task per write

The workflow write task calls the connector's standard task-create action with three values and nothing else:

| Connector field | Value |
|---|---|
| Title | `RELAY_WRITE <target record type> <create or update> <short reference>` |
| Project or list | The dedicated relay container id |
| Description | The plain-text payload (section 3), copied verbatim, no markdown or commentary |

Task text for the workflow step states the payload block verbatim and tells the agent to fill placeholders only from the preceding confirmed step. Do not ask the agent to "write the record" in prose: when the direct action is missing it will improvise.

Platform consent prompts: many platforms ask the operator to confirm a prepared tool call before the connector runs. That confirm click is execution consent for one call, separate from the business approval gate in the preceding `human_request` task. Record both, and count the click in flow time.

## 3. Payload example

```text
RELAY_WRITE v1
TARGET: supplier_invoice
OP: update
RECORD_ID: 1042
DATA:
status: approved
approved_on: 2026-03-04
approval_ref: HC-001-20260304-01
amount: 1250.00
note: Approved in the human gate. null values stay empty.
```

Payload rules:

- One item per line; `TARGET`, `OP` (create or update) and `RECORD_ID` (update only) sit before `DATA:`.
- After `DATA:`, every `field: value` line maps to a target field; continuation lines without a known field key join the previous value.
- `null`, `none`, blank or `<blank>` means empty. Never send `0` for an unknown amount; never send a computed total where two separate amounts belong.
- Every value in the confirmed step is copied exactly; colons inside a value are allowed after the first separator; dates use one stated format.

## 4. Automation rule and parser

Attach one active server-side code action to the rule. The action runs in the creator's transaction or as its own configured user, depending on the ERP; record which.

Defensive parser outline (adapt to ERP scripting limits; many runtimes restrict imports):

1. Guard: if the description already contains the receipt marker (`RELAY RESULT:`), do nothing. This is safer than a state check alone, because a new task may already default to a processed state if no default state exists.
2. Strip the rich-text wrapper and HTML entities; treat `<br>` and closing paragraph tags as line breaks; strip remaining tags.
3. Scan lines before `DATA:` for `TARGET`, `OP`, `RECORD_ID`. Scan lines after for `field: value` only when the token before the colon is a safe field identifier on the allowlist.
4. Build a values map and cast by target field type: integer, decimal, boolean, date, date-time, reference id, selection, text.
5. Validate target and field allowlist, required fields, tenant and mode before writing.
6. Apply one write: create the target record for `create`, or browse by `RECORD_ID`, confirm it belongs to the tenant and write only the named fields for `update`.
7. Catch errors, set the task state to `Processed` or `Failed`, and append `--- RELAY RESULT: OK - updated record id 1042` or `--- RELAY RESULT: FAILED - <reason>` to the description. Never delete the task.

Safety rules built into the action:

- Allowlist target record types and writable fields; reject anything else with a failed receipt.
- Force tenant/company and rehearsal-vs-actual mode from task defaults; reject cross-tenant updates and non-rehearsal modes unless the owner approved them.
- Validate required fields before create so missing data gives a failed receipt, not a database error or partial write.
- One active rule per queue; when editing the rule, update the existing action instead of adding a second one. Two active actions process the task twice.
- Never execute or evaluate field text; only cast and assign values.

## 5. Workflow read-back

The workflow's next task reads the target record through the connector (reads usually work on the custom record type) and compares every confirmed field with the operator-confirmed values: field-by-field match or mismatch, blanks still blank, write receipt present, and Match stage not changed if the workflow was not authorised to change it. A relay task in `Processed` state alone is not acceptance.

## 6. Example acceptance set

| Case | Task payload | Expected |
|---|---|---|
| Create | `OP: create` with all required fields | Task `Processed`, receipt has new id, read-back equals payload |
| Update | `OP: update`, `RECORD_ID` of an existing non-production record | Task `Processed`, only named fields changed, read-back equals payload |
| Missing required field | `OP: create` without a required key | Task `Failed`, receipt names the missing keys, no record created |
| Wrong tenant / mode | `TARGET` in another tenant or non-rehearsal mode | Task `Failed`, receipt rejects, nothing changed |
| Unknown field or bad type | Field not on allowlist or non-numeric amount | Task `Failed`, nothing changed |
| Replay | Same payload task created twice | Second task rejected or no-op; no duplicate record |
| Self-trigger | Rule rewrites task state and description | No second processing; receipt marker stops recursion |

## 7. Evidence to keep

Record in the data and connector catalogue: ERP tenant and environment, relay list and id, default and processed/failed state ids, trigger rule reference, action code version, allowlist, owner role, test results and date. When the connector later offers a direct write action for the target record type, switch the workflow task in a new version and retire the rule only after direct-path tests pass.
