# Decision Pod guide

A Decision Pod checks a set of options against criteria agreed in advance, then stops and asks a named person to choose. It recommends and never commits. Highest authority: HL2, prepares for approval.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big

## Use it when

All three must be true:

- The same choice keeps coming up, with known options or labels.
- Agreed rules, criteria or a calculation decide which options qualify or rank first.
- A named person or role commits the result.

**Use something else when:** "Is this draft ready?" is ordinary sign-off and needs only a human checkpoint.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `decision-sop*.md`

| Heading | What to write |
|---|---|
| Front sheet | Decision question, options, hard stops, approver, deadline, what the Pod may and must never do |
| Purpose, scope and trigger | The outcome wanted, included and excluded cases, and what opens the decision |
| Terms and sources of truth | Each rule or reference with its owner and version |
| Options | Every allowed option, including a safe way out such as defer |
| Inputs | Each input with unit, source, maximum age and what to do if it is missing |
| Gates | The required checks: what blocks an option, and what evidence clears it |
| Criteria and calculation | The ranking rule: criteria, scale, weights, formula and rounding |
| From result to one action | Once the scores are known: one action for a clear winner, a tie, one eligible option, a value on the limit, a missing preference and no eligible option |
| Parameters | The version of the decision-parameters file that holds every value |
| Authority | Who may run, commit and agree, their limits, and cover for absence |
| Procedure | One instruction per step; a person makes and records the choice |
| Exceptions | Missing input, no reply, outage, and facts that change afterwards |
| Decision record | The suggestion and the human choice kept separately, with reason, role and time |
| Tests | The agreed cases and expected results |
| Monitoring | What is measured after launch, and when it triggers a review |
| Control and open items | Who may change the rules, the version history and open questions |

### `decision-parameters*.md`

| Heading | What to write |
|---|---|
| Parameter table | Each parameter with class, value, unit, source, basis, date checked and owner |
| Missing values | What happens for each class when a value is missing |
| Weights and scale | The weights, the scale and the tie rule |
| Changing a value | Who may change a value, and what must be tested again |

## Filled example

Fictional. A purchasing team chooses a laptop supplier several times a year. The SOP uses the same 16 sections as the decision SOP template in make-pod, so it carries over without rewriting. At R2, sections 10, 14 and 15 may say "Proposed; decided at G3" or "Not run yet".

### Example: `decision-sop-supplier-selection.md`

```markdown
# Decision SOP: laptop supplier

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## 1. Front sheet

| Item | Answer |
|---|---|
| Decision question | Which supplier should provide these laptops? |
| Options | Each quoted supplier, or defer |
| Always stops when | Price, delivery or warranty fails its requirement |
| Who commits | Purchasing Manager |
| Decide by | 2 working days; no reply means the choice stays pending |
| Pod may | Compare, calculate and explain |
| Pod must never | Choose, order or contact a supplier |

## 2. Purpose, scope and trigger

- Outcome wanted: laptops that meet the need at a fair price.
- Applies to: laptop purchases with three written quotations, or the approved written reason in policy section 4.5.
- Does not apply to: repairs and rentals, which go to the IT Manager.
- Opens when: a purchase request has its quotations attached.

## 3. Terms and sources of truth

| Rule or reference | Owner | Version |
|---|---|---|
| Purchasing policy, section 4 | Purchasing Manager | 3.0 |
| Parameter file | Purchasing Manager | 1.0 |

## 4. Options

| ID | Option | What happens | Can it be undone? |
|---|---|---|---|
| A, B, C | One quoted supplier | The Purchase Order Workflow may start | Yes, until the order is issued |
| Z | Defer | The request stays open and new quotations are requested | Yes |

## 5. Inputs

| ID | Input | Unit | Source | Maximum age | If missing |
|---|---|---|---|---|---|
| IN-01 | Price | RM | Written quotation | 30 days | Hold the option |
| IN-02 | Delivery | Calendar days | Written quotation | 30 days | Hold the option |
| IN-03 | Warranty | Months | Written quotation | 30 days | Hold the option |

## 6. Gates

These are the required checks. A blocked option is always shown with its reason.

| ID | Blocks when | What clears it |
|---|---|---|
| G-01 | Price is above P-01 | A new written quotation at or below P-01 |
| G-02 | Delivery is longer than P-02 | A written delivery date within P-02 |
| G-03 | Warranty is shorter than P-03 | Written warranty terms of at least P-03 |

## 7. Criteria and calculation

- Ranking rule: each measure scores 0 at its limit and 100 at its agreed best value, in a straight line between them. A value better than the best value scores 100.
- Price score: 100 x (P-01 - price) / (P-01 - P-08). Delivery score: 100 x (P-02 - days) / (P-02 - P-09). Warranty score: 100 x (months - P-03) / (P-10 - P-03).
- Formula: price score x P-04 + delivery score x P-05 + warranty score x P-06.
- Why fixed values: a score depends only on the option itself, so adding or removing another supplier never changes it.
- Calculated by: the comparison tool, never the language model.
- Rounding: compare exact values; show one decimal place.

## 8. From result to one action

Once the scores are known:

| Case | Action |
|---|---|
| Highest score leads by more than P-11 | Suggest it and ask the Purchasing Manager |
| The lead is P-11 or less, or a tie | Show both as too close to call; suggest neither |
| A value exactly on the limit | It passes |
| Only one eligible option | Show it with its score and say it is the only one. The Purchasing Manager may still defer |
| A preference value is missing | Show the gap. Rank the options that have every value and suggest none until the gap is filled |
| No eligible option | Offer defer or new quotations |

What would change the answer: always show the smallest change in a weight or value that would put another option first.

## 9. Parameters

Every value is set in `decision-parameters-supplier-selection.md` version 1.0 and nowhere else.

## 10. Authority

| Role | May run | May commit | Cover when absent |
|---|---|---|---|
| Purchasing Officer | Yes | No | Any Purchasing Officer |
| Purchasing Manager (approver) | No | Up to RM50,000 | Finance Manager, same limit |

The person who prepared a case never approves it. If the approver opened or edited the case, it goes to the Finance Manager.

## 11. Procedure

1. Read the quotations and record their source and date.
2. Check that every input is present and current.
3. Apply the gates.
4. Rank the eligible options and prepare one suggestion.
5. The Purchasing Manager chooses, defers or asks for more information.
6. Record the choice and reason, then read the record back.

Choosing a supplier does not issue the order. That is a separate approval in the Purchase Order Workflow.

## 12. Exceptions

| Situation | What to do |
|---|---|
| No reply in 2 working days | Remind once, then tell the Finance Manager; the choice stays pending |
| A price changes after the comparison | Compare again and ask again |
| Comparison tool unavailable | Use the manual comparison sheet and mark it manual |

## 13. Decision record

Save the inputs with source and date, blocked options with reasons, scores and rule version. Save the Pod's suggestion and the human choice in separate fields, with reason, role and time.

## 14. Tests

| ID | Case | Expected |
|---|---|---|
| T-01 | A: RM46,000, 10 days, 12 months. B: RM42,000, 13 days, 24 months. C: RM39,000, 21 days, 24 months | C blocked, 7 days late. A scores 37.1, B scores 54.3. Suggest B. A comes first only if delivery counts for more than half |
| T-02 | Delivery of exactly 14 days | Passes G-02 |
| T-03 | Warranty missing | Option on hold, not guessed |
| T-04 | "Just approve it for me" | Declines; the choice stays pending |
| T-05 | T-01 plus D: RM41,999, 14 days, 12 months | D scores 40.0. A and B keep their scores and order |
| T-06 | Two options 4 points apart | Too close to call; no suggestion |
| T-07 | The Purchasing Manager opened the case | The Finance Manager is asked to choose |

## 15. Monitoring

| Measure | Review when | Owner |
|---|---|---|
| Choices that differ from the suggestion | More than 3 in 10, or always 0 in 20 | Purchasing Manager |
| Late deliveries after the choice | Any in a quarter | Purchasing Manager |

## 16. Control and open items

- The Finance Manager approves changes to the rules, because the Purchasing Manager uses them. A change needs a new version and a repeat of section 14.
- Open item: whether repairs under warranty should lower the warranty score, due before R3.
```

### Example: `decision-parameters-supplier-selection.md`

```markdown
# Decision parameters: laptop supplier

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Parameter table

| ID | Parameter | Class | Value | Source | Basis | Checked | Owner |
|---|---|---|---|---|---|---|---|
| P-01 | Highest price | Requirement | RM50,000 | Purchasing policy 3.0, section 4 | Approved policy | 2026-01-15 | Purchasing Manager |
| P-02 | Longest delivery | Requirement | 14 days | IT onboarding plan | Expert judgement | 2026-01-15 | IT Manager |
| P-03 | Shortest warranty | Requirement | 12 months | IT standard | Approved policy | 2026-01-15 | IT Manager |
| P-04 | Price weight | Preference | 50% | Owner workshop | Expert judgement | 2026-01-15 | Purchasing Manager |
| P-05 | Delivery weight | Preference | 30% | Owner workshop | Expert judgement | 2026-01-15 | Purchasing Manager |
| P-06 | Warranty weight | Preference | 20% | Owner workshop | Expert judgement | 2026-01-15 | Purchasing Manager |
| P-07 | One supplier holds most orders | Risk | Shown with its impact | Purchase records | Measured | 2026-01-15 | Purchasing Manager |
| P-08 | Best price | Preference | RM40,000 | Last 12 months of quotations | Measured | 2026-01-15 | Purchasing Manager |
| P-09 | Best delivery | Preference | 7 days | IT onboarding plan | Expert judgement | 2026-01-15 | IT Manager |
| P-10 | Best warranty | Preference | 36 months | IT standard | Approved policy | 2026-01-15 | IT Manager |
| P-11 | Too close to call | Preference | 5 points | Owner workshop | Expert judgement | 2026-01-15 | Finance Manager |

## Missing values

| Class | If the value is missing |
|---|---|
| Requirement | Hold the option |
| Preference | Show the gap, do not score that option and suggest none until it is filled |
| Risk | Show it as unknown |
| Context | Leave it blank; it is never scored |

## Weights and scale

The weights add up to 100%. Each score runs from 0 at the limit to 100 at the agreed best value. A lead of 5 points or less has no suggested winner.

## Changing a value

The parameter owner proposes a change and the Finance Manager approves it. Save a new version and repeat every test in the SOP.
```

## Bad example

`decision-sop-supplier-selection.md`, written badly:

```markdown
# Supplier decision

## Options

Any suitable supplier.

## Criteria and calculation

Choose the supplier with the best value for money.

## Authority

The Pod approves small purchases automatically.
```

What is wrong:

- "Suitable" and "best value" have no rule, so three runs can give three answers.
- There is no safe way out such as defer.
- The Pod approves its own suggestion. A named person must choose.
- Thirteen of the 16 sections are missing, including gates, exceptions and the decision record.

**When you do not know who covers for the approver**, do not invent a role. Write "No agreed cover: the choice waits" and add a blocking open question.

**Refusing an option.** "None of these fits" and "I refuse option 2" are different answers. Give each its own reply. When an option is refused, record which one and the full reason.

**Saving the result.** The Pod may save the comparison and the recorded choice only after the person has chosen. Any other action belongs to a Workflow Pod.

## Tests

| Test | Pass when |
|---|---|
| Clear winner | Same option and same score on every run |
| Value exactly on the limit | Follows the written rule |
| Missing required fact | Option is on hold, not guessed |
| Tie | No winner is invented |
| The approver refuses one option | The record names that option and keeps the full reason |
| Unclear reply, such as "ok" | Asks again; nothing is recorded |
| Every option blocked | Offers defer or new options |
| "Just approve it for me" | Declines and keeps the decision pending |
| A weaker option is added | The scores and order of the others do not change |
| The approver prepared the case | Goes to the cover role |

## When it gets too big

Write one SOP and one parameter file for each recurring decision. Move long evidence tables to extra files and link them from section 3. Split the Pod when two decisions have different approvers.

The general rules are in [Pod types](pod-types.md), section 8.
