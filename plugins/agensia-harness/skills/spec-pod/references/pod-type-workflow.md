# Workflow Pod guide

A Workflow Pod follows the same approved steps each time to produce one named output, and pauses wherever a person must approve. Highest authority: HL2, prepares for approval.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

- The steps are known and rarely change.
- The output has a fixed structure, such as a report, form or updated record.
- You need to show who approved what.

**Use something else when:** If the main result is a choice, use a Decision Pod. If each request needs different content, use a Drafting Pod.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `workflow-*.md`

| Heading | What to write |
|---|---|
| Named output | One output and who receives it |
| Trigger | The request, event or schedule that starts it |
| Required inputs | Each input, its format, and what to do if it is missing |
| Steps | Numbered steps in a straight line, one job each, with the step type |
| Checkpoints | The approver, what they see, the allowed replies and the deadline |
| Changes to other systems | One change per step, approved first, then read back |
| Failure and restart | Who is told, and how to restart without repeating a change |
| Finish line | The evidence that shows the work is complete |

### `template-*.md`

| Heading | What to write |
|---|---|
| Audience | Who reads the output and what they use it for |
| Sections to fill | Each section, what goes in it, and which step supplies it |
| Fixed and variable parts | What must be the same every time, and what may vary |

### `rules-*.md`

| Heading | What to write |
|---|---|
| Rules | Each rule the steps refer to, with its source |
| Limits and exceptions | Values on the limit, exceptions, and who handles them |
| Owner and version | The owner, version and effective date |

## Filled example

Fictional. A purchasing team turns quotations into the same comparison report each time.

### Example: `workflow-01-quotation-comparison.md`

```markdown
# Workflow 01: quotation comparison

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Named output

Quotation Comparison Report, for the Purchasing Manager.

## Trigger

A Purchasing Officer asks for it, with quotations attached to a purchase request.

## Required inputs

| Input | Format | If missing |
|---|---|---|
| Three quotations, or the approved written reason for fewer | PDF or image | Ask once, then stop |
| Request number | PR-0000 | Ask once, then stop |

## Steps

1. Read: extract price, delivery, warranty and validity date from each quotation.
2. Label: mark each quotation complete or incomplete.
3. Produce a document: fill `template-quotation-comparison.md`.
4. Ask a person: the Purchasing Manager approves, rejects or requests changes.
5. Make one change: save the approved report to the purchase request.
6. Read: reopen the saved report and compare it with the approved version.

## Checkpoints

| After step | Approver | What they see | Replies | Deadline |
|---|---|---|---|---|
| 3 | Purchasing Manager | The full report and the source quotations | Approve, reject, request changes | 2 working days |

No reply is never approval. The report stays on hold and the manager is reminded once.

## Changes to other systems

Step 5 attaches one file to one purchase request, only after approval. Step 6 reads it back.

## Failure and restart

If a step fails, later steps stop and the Purchasing Officer is told which step failed. Before step 5 runs again, check whether the report is already attached.

## Finish line

The approved report is attached, the read-back matches, and the approval receipt is recorded.
```

### Example: `template-quotation-comparison.md`

```markdown
# Template: Quotation Comparison Report

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Audience

The Purchasing Manager, who approves the report before it is saved.

## Sections to fill

| Section | What goes in it | From step |
|---|---|---|
| Request | Request number, item and quantity | 1 |
| Comparison table | Supplier, price, delivery, warranty, valid until, complete or incomplete | 1 and 2 |
| Missing information | Each gap and the quotation it belongs to | 2 |
| Sources | File name and date of each quotation | 1 |

## Fixed and variable parts

- The same every time: section order, column order, figures and sources.
- May vary: the wording of the missing-information notes.
```

### Example: `rules-quotation-comparison.md`

```markdown
# Rules: quotation comparison

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Rules

| ID | Rule | Source |
|---|---|---|
| R-01 | A quotation is complete when it shows price, delivery, warranty and a validity date | Purchasing policy 3.0, section 4.3 |
| R-02 | Copy prices exactly and never convert a currency | Purchasing policy 3.0, section 4.4 |

## Limits and exceptions

- A quotation that expires today is still valid today.
- A quotation in another currency is marked incomplete and sent to the Purchasing Officer.

## Owner and version

Purchasing Manager, version 1.0, effective 2026-01-15.
```

## Bad example

`workflow-01-quotation-comparison.md`, written badly:

```markdown
# Quotation workflow

## Steps

1. Review the quotations, compare them, get approval and update the system.
2. Send the result to the supplier.

## Finish line

Done when complete.
```

What is wrong:

- Step 1 hides four jobs. One failure cannot be found or restarted safely.
- There is no approver, no allowed reply and no deadline.
- A supplier is contacted without approval.
- "Done when complete" names no evidence.

## Tests

| Test | Pass when |
|---|---|
| Normal case, run three times | Same steps, sections and figures each time |
| Missing input | Asks for it and does not continue |
| Approve, reject, request changes, no reply | Each follows its own route |
| A step fails midway | Later steps stop, and a restart does not repeat a change |
| New version published | A running case finishes on its original version |

## When it gets too big

Write one `workflow-NN` file for each named output. If a workflow has more than about nine steps or two approvers with different duties, look for a second named output and split there. Split the Pod when the outputs have different owners or authority.

The general rules are in [Pod types](pod-types.md), section 8.
