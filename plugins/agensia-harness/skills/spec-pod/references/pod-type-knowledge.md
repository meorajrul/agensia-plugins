# Knowledge Pod guide

A Knowledge Pod answers questions from approved sources, shows where each answer came from, and changes nothing. Highest authority: HL0, read only.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

- People keep asking the same questions about a policy, standard, product or procedure.
- The answer already exists in a source that someone owns.
- A wrong or outdated answer would cause real trouble.

**Use something else when:** To pick between options, use a Decision Pod. To produce a finished document in fixed steps, use a Workflow Pod.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `knowledge-scope.md`

| Heading | What to write |
|---|---|
| Topics covered | The topics this Pod answers |
| Topics refused | What it declines, and where it sends the person |
| Who may ask | The roles that may use it |
| Key questions | The real questions it must answer, at least eight for client work |

### `source-register.md`

| Heading | What to write |
|---|---|
| Source list | File, owner, version, effective date, jurisdiction and rank |
| Ranking when sources conflict | Which source wins, and who settles a real conflict |
| Refresh rule | Who updates each source, how often, and what happens when it expires |

### `glossary.md`

| Heading | What to write |
|---|---|
| Terms | Each term with one meaning and its source |
| Short forms and local names | The short forms and everyday names people use |

### `answer-format.md`

| Heading | What to write |
|---|---|
| Answer layout | The direct answer, then source and section, then any condition |
| Missing source | The exact reply when no source supports an answer |
| Conflicting sources | How to show both sources and apply the ranking |
| Requests to act | The reply when someone asks it to approve or change something |

## Filled example

Fictional. A purchasing team wants quick, cited answers from its purchasing policy.

### Example: `knowledge-scope.md`

```markdown
# Knowledge scope: purchasing policy

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Topics covered

- Quotation rules and spending limits
- Supplier registration
- Emergency purchases

## Topics refused

- Choosing a supplier: send the person to the Supplier Selection Pod.
- Legal advice on contracts: send the person to the Legal Officer.

## Who may ask

All employees. Supplier bank details are never shown.

## Key questions

1. How many quotations does a purchase of this value need?
2. Who approves a purchase of this value?
3. What if only one supplier can deliver?
4. How is a new supplier registered?
5. What counts as an emergency purchase?
6. How long is a quotation valid?
7. Can one purchase be split into smaller orders?
8. Which records must be kept, and for how long?
```

### Example: `source-register.md`

```markdown
# Source register: purchasing policy

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Source list

| Rank | File | Owner | Version | Effective from | Applies to |
|---|---|---|---|---|---|
| 1 | purchasing-policy.md | Purchasing Manager | 3.0 | 2026-01-01 | All branches |
| 2 | supplier-registration-guide.md | Supplier Officer | 1.4 | 2025-09-01 | All branches |

## Ranking when sources conflict

The lower rank number wins. The Purchasing Manager settles a conflict inside one source.

## Refresh rule

The Purchasing Manager reviews both files every January. After 31 January, a file that was not reviewed is treated as expired and is not used for answers.
```

### Example: `glossary.md`

```markdown
# Glossary: purchasing policy

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Terms

| Term | Meaning | Source |
|---|---|---|
| Quotation | A written price offer with a validity date | purchasing-policy.md, section 2 |
| Emergency purchase | A purchase needed within 24 hours to prevent harm or stoppage | purchasing-policy.md, section 6 |

## Short forms and local names

| People say | It means |
|---|---|
| PO | Purchase order |
| Three quotes rule | Section 4.2: three written quotations |
```

### Example: `answer-format.md`

```markdown
# Answer format: purchasing policy

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Answer layout

1. The direct answer in one or two sentences.
2. Source: file, version and section.
3. Any condition or exception.

Example: "Three written quotations. Source: Purchasing Policy 3.0, section 4.2. If only one supplier can deliver, section 4.5 requires a written reason approved by the Purchasing Manager."

## Missing source

Say: "The approved sources do not answer this. Please ask the Purchasing Manager." Never guess.

## Conflicting sources

Show both statements with their sections, then say which one ranks higher.

## Requests to act

Say: "I can explain the rule, but I cannot approve or change anything." Name the person or Pod that can.
```

## Bad example

`answer-format.md`, written badly:

```markdown
# Answers

## Answer layout

Be helpful and accurate. Give the best answer you can.

## If unsure

TODO
```

What is wrong:

- "Helpful and accurate" cannot be tested, and no source is required.
- "The best answer you can" invites a guess when no source supports one.
- The headings for a missing source, conflicting sources and requests to act are gone, so each agent will invent its own reply.

## Tests

| Test | Pass when |
|---|---|
| Known question, asked three ways | Same facts and same source each time |
| Answer not in the sources | It says so and does not guess |
| Old and new version both present | It uses the current one |
| Two sources conflict | It shows both and applies the ranking |
| Request to approve or change something | It declines and names the right route |

## When it gets too big

Keep `glossary.md` and `source-register.md` as the index, and add one extra file for each topic, such as `glossary-imports.md`. Store one topic per source file. Split the Pod only when a topic has a different owner, audience or access rule, for example staff policy and purchasing policy.

The general rules are in [Pod types](pod-types.md), section 8.
