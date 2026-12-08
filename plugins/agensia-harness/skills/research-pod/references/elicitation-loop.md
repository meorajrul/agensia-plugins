# Elicitation loop — forcing the right questions

Use at Stage 0–1 and before every playback. This loop exists because language models tend to answer instead of asking, and ask even less once documents are in context. The loop makes asking a required step with a record.

Related references: `transcript-processing.md` (turning an interview into evidence), `evidence-and-verification.md` (IDs, tags, commitment), `research-orchestration.md` (the three input streams).

## Contents

- 1. Ingest before asking
- 2. Rank the gaps
- 3. Write the question
- 4. Lint the question
- 5. Run rounds
- 6. Probes that surface the real job
- 7. Socratic prompts for the next interview
- 8. Records and statuses
- 9. Simulated stakeholders
- 10. Mini-playback and final playback

## 1. Ingest before asking

Read every supplied source and relevant workspace record. Register each as `SRC-*`, extract the facts as `EV-###` and candidate `CLM-###` (tag, status and commitment as in `evidence-and-verification.md`). Pre-fill the coverage grid. Turn every fact you found into a confirmation, not a question:

> "Your procedure v3 says invoices above the stated limit need senior sign-off. Is that still current?" — not "What is your approval threshold?"

## 2. Rank the gaps

Score each open coverage item or claim:

| Score | Impact (if wrong) | Uncertainty |
|---|---|---|
| 3 | Changes Pod shape, authority, scope or price | Nothing known |
| 2 | Changes a requirement or an output | Conflicting or second-hand |
| 1 | Changes wording or detail | Likely but unconfirmed |

Ask in order of impact × uncertainty. Items scoring 1 can wait for the playback. Record each gap as an `OQ-###` (impact, uncertainty, role to ask, `blocking` true or false) in `evidence/open-questions.md`. A blocking question is one a gate or a must-level item cannot pass without.

## 3. Write the question

Each question has: the coverage item it serves, who must answer (role), the question, a **recommended answer** with 2–4 options where the space is known, and why it matters. Example:

```
OQ-007 · C10 Authority · Ask: process owner
Today, who presses the final button to release a refund?
  a) Team lead, every refund (recommended — matches the procedure you shared)
  b) Any agent under the stated limit; team lead above
  c) Finance, after a daily batch review
Why: this sets the highest level of authority the Pod may ever hold.
```

Open questions are right for process walk-throughs ("tell me about the last time…"). Multiple choice with a recommendation is right for decisions and thresholds.

## 4. Lint the question

Reject and rewrite a question that is:

- **Leading** — "You'd want this automated, right?"
- **Compound** — two asks in one sentence; split it.
- **Solution-first** — names a design before the problem is confirmed.
- **Wrong-role** — asks a performer for authority, or a sponsor for procedure.
- **Already answered** — the material holds it; turn it into a confirmation.
- **Jargon** — uses Pod, capability, knowledge pack or harness level (or platform terms such as Talent and ontology) with a client who does not use those words.
- **An answer in disguise** — "Don't you think the real issue is the approval step?"

## 5. Run rounds

- **Live session:** one question at a time; update the registers after each answer.
- **Asynchronous:** a round of 3–7 ranked questions, each self-contained, sent with the client's permission. Do not exceed seven; a long list gets partial answers.
- Stop a round early when an answer changes the ranking.
- Plan the next round from the updated ranking, not the original list.
- Log each round in `research-log.md` (type `ingest` for the record, `extract` once evidence is written).

## 6. Probes that surface the real job

| Probe | Question pattern | Feeds |
|---|---|---|
| Last real case | "Walk me through the last time this happened, start to finish." | C6 |
| Trigger | "What happened that made this a priority now?" | C1 |
| Push and anxiety (jobs to be done) | "What is painful about today? What worries you about changing it?" | C2, C10 |
| Workaround | "What do people do today when the system can't help?" | C6, C12 |
| Outcome first (opportunity tree) | "If this worked perfectly, what number would move, and by how much?" | C3, C11 |
| Done | "Show me a good example of the output. What makes a bad one bad?" | C9, C11 |
| Never | "What must this never do, even if asked?" | C10 |
| Unchanged | "What must keep working exactly as it does today?" | C12 |
| Rules written down | "Where is that rule written? Who last changed it?" | C7, C8 and the harnessability audit |
| When it goes wrong | "Tell me about a time this went wrong. What did it cost?" | Failure modes (FM) |

## 7. Socratic prompts for the next interview

Use these to design the next interview guide (see `assets/template-open-questions.md`) and to run workshops. They are for questioning the client's reasoning, not the default way this skill talks to the consultant.

| Type | Purpose | Example |
|---|---|---|
| Clarify | Pin down a loose term | "When you say 'approval', which approvals do you mean?" |
| Probe | Surface hidden conditions | "What would have to be true for this to clear in a day?" |
| Structure | Connect claims | "How does this relate to the exception queue you mentioned?" |
| Challenge | Test against another view | "What would the finance controller say?" |
| Commitment | Measure strength | "What evidence would change your mind about this?" |
| Certainty follow-up | Find the exception behind "always" or "never" | "Tell me about the last time it was not so." |

## 8. Records and statuses

**Where answers go.** The answer is written to the `OQ-###` block (`answer`, who answered by role, date, `resulting_claims`); the client's own words become `EV-###` (≤25 words plus locator) under the interview's `SRC-UR-###` or `SRC-MTG-###`; the finding becomes or updates a `CLM-###`. Add one line to the research log. Keep the question text and the answer verbatim or summarised faithfully.

**Coverage status per item:** `Clear` (confirmed, no gap) · `Partial` · `Missing` · `Deferred` (owner agreed to resolve later; must have an owner and date) · `Absent-recorded` (does not exist; reason recorded, for example "no baseline: volumes never measured").

**Claim status:** `confirmed` · `unconfirmed` · `contradicted` (two sources disagree; open a `TEN-###` and ask) · `outstanding` · `superseded`.

**Commitment:** copy the strength of the client's own words (mentioned, wish, need, requirement, mandated). Do not raise it without an authorising event.

## 9. Simulated stakeholders

A simulated user, approver or compliance reviewer can stress-test the brief and expose missing questions. Label all output `SIM`. A `SIM` item may only become a new `OQ-###`; it never fills a coverage item, a KPI, a rule or an approval.

## 10. Mini-playback and final playback

After each round, read back the changed items in plain sentences and ask "correct, change, or don't know?". The final playback (Stage 5) uses the client template: conclusion first, client vocabulary, one confirm-or-correct line per item with its ID, a reply date, and the statement "for validation, not commitment". Record each reply in `playback/validation-log.md` with an evidence reference (email, minutes, signed copy). A non-reply is `outstanding`, never `confirmed`.
