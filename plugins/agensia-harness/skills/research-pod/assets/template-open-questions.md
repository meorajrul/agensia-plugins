---
artifact: open-questions
project: <project-key>
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/evidence/open-questions.md. `OQ-###` blocks are parsed by `podkit index` / `podkit check`; the interview guide section is for the consultant.
     Block grammar: `## OQ-###: short title` then `- key: value` lines. The worked example is in an HTML comment: copy it, do not uncomment it. -->

# Open questions and next-interview guide

Gaps, weak claims, unanswered research questions and tensions become **OQ** items. They are ranked, assigned to the right role, and turned into the next interview guide. A question the material already answers is a confirmation, not a question.

## Fields

| Key | Required | Meaning |
|---|---|---|
| `question` | yes | One question, neutral wording |
| `rq` | yes | Research questions it serves |
| `coverage` | yes | `C1` … `C12` |
| `ask_role` | yes | Who can answer (sponsor, owner, performer, data owner, compliance) |
| `blocking` | yes | `true` if a gate or a must-level item cannot pass without it (R013 at D2 strict) |
| `impact` | yes | 1–3: what changes if the answer is wrong (3 = Pod shape, authority, scope) |
| `uncertainty` | yes | 1–3: how little we know (3 = nothing) |
| `status` | yes | `open` · `asked` · `answered` · `deferred` · `dropped` |
| `source` | no | Claim, tension or not-done row that raised it |
| `recommended` | no | Our suggested answer, offered as one option |
| `answer` | when answered | Verbatim or summary, with who answered and date |
| `resulting_claims` | when answered | `CLM-…` |
| `owner` / `due` | when deferred | Owner role and date |

Rank by impact × uncertainty. Items scoring 1 wait for the playback.

## Register

<!-- Worked example (copy and edit; do not uncomment):

## OQ-007: Who presses the final release button for refunds?
- question: Today, who gives the last approval before a refund is released?
- rq: [RQ-03]
- coverage: C10
- ask_role: Process owner
- blocking: true
- impact: 3
- uncertainty: 3
- status: open
- source: TEN-003
- recommended: Team lead, every refund (matches the procedure supplied)
-->

## Ranked view

| OQ | Question | Impact × uncertainty | Ask (role) | Blocking | Status |
|---|---|---|---|---|---|

## Next-interview guide

Prepared for: <role and date>. Duration: <minutes>. Open with the last-real-case probe; keep the 3–7 highest-ranked questions only.

```mermaid
flowchart LR
  A["Open: last real case"] --> B["Clarify"] --> C["Probe"] --> D["Structure"] --> E["Challenge"] --> F["Commitment check"] --> G["Mini-playback"]
```
*Figure 1 — Interview flow.*

| Q | OQ | Prompt (Socratic type) | Wording | Listen for |
|---|---|---|---|---|
| 1 | OQ-… | Clarify | "When you say 'approval', which approvals do you mean?" | Terms used loosely |
| 2 | OQ-… | Probe | "What would have to be true for that exception to clear in a day?" | Hidden conditions |
| 3 | OQ-… | Structure | "How does this relate to the exception queue you mentioned earlier?" | Links between claims |
| 4 | OQ-… | Challenge | "What would the finance controller say about that?" | Conflicting views |
| 5 | OQ-… | Commitment | "What evidence would change your mind about this?" | Strength of the position |
| 6 | OQ-… | Certainty follow-up | When someone says "always" or "never": "Tell me about the last time it was not so." | Exceptions |

Rules for the guide:
- One question at a time. Neutral wording: not leading, not compound, not solution-first.
- Each question lists the role that should answer it.
- After the interview, update the clarification trail in the research log and write new EV and CLM for the answers.
