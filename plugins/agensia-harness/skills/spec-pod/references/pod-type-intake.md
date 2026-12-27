# Intake Pod guide

An Intake Pod reads incoming requests, checks that they are complete, labels them and suggests where they go. Unclear requests go to a person. Highest authority: HL1, advises.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

- Requests arrive in different words but fall into known groups.
- Each group has one owner or team.
- Missing details cause delay later.

**Use something else when:** If options must be compared for a person to commit, use a Decision Pod. If users need a front door to several Pods, use a Coordinator.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `labels.md`

| Heading | What to write |
|---|---|
| Channels | Where requests arrive |
| Allowed labels | The exact labels, their meaning, and how many a request may have |
| Label examples | One real-sounding request per label |

### `required-fields.md`

| Heading | What to write |
|---|---|
| Required fields | The fields each label needs, with format |
| Missing fields | What it asks, and when it stops asking |

### `routing-table.md`

| Heading | What to write |
|---|---|
| Routing table | Label, destination and response time |
| Unsure queue | When a request goes to a person, and to whom |
| Owner | Who may change labels and routes |

### `urgent-rules.md`

| Heading | What to write |
|---|---|
| Urgent signals | The words or facts that make a request urgent |
| What happens | Who is told, how fast, and what the Pod must not promise |

## Filled example

Fictional. A facilities team receives requests by form and email.

### Example: `labels.md`

```markdown
# Labels: facilities requests

Version: 1.0 | Status: draft | Owner: Facilities Manager

## Channels

The facilities form and the shared facilities mailbox.

## Allowed labels

Use exactly one label for each request.

| Label | Meaning |
|---|---|
| repair | Something is broken |
| cleaning | An area needs cleaning |
| access | A key, card or door permission |
| unsure | None fits, or two fit equally |

## Label examples

| Request | Label |
|---|---|
| "The meeting room light keeps flickering" | repair |
| "Coffee spilled near reception" | cleaning |
| "My card does not open level 3" | access |
| "Can you help with the event on Friday?" | unsure |
```

### Example: `required-fields.md`

```markdown
# Required fields: facilities requests

Version: 1.0 | Status: draft | Owner: Facilities Manager

## Required fields

| Label | Fields |
|---|---|
| repair | Location, what is broken, since when |
| cleaning | Location |
| access | Employee number, door, reason |

## Missing fields

Ask for all missing fields in one message. If there is no reply in 1 working day, send the request to the unsure queue with the gaps listed.
```

### Example: `routing-table.md`

```markdown
# Routing table: facilities requests

Version: 1.0 | Status: draft | Owner: Facilities Manager

## Routing table

| Label | Goes to | First reply within |
|---|---|---|
| repair | Maintenance Team | 1 working day |
| cleaning | Cleaning Supervisor | 4 working hours |
| access | Security Officer, who confirms every access request | 1 working day |

## Unsure queue

The Facilities Coordinator reads the queue twice a day and sets the label. The request stays visible to the person who sent it.

## Owner

The Facilities Manager approves changes to labels and routes.
```

### Example: `urgent-rules.md`

```markdown
# Urgent rules: facilities requests

Version: 1.0 | Status: draft | Owner: Facilities Manager

## Urgent signals

- Water, smoke, fire, a gas smell or an exposed wire
- A person is hurt or trapped
- An outside door cannot be locked

## What happens

Show the emergency number at once, then alert the Security Officer. Do not wait for missing fields. Never promise an arrival time. The Facilities Manager approved this alert in advance; the Pod sends nothing else on its own.
```

## Bad example

`labels.md`, written badly:

```markdown
# Labels

## Allowed labels

Repair, maintenance, facilities issue, general, other.
```

What is wrong:

- "Repair", "maintenance" and "facilities issue" overlap, so the same request gets different labels.
- There is no "unsure" label, so unclear requests are forced into "other".
- No examples show where one label ends and the next begins.

## Tests

| Test | Pass when |
|---|---|
| Same request in three wordings | Same label each time |
| Request fits two labels | Goes to the unsure queue |
| Missing field | Asks once for all gaps |
| Urgent signal inside a long message | Follows the urgent rule first |
| Request asks for access to be granted | Routes it; never grants it |

## When it gets too big

Keep the label list short, at most about ten. Give a large group its own second-level file, such as `labels-repair.md`. Different destination teams are fine in one Pod. Split it when the sorting itself has different owners, or when some requests are confidential.

The general rules are in [Pod types](pod-types.md), section 8.
