# Write path, payload contracts and the write relay

Use at G0, G3, G6 and G8 for any workflow task that writes to another system. This reference covers three things: proving that a write path exists before a workflow is published, defining the payload deterministically, and the generic **write relay** fallback for record types that the connector can read but cannot write directly. For a concrete ERP task-queue implementation, see [the ERP write relay example](example-erp-write-relay.md).

**Production prohibition:** design and test only against verified non-production targets. Never point a write, relay, automation rule or test at production or an unknown environment.

## Contents

- 1. Write-path preflight
- 2. Deterministic write contract
- 3. Write relay: generic term and qualifying criteria
- 4. Payload format
- 5. Safety, receipts and failure states
- 6. Acceptance checks and tests
- 7. Retiring or keeping the relay
- 8. Lessons from live use

## 1. Write-path preflight

Run this before publishing any workflow with a write task (`erp_action` / `integration_action`), and record the result in the workflow registry or acceptance ledger.

1. **Name the write precisely.** Target record type, operation (create, update or state change), record key, connector action name, acting identity and tenant/company scope. One write task targets one record type and one record.
2. **Check the connector's action catalogue.** Read and write actions are separate capabilities: a connector that can read a record type may expose no create or update action for it, and its write actions may cover only some standard record types. List the actions actually exposed for the connected account; a read success or a generic "connected" status does not prove a write action.
3. **Decide the route.**
   - The action exists and can set the required fields: verify it on a synthetic fixture in the non-production target before publishing (section 6).
   - The action does not exist: mark the write `blocked` and state the missing prerequisite, or adopt an approved **write relay** (section 3). Never silently substitute a different record type, a chat note or an unrelated standard record.
4. **Prefer a configured relay over ad hoc tool use.** A step whose prompt says only "update the record" invites the agent to improvise once the direct action is unavailable. Put the chosen route, action name and payload format in the task text and the registry.
5. **Expect platform consent prompts.** A platform may ask the operator to confirm a tool run before the connector call executes. That click is execution consent for one prepared call, separate from the substantive human decision at the preceding `human_request` gate. Record both in the evidence and count the click in flow time.

## 2. Deterministic write contract

Record in the workflow registry or spec for every write task. The workflow agent copies values from the confirmed human decision; it does not decide the values.

| Element | Requirement |
|---|---|
| Target and operation | Record type, create or update, stable record identifier or lookup key |
| Action | Exact connector action name (or relay step) and acting identity |
| Field map | `field key | type | source step | required | missing-value rule` — exact keys, casing and value domain |
| Defaults | Tenant/company, mode (for example rehearsal vs actual), currency and other constants fixed by the task, not invented by the model |
| Missing values | Blank stays blank (never zero); an unconfirmed field is left out of the payload; clearing a stored value needs an explicit, approved clear instruction (section 4); no summed totals; amounts and counts never defaulted |
| Scope | Allowlist of writable fields and records; cross-tenant or cross-company updates rejected |
| Receipt | Record identifier, outcome, time and correlation key returned to the run |
| Read-back | A separate task in the same run reads the stored record and compares every confirmed field; differences are reported, not smoothed over |
| Failure | No partial write; error text captured; dependent steps stop; the failure owner is named |

Task text should carry the payload skeleton verbatim inside a fenced or plain block, with placeholders in angle brackets and one field per line. Free prose ("write the relevant values") is not a payload contract.

## 3. Write relay: generic term and qualifying criteria

A **write relay** is an approved indirect write route: the connector writes a record of a standard type it already supports (the relay item), and a server-side rule owned by the target system validates that item and performs the intended create or update on the target custom record type.

Use the generic term **write relay** in the design, registry and acceptance ledger. Call it a bridge only when explaining it in conversation. The ERP task-queue implementation in [the example reference](example-erp-write-relay.md) is one instance and is not part of the method requirements.

A route qualifies as a write relay only when **all** of these criteria are met:

1. **Verified gap.** The write-path preflight proves the connector has no direct, verified write action for the target record type. The relay is not a shortcut past an available action.
2. **Writable carrier.** The target system (or its connector) has a standard record type the connector can create or update, usable as the relay item, and a native server-side trigger or automation rule that can execute on item creation or on an approved state change.
3. **Deterministic payload.** The task sends a line-oriented plain-text payload in the item's long-text field (section 4), independent of model phrasing; the step text carries the payload skeleton verbatim.
4. **Server-side control.** The trigger rule enforces a target and field allowlist, forces tenant/scope and mode defaults, validates required fields and types before writing, and rejects unknown or malformed input. The rule is owned, versioned and recorded in the data and connector catalogue.
5. **Authorised origin and verified approval.** The rule itself confirms who created the item and that a person approved this exact write (section 5). A payload that says it was approved is not evidence.
6. **No other way in.** People and connectors outside a named admin group cannot create, change or delete the target records directly (section 5, "Close the direct route"). While the direct route is open, the relay is a convenience and not a control: report it as open.
7. **Receipt and read-back.** Every relay item gets a machine-readable receipt (outcome, target record id, short message) and a processed or failed state; a separate task in the same run reads the target record through the connector and compares every confirmed field. A processed relay item alone is not acceptance.
8. **Audit and safety.** One dedicated queue container, one active rule per queue, original payload and receipt retained (never deleted), no partial write, no duplicate on replay, and no write to production or an unknown tenant. All tests run on synthetic fixtures in non-production.

If any criterion is missing, the write stays `blocked`; do not label a prompt workaround, a chat message or an unrelated record change as a relay.

## 4. Payload format

A plain-text, line-oriented format survives plain records, rich-text fields and automated agents better than nested JSON. Example:

```text
RELAY_WRITE v1
TARGET: <record_type>
OP: create
RECORD_ID: <numeric id, update only>
APPROVAL_REF: <id of the approval record for this write>
CLEAR: <fields to empty, update only, omit when none>
DATA:
field_one: <value from the confirmed step>
field_two: <value from the confirmed step>
amount_field: 1250.00
```

Rules for the task text:

- State that the payload is plain text, one item per line, no markdown, no bullets, no HTML, no commentary before or after.
- Placeholders take values from the preceding confirmed step only; do not invent, round or combine values.
- Keep each value on one line (replace line breaks with spaces); colons inside a value are allowed after the first separator.
- Leave out every blank or unconfirmed field. Do not send `null`, an empty value or `0` for it: on an update, an empty value can erase what is stored.
- To empty a stored field on purpose, name it in `CLEAR:`. The person must have approved that clearing, and the field must be on the clearable list.
- Never send a computed total where two separate fields are expected.
- Numeric identifiers are digits only; dates use one stated format across steps.

Parser rules for the trigger rule (defensive):

- Strip the rich-text wrapper and common entities; treat a line as a field only when the token before the first colon is a safe identifier (letters, digits, underscore) and is on the field allowlist.
- Reject the whole item when any non-blank line is not a known header or an allowlisted `field: value` line, when a header or field appears twice, or when a field appears in both `DATA:` and `CLEAR:`. Never join an unrecognised line to the previous value: that hides a misspelt field and stores wrong text.
- Reject an empty or `null` value. On an update, change only the fields in `DATA:` and `CLEAR:`; every other stored field stays as it is.
- Values are cast by the target field type: integer, decimal, boolean, date, date-time, reference id, selection, text.
- Reject unknown fields, unknown targets, missing required fields and malformed values before calling create or write.
- Guard against re-processing: a receipt marker in the item stops a repeat run; a state check alone can be wrong when a default state happens to match.

## 5. Safety, receipts and failure states

- **Authorised origin.** Restrict who can create items in the queue. The rule reads the creator from the system-set creator field, never from the payload, and rejects anyone outside the allowlist of relay identities.
- **Verified approval.** Choose one route and record it. If neither is possible, the write stays `blocked`.
  - **Approval record in the target system.** The rule looks up `APPROVAL_REF` in a store the relay identity cannot write to. The record must show an approved decision by an authorised person who is not the item's creator, for the same target, operation, record and values. It must be unexpired and unused; the rule marks it used in the same transaction as the write.
  - **Approval on the relay item.** The item waits in an awaiting-approval state. Only the approver group can move it to approved, the payload is locked from then on, and the rule runs on that change. The rule checks that the person who moved it is an authorised approver and not the item's creator. `APPROVAL_REF` is then the item's own id or is left out. The workflow waits for the result and treats a missed deadline as not written.
- **Name the exact approval control.** Tell the approver which control to use and where it is. A second control with a similar name, such as a status button beside the workflow stage, must do nothing. Test it: use the wrong control once and confirm that nothing is saved.
- **Three outcomes, not two.** The item ends as saved, failed or not approved. Refusing is a normal result with its own state and receipt. When someone replies "done" in the workflow, that only means "go and look": the next task reads the item and reports NOT SAVED unless the receipt says saved.
- **Tell the approver.** Name how the approver learns that an item is waiting, and when it expires. If nothing alerts them, record that as an open item.
- **Stale items.** Store the target record's last-changed time when the item is created. At approval, refuse the update if the record has changed since then. Otherwise an older item can overwrite newer data.
- **Close the direct route.** Give normal users and the connector's identity read-only access to the target records, and remove the right to delete. First list every step that the requirements ask a person to do by hand in that system, such as moving a stage. Give each one a guarded action that makes only that change, checks the person and the conditions, and logs it.
- **Allowlist** target record types and writable fields. A relay that accepts any record type or any field is a remote-code shortcut, not a control.
- **Tenant and mode** are forced by the relay from the task defaults, not trusted from free text. Always reject cross-tenant updates and non-rehearsal modes. No approval changes this: live use belongs to the client's separate release process.
- **One record per case.** Name the business key, such as one payment record per order. Refuse a create when that key already has a record. Later facts update the same record, so an amount is never counted twice. If two records already exist, stop and ask a person.
- **Missing numbers.** Many systems store an empty number as 0. Add a field beside each such number that says given or missing. The rule sets it, never the payload. The read-back reports "missing", not 0.
- **Validate required fields before create.** Catch validation errors in the rule and write a failed receipt; do not rely on the outer transaction rollback to produce an audit trail.
- **No partial write.** Create or update is a single call; if it fails, the target record is unchanged and the relay item is failed with the reason.
- **Receipt location**: write the receipt in a field that only the rule can change. Reject a payload that contains the receipt marker, because supplier text could imitate a success receipt.
- **Receipt content**: OK or FAILED, affected record id if any, and a short message. Keep receipts machine-readable enough for a read-back or ledger step.
- **Relay items are audit records.** Do not delete them after processing; move them to processed or failed states and keep the payload.

## 6. Acceptance checks and tests

All tests run on synthetic fixtures in a verified non-production target.

| Case | Expected result |
|---|---|
| Read preflight | Connector lists the readable record type; read-only action confirms access |
| Write preflight | Connector exposes the needed write action, or the write is declared blocked or routed through an approved write relay |
| Relay create | Processed state, receipt has new record id, target record read-back equals payload |
| Relay update | Processed state, only named fields changed, fields left out keep their stored values, read-back equals payload |
| Unauthorised creator | Failed state; no target record changed |
| Approval missing, rejected, expired, already used, given by the creator, or for different values | Failed state or still awaiting approval; no target record changed |
| Missing required field | Failed state, receipt names the missing field, no target record created |
| Wrong tenant or mode | Rejected with receipt; no target record changed |
| Unknown field, unrecognised line, repeated field, empty or `null` value, or bad type | Rejected before write; no target record changed |
| Clear a field | Emptied only when named in `CLEAR:`, clearable and approved |
| Replay or duplicate item | Second item is rejected or is a no-op; never a duplicate record |
| Direct edit of the target record by a normal user or the connector identity | Refused by the target system |
| Similar-looking control used instead of the approval control | Nothing saved; the item still waits |
| Approver refuses | Nothing saved; the workflow reports NOT SAVED |
| Target record changed while the item waited | Update refused; the newer data stays |
| Create for a key that already has a record; two waiting creates for one key | Refused, or only the first one is saved |
| Required number is unknown | Stored as missing and reported as missing, never as 0 |
| Read-back in the same run | Workflow completes only when stored values equal the confirmed values; any difference is reported as a mismatch |
| Human gate plus consent click | Evidence shows the human decision before the write and the platform confirm action for the prepared tool call |

## 7. Retiring or keeping the relay

Record the relay in the data and connector catalogue with owner, tenant, queue reference, trigger rule reference, allowlist and test evidence. When the connector later exposes a direct write action for the record type, verify it on the same fixtures and switch the workflow task in a new version; retire the relay rule only after the owner approves and the direct path passes read-back. Until then the relay is the write path, not a temporary prompt tweak.

## 8. Lessons from live use

These come from a rehearsal of this pattern with an ERP task queue and made-up data. Check each one on your own systems.

- **Test the refusals through the real route.** A stand-in test can pass while the real screen has a second "Approved" button. Run at least one item each for approved, refused and wrong control in the target system.
- **Change the rule and every sender together.** Once the rule accepts a new payload version, it must refuse the old one. A workflow that was missed then fails safely.
- **Check rights with the real accounts.** An access list can look right while another group still allows edits. Try the change as each account, in a way that is rolled back.
- **One person with two accounts is a rehearsal.** It shows that the control works. It does not prove separation of duties.
