---
artifact: decision-sop
decision_id: DS-<nnn>
title: "<decision in a few words>"
serves_outcome: <n>
pod: <Pod name>
version: "0.1"
status: draft
owner: <role accountable for the decision rules>
approved_by: <role, or not yet>
effective_from: <YYYY-MM-DD>
review_due: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

<!-- One file per recurring decision. This SOP defines the decision for every case; the decision review form records one case.
     Keep all 16 sections. Write "Not applicable, because …" when one does not fit, and TBD with an owner when a value is unknown.
     Never invent a weight, threshold, authority or expected result. Put no personal or case data in this file.
     Delete these comments before the file is uploaded or signed. -->

# Decision SOP — <title>

## 1. Front sheet

| Item | Answer |
|---|---|
| Decision question | <one question that ends in a choice> |
| Decides about | <the case, person, item or request> |
| Options | <A · B · C · decline or defer> |
| Always stops when | <the hard gates in a few words> |
| Who commits | <role> |
| Decide by | <deadline, and what happens if nobody decides> |
| Pod may | <prepare, calculate, explain> |
| Pod must never | <commit, act, or other prohibited step> |

## 2. Purpose, scope and trigger

- **Outcome wanted:** <what a good decision achieves>
- **Applies to:** <included cases>
- **Does not apply to:** <excluded cases, and where they go>
- **Opens when:** <event or request>
- **Decided elsewhere:** <related decisions this SOP does not make, and their owner>

## 3. Terms and sources of truth

| Term, rule or reference | Meaning, or where it is defined | Owner | Version |
|---|---|---|---|
| <term> | <one meaning> | <role> | <version> |

Link to a definition held elsewhere. Do not copy it here.

## 4. Options

Exactly one option is committed. Include a safe option for when nothing else qualifies.

| ID | Option | What happens | What it changes or closes | Time, cost or delay | Can it be undone? |
|---|---|---|---|---|---|
| A | | | | | |
| B | | | | | |
| Z | Decline, defer or refer | | | | |

## 5. Inputs

| ID | Input | Unit | Source system or document | Maximum age | If missing, stale or conflicting |
|---|---|---|---|---|---|
| IN-01 | | | | | Hold · ask <role> |

- **Time of assessment:** <the time from which age is measured>
- Record the source and time of every value. Never fill a gap with an estimate or an average.

## 6. Gates

Apply gates before any ranking. Always show a blocked option with its reason.

| ID | Type | Condition | Options affected | Evidence | What clears it, and who confirms |
|---|---|---|---|---|---|
| G-01 | Hard: blocks | | | | <the finding that clears it, not only "reviewed"> |
| G-02 | Soft: warns | | | | |

If every option is blocked, the result is <referral to role>. A hard gate cannot be overridden inside this decision.

## 7. Criteria and calculation

Write "None: rules only" when options are classified and not ranked.

| ID | Criterion | Unit | Better when | Scale: minimum to maximum | Weight |
|---|---|---|---|---|---|
| C-01 | | | lower / higher | | |

- **Formula:** <written so that a person can recalculate it by hand>
- **Calculated by:** <named tool or decision service, never the language model>
- **Overlap check:** <confirm that no two criteria measure the same thing>
- **Rounding:** <decimal places; compare unrounded values>
- **What the figures mean:** <observed, forecast or causal; confidence range; when they must not be used>

## 8. From result to one action

| Case | Action |
|---|---|
| Clear first place, within the reviewer's authority | Recommend it for commitment |
| First place needs higher authority | Refer to <role> |
| Gain is below the threshold P-<nn> | <default option> |
| Result is within the margin of uncertainty | <show both options, reviewer chooses> |
| Tie | <tie rule, or reviewer chooses> |
| Nothing qualifies | <safe option or referral> |

State the threshold test exactly, including what happens when the value equals the threshold.

**What would change the answer:** always show the nearest change in an input, weight or threshold that would put another option first.

## 9. Parameters

This table is the only place where a gate value, weight, scale or threshold is set. The decision model uses the same IDs and values.

| ID | Parameter | Value | Unit | Reason or evidence | Owner | Approved on | Status |
|---|---|---|---|---|---|---|---|
| P-01 | | | | | | | proposed / approved |

## 10. Authority

| Role | May run | May commit | Must agree | Cover when absent |
|---|---|---|---|---|
| | | <options and conditions> | | |

Check that every option has someone who can commit it, in every case section 8 can produce.

- **Choosing a different option:** <who may do this, the reason required, and who is told>
- **Reviewers disagree:** <who decides>
- **Pod harness level:** <HL0, HL1 or HL2>. Irreversible or legally, financially, clinically or personally consequential decisions never exceed HL2.

## 11. Procedure

One instruction per step. Steps 5 and 6 are done by a person.

1. Read the inputs and record their source and time.
2. Check that each input is present, current and consistent. Hold if one is not.
3. Apply the gates.
4. Calculate and rank the eligible options with the named tool. Prepare one recommendation and its trade-offs.
5. <Role> reviews the evidence and chooses, declines or asks for more information.
6. <Role> records the choice and reason.
7. Read back the saved decision and return it to the task that asked for it.

A decision does not perform the action. List any follow-on action with its own approval: <action · approver>.

## 12. Exceptions

| Situation | What to do | Who | Time limit |
|---|---|---|---|
| Required input missing or expired | | | |
| No reply before the deadline | <no reply is never approval> | | |
| Calculation or platform unavailable | <manual route> | | |
| Facts or rules change after the decision | Reopen, assess again, keep the earlier record | | |
| Reviewer declines every option | | | |

## 13. Decision record

Save for every case, using the decision review form:

- Case, revision, time of assessment, SOP version and parameter version
- Input values with source and time
- Gates triggered and options blocked, with reasons
- Calculation, ranking and identifiers of the model and result
- **System recommendation**
- **Human choice**, stored separately, with reason, name, role, authority and time
- Whether the choice differed from the recommendation
- Receipt, return to the originating task, and any reopening event

Retention and access: <period · who may see it>

## 14. Tests

Agree the expected results with the rule owner before the Pod is built.

| ID | Case | Inputs | Expected gates, ranking and action | Agreed by | Result |
|---|---|---|---|---|---|
| T-01 | Normal case | | | | not run |
| T-02 | Just below, equal to and just above each threshold | | | | not run |
| T-03 | Each hard gate: triggered, then cleared | | | | not run |
| T-04 | Input missing, stale or conflicting | | | | not run |
| T-05 | Tie | | | | not run |
| T-06 | Every option blocked | | | | not run |
| T-07 | Person without authority tries to commit | | | | not run |
| T-08 | Person chooses a different option | | | | not run |
| T-09 | No reply, or decline | | | | not run |
| T-10 | Facts change after the decision | | | | not run |

**Worked examples:** give two synthetic cases with full workings, one on each side of the main threshold.

**Trial on past cases:** compare the SOP with <n> earlier decisions before anyone relies on it. Explain every difference.

## 15. Monitoring

| Measure | Target | Review when | Owner |
|---|---|---|---|
| Expected result compared with what happened | | | |
| Choices that differ from the recommendation | | <unusually high, or always zero> | |
| Cases held or referred | | | |
| Time from trigger to decision | | | |

## 16. Control and open items

- **Who may change the rules:** <role>. A change needs a new version and a repeat of section 14.
- **Related documents:** <title and version>

| Version | Date | Change | Approved by |
|---|---|---|---|
| 0.1 | | First draft | |

| Open item | Why it matters | Who can answer | Due |
|---|---|---|---|
| | | | |
