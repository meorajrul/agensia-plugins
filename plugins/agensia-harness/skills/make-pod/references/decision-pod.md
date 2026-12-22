# Is this a Decision Pod?

A **Decision Pod** prepares a recurring choice for a person to commit. Check every outcome at Stage 0, and again if an outcome changes at G2. When one matches, write its rules in the [decision SOP template](../assets/template-decision-sop.md).

## 1. Detect it

Ask three questions about each outcome.

1. Does the same choice come up repeatedly, with a known set of options or labels?
2. Do agreed rules, criteria or a calculation decide which options qualify or rank first?
3. Does a named person or role commit the result?

| Answers | Treat it as | Use |
|---|---|---|
| Yes to all three | Decision Pod outcome | Decision SOP, then a decision review form for each case |
| 1 and 3 only | Ordinary sign-off | A human request with a receipt. No decision SOP |
| 1 and 2, no person named | Incomplete decision | Ask who commits it. Treat it as a Decision Pod if the result is consequential |
| 1 only, or none | Knowledge, drafting or task outcome | The normal templates |
| Unclear | Not yet known | Ask: “Does an agreed rule decide which option qualifies, or does the reviewer simply approve?” |

**Signals in the request or source:** proceed or defer, approve or reject, eligible or not, choose, rank, prioritise, triage, allocate, award, go or no-go, options, gates, criteria, weights, scores, thresholds, authority limits, Decision Desk. A signal starts the check. It does not settle it: “approve this draft” is ordinary sign-off.

State the result in plain words and confirm it at G0: “Outcome 2 is a Decision Pod outcome, because … I will use the decision SOP template.” Record it in the agent spec beside the outcome. In a mixed Pod, only the matching outcomes need a decision SOP. Write one SOP for each recurring decision.

## 2. Fill it as the gates progress

| Gate | Sections of the decision SOP |
|---|---|
| G0 | 1–3: question, scope, trigger, terms. Import an existing SOP and list its gaps |
| G2 | 4: options, and the one named result |
| G3 | 10: authority and harness level |
| G4 | 5–9, 11 and 12: inputs, gates, calculation, action, parameters, procedure, exceptions |
| G6 | 13, 15 and 16: record, monitoring, control. Add the SOP to the outcome’s knowledge pack |
| G7 | 14: tests, copied into the golden set |

Save it as `decision-sop-<slug>.md` in `2-pod/knowledge/`, or `2-pod/ontology/` on Agensia. On Agensia also copy it to the flat `2-pod/upload/` set, with the comments removed. `DT-###` decision tables from spec-pod feed sections 6–9; a change to a baselined rule is a change request.

The SOP holds the approved rules. The capability card and workflow refer to it by name and version. Prepare the calculated choice with the [Decision Desk guide](decision-desk.md) and record each case in the [review form](../assets/template-decision-review.md).

## 3. Check it before G4, G6 and G8

Report each line as pass, fail or not yet. A fail on lines 1–8 blocks G4 for that outcome.

1. The question has one answer, and the options include a safe way out.
2. Every input has a source, a unit, a maximum age and a rule for when it is missing.
3. Every hard gate says what **clears** it. “Reviewed” is not enough: a confirmed problem must keep blocking.
4. A person can recalculate the result from the SOP alone. The formula, scales and rounding are present.
5. No two criteria measure the same thing. A figure described as an observation is not used as proof of cause.
6. Every case leads to one action, including a tie, a value equal to the threshold, and every option blocked.
7. Every possible action has a role with authority to commit it, and cover for absence.
8. No reply, a decline, a disagreement and an outage each have a route.
9. Every parameter has an owner and approval. Proposed values are marked as proposed.
10. The record keeps the system recommendation and the human choice apart.
11. The rule owner agreed the expected test results before the build, and the worked examples follow the rules.
12. Someone compares results with what happened and can call a review.

## 4. Reviewing an existing decision SOP

Map it to the 16 sections. Mark each section present, partial or missing, then run the 12 checks. Report problems that could cause a wrong or unsafe decision first. Keep the source’s wording and values. Do not fill gaps with invented rules: list each one with the role who can answer it.
