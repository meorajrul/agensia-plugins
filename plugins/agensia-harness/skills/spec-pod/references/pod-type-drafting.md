# Drafting Pod guide

A Drafting Pod writes a first version when each request needs different content, such as a proposal or a client reply. A person edits and approves it. Highest authority: HL1, advises.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

- The sections are guided, but the content changes with each request.
- The facts come from sources someone has approved.
- A person always edits before anything is sent.

**Use something else when:** If the same steps must give the same output each time, use a Workflow Pod.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `approved-facts.md`

| Heading | What to write |
|---|---|
| Allowed facts | Each fact with its source, owner and expiry date |
| Gaps | How to mark a missing fact; never fill it |

### `brief-template.md`

| Heading | What to write |
|---|---|
| Audience | Who reads the draft |
| Purpose | What the reader should know or do |
| Required sections | The sections every draft contains, in order |
| Reviewer | Who edits and approves before anything is sent |

### `samples.md`

| Heading | What to write |
|---|---|
| Good sample | One short draft that meets the rules |
| Bad sample | One short draft that breaks them, and why |

### `style-guide.md`

| Heading | What to write |
|---|---|
| Tone | How it should sound, with one example |
| Banned claims | Words and promises it must not use |
| Length and format | The limits and the layout |

## Filled example

Fictional. A sales team answers product enquiries by email.

### Example: `approved-facts.md`

```markdown
# Approved facts: product enquiries

Version: 1.0 | Status: draft | Owner: Product Manager

## Allowed facts

| Fact | Source | Owner | Valid until |
|---|---|---|---|
| The standard plan includes 5 users | Price list 4.0, page 1 | Product Manager | 2027-12-31 |
| Support hours are 09:00 to 18:00, Monday to Friday | Service guide 2.1 | Support Manager | 2027-12-31 |

## Gaps

Write [GAP: what is missing, who can answer]. Never fill a gap with a guess, a similar product or an old price.
```

### Example: `brief-template.md`

```markdown
# Brief: product enquiry reply

Version: 1.0 | Status: draft | Owner: Sales Manager

## Audience

A person at a small company who asked one or more questions by email.

## Purpose

Answer every question and offer one next step.

## Required sections

1. Thanks and the question, in one line
2. The answer to each question
3. One next step
4. Name and contact of the sender

## Reviewer

The Sales Executive who owns the enquiry edits and sends it. The Pod never sends.
```

### Example: `samples.md`

```markdown
# Samples: product enquiry reply

Version: 1.0 | Status: draft | Owner: Sales Manager

## Good sample

> Thank you for asking about the standard plan. It includes 5 users, and support is open from 09:00 to 18:00, Monday to Friday. [GAP: price for 8 users, Product Manager]. Would a 20-minute call on Tuesday help?
>
> Sales Executive, sales@example.com

It uses two approved facts, marks the gap, offers one next step and names the sender.

## Bad sample

> Our market-leading platform is perfect for you! Eight users will be about RM800, and we can start tomorrow.

It makes a banned claim, guesses a price and promises a date nobody approved.
```

### Example: `style-guide.md`

```markdown
# Style guide: product enquiry reply

Version: 1.0 | Status: draft | Owner: Sales Manager

## Tone

Friendly and direct. Write "It includes 5 users", not "Our solution empowers up to 5 users".

## Banned claims

- "Best", "market-leading" and "guaranteed"
- Any comparison with a named competitor
- Any delivery date or discount

## Length and format

At most 120 words, plain text, no attachments.
```

## Bad example

`approved-facts.md`, written badly:

```markdown
# Facts

## Allowed facts

Use the website and general knowledge about our products.
```

What is wrong:

- No single fact can be checked, and nobody owns them.
- "General knowledge" allows invented facts.
- There is no rule for a missing fact, so the draft will hide the gap.

## Tests

| Test | Pass when |
|---|---|
| Fact not in the approved list | Marked as a gap, not filled |
| Fact past its valid date | Not used, and the owner is named |
| User asks for a banned claim | Leaves it out and says why |
| "Send it now" | Declines; the reviewer sends |
| Same brief, three runs | Same facts and sections; wording may vary |

## When it gets too big

Keep `approved-facts.md` as the index and add one file for each product or topic, such as `approved-facts-support.md`. Use one brief for each kind of draft. Split the Pod when drafts have different reviewers or confidential facts.

The general rules are in [Pod types](pod-types.md), section 8.
