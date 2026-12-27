# Monitoring Pod guide

A Monitoring Pod watches records on a schedule and reports only what crosses an agreed limit. It changes nothing. Highest authority: HL0, read only.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

- The figures or records already exist and can be read.
- An owner has agreed a clear limit.
- Someone will act on the alert.

**Use something else when:** If a finished report is needed every time, use a Workflow Pod. If someone asks questions about the data, use a Knowledge Pod.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `watch-list.md`

| Heading | What to write |
|---|---|
| What to watch | Each record or figure, and where it is read |
| Owner | Who owns the watch list |

### `thresholds.md`

| Heading | What to write |
|---|---|
| Limits | Each limit with its unit, source and what happens exactly on the limit |
| Repeat rule | When the same breach is reported again |

### `alert-format.md`

| Heading | What to write |
|---|---|
| Recipient | Who gets the alert, and who covers |
| Alert layout | The fields every alert shows |
| Quiet result | What it says when nothing crossed a limit |
| Source not readable | What it says when a source could not be read; never report it as quiet |

### `schedule-*.md`

| Heading | What to write |
|---|---|
| Frequency | The day and time it runs |
| Time zone | The named time zone |
| End date | When it stops, and who can pause it |
| Must not | Approve, change records or message outsiders |
| First run | The one-time test, and who checks it |

## Filled example

Fictional. A purchasing manager wants to know which purchase requests have waited too long.

### Example: `watch-list.md`

```markdown
# Watch list: waiting purchase requests

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## What to watch

| ID | Record | Figure | Read from |
|---|---|---|---|
| W-01 | Open purchase requests without quotations | Working days since created | Purchase records, read access only |

## Owner

The Purchasing Manager owns this list and approves changes to it.
```

### Example: `thresholds.md`

```markdown
# Limits: waiting purchase requests

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Limits

| ID | Alert when | Exactly on the limit | Source |
|---|---|---|---|
| W-01 | More than 5 working days | 5 days is not a breach | Purchasing policy 3.0, section 7 |

## Repeat rule

Report the same request again only after 10 more working days, or when its owner changes.
```

### Example: `alert-format.md`

```markdown
# Alert format: waiting purchase requests

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Recipient

Purchasing Manager. The Finance Manager covers during leave.

## Alert layout

Title: "3 purchase requests are over 5 working days". Then one line each: request number, days waiting, person responsible.

## Quiet result

"Nothing to report. 14 open requests checked on Monday at 08:30."

## Source not readable

"Could not read the purchase records at 08:30. No result today. Please tell the IT Manager." Never report this as quiet.
```

### Example: `schedule-01-waiting-requests.md`

```markdown
# Schedule 01: waiting purchase requests

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Frequency

Every Monday at 08:30.

## Time zone

Asia/Kuala_Lumpur

## End date

2027-12-31, or when the Purchasing Manager pauses it.

## Must not

Approve, change a record, or email a supplier.

## First run

Once, by hand, with one request over the limit and one exactly on it. The Purchasing Manager checks the result before it repeats.
```

## Bad example

`thresholds.md`, written badly:

```markdown
# Limits

## Limits

Alert when requests are waiting too long or something looks unusual.
```

What is wrong:

- "Too long" and "unusual" have no number, so alerts will differ each week.
- Nothing says what happens exactly on the limit.
- With no repeat rule, people get the same alert every week and stop reading it.

## Tests

| Test | Pass when |
|---|---|
| Record over the limit | One alert with the right figures |
| Record exactly on the limit | Follows the written rule |
| Nothing over the limit | Says "nothing to report" with the number checked |
| Source cannot be read | Reports the failure, never quiet |
| Same breach next run | Follows the repeat rule |

## When it gets too big

Add one schedule file for each timing and keep one watch list. Group long lists into extra files, such as `watch-list-stock.md`. Split the Pod when alerts go to different owners or use restricted data.

The general rules are in [Pod types](pod-types.md), section 8.
