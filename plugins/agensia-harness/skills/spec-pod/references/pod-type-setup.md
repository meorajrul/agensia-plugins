# Setup Pod guide

A Setup Pod takes a new subscriber from an empty workspace to one tested workflow. It suggests each step, and an administrator confirms before anything is created. Highest authority: HL2, prepares for approval.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big
- Platform check

## Use it when

- A customer has just subscribed to a Pod or Pack.
- The Pack needs connections, settings, workflows or schedules before it is useful.
- Settings change later, such as a new approver or system.

**Use something else when:** A single Knowledge Pod with no connections needs only a short welcome message. A Pack has one Setup Pod, not one for each Pod.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `setup-00-checklist.md`

| Heading | What to write |
|---|---|
| Ready checklist | The access, licences, connections and source files needed |
| Workflow list | Each workflow file, what it produces, essential or optional |
| Schedule list | Each schedule, its time, time zone, owner and end date |
| First success | The one task a new user completes on day one with sample data |
| Running setup again | How it finds existing items and resumes skipped ones |
| Setup record | Each item marked done, skipped or blocked, with owner and date |

### `setup-01-settings.md`

| Heading | What to write |
|---|---|
| Settings card | Company name, approvers, limits, time zone, currency and output destination |
| Questions to ask | Only the settings it cannot find, one question each |
| Read-back | What the administrator confirms before anything is created |

### `starter-prompts.md`

| Heading | What to write |
|---|---|
| Suggested prompts | Three to five prompts that match tested scenarios |
| What to expect | The result each prompt gives |

### `sample-data-*.md`

| Heading | What to write |
|---|---|
| Sample records | Invented records only, never real customer or personal data |
| Expected result | What the first run on this data must return |

## Filled example

Fictional. A purchasing Pack is set up for a new customer.

### Example: `setup-00-checklist.md`

```markdown
# Setup checklist: Purchasing Pack

Version: 1.0 | Status: draft | Owner: Workspace Administrator

## Ready checklist

- [ ] The person has administrator access
- [ ] Purchase records are connected, read access tested
- [ ] The current purchasing policy is uploaded
- [ ] The Purchasing Manager is named as approver

## Workflow list

| File | Produces | Needed? |
|---|---|---|
| workflow-01-quotation-comparison | Quotation Comparison Report | Essential |
| workflow-02-purchase-order | Purchase order draft | Optional |

## Schedule list

| File | Runs | Time zone | Owner | Ends |
|---|---|---|---|---|
| schedule-01-overdue-quotations | Every Monday 08:30 | Asia/Kuala_Lumpur | Purchasing Manager | 2027-12-31 |

## First success

Compare the three sample quotations and see the finished report, in one sitting.

## Running setup again

Look for each item by name first. Update nothing without asking. Create only what is missing, and start at the first item marked skipped or blocked.

## Setup record

| Item | Status | Owner | Date |
|---|---|---|---|
| Purchase records connection | Done | Workspace Administrator | 2026-01-20 |
| Email connection | Blocked: waiting for IT | IT Manager | 2026-01-20 |
| workflow-02-purchase-order | Skipped | Workspace Administrator | 2026-01-20 |
```

### Example: `setup-01-settings.md`

```markdown
# Settings: Purchasing Pack

Version: 1.0 | Status: draft | Owner: Workspace Administrator

## Settings card

| Setting | Value | Found or asked |
|---|---|---|
| Company name | Example Trading | Found in the workspace |
| Approver | Purchasing Manager | Asked |
| Approval limit | RM50,000 | Found in the purchasing policy |
| Time zone | Asia/Kuala_Lumpur | Asked |
| Currency | RM | Found in the purchase records |
| Reports are saved to | The purchase request | Asked |

## Questions to ask

1. Who approves purchases, and who covers when they are away?
2. Which time zone should schedules use?
3. Where should finished reports be saved?

## Read-back

Show the full settings card and ask: "Are these settings correct? Reply yes, or tell me what to change." Create nothing before a yes.
```

### Example: `starter-prompts.md`

```markdown
# Starter prompts: Purchasing Pack

Version: 1.0 | Status: draft | Owner: Workspace Administrator

## Suggested prompts

1. "Compare these quotations for request PR-0001."
2. "How many quotations do I need for a RM42,000 purchase?"
3. "Which purchase requests are waiting for quotations?"

## What to expect

| Prompt | Result | Tested by |
|---|---|---|
| 1 | A Quotation Comparison Report waiting for approval | scenario-01 |
| 2 | A cited answer from the purchasing policy | scenario-02 |
| 3 | A list with dates, or "nothing to report" | scenario-03 |
```

### Example: `sample-data-quotation-comparison.md`

```markdown
# Sample data: quotation comparison

Version: 1.0 | Status: draft | Owner: Workspace Administrator

## Sample records

Invented records for request PR-0001, 20 laptops.

| Supplier | Price | Delivery | Warranty | Valid until |
|---|---|---|---|---|
| Supplier A | RM46,000 | 10 days | 12 months | 2027-12-31 |
| Supplier B | RM42,000 | 13 days | 24 months | 2027-12-31 |
| Supplier C | RM39,000 | 21 days | 24 months | 2027-12-31 |

## Expected result

A report with three complete quotations, the same figures as above and an approval request to the Purchasing Manager.
```

## Bad example

`setup-01-settings.md`, written badly:

```markdown
# Settings

## Settings card

Use sensible defaults and create all workflows and schedules automatically.

## Questions to ask

TODO
```

What is wrong:

- "Sensible defaults" are guesses. A wrong approver or time zone breaks every workflow after it.
- Everything is created without a yes from the administrator.
- Nothing is read back, so mistakes appear only in daily use.

**Nothing to list?** If the Pack has no saved workflow or schedule, keep the heading and write why, for example "None in this Pack: the officer starts each comparison by hand."

## Tests

| Test | Pass when |
|---|---|
| Empty workspace | Reaches one successful sample run |
| Setup run twice | Creates no duplicates |
| Person without administrator rights | Stops and names who can continue |
| Connection missing | Marks it blocked and continues with the rest |
| Setup left halfway | Resumes at the right step |

## When it gets too big

Keep one Setup Pod for each Pack. Add one numbered file for each large area, such as `setup-02-connections.md`, and list it in the checklist. If two customer groups need different setups, they probably need two Packs.

The general rules are in [Pod types](pod-types.md), section 8.

## Platform check

**Confirm in non-production first:** whether the platform lets a Pod create a saved workflow or schedule. If it cannot, the Setup Pod gives the administrator text to paste into the builder.
