# Elicitation loop — forcing the right questions

Use at Stage 0–1 and before every playback. This loop exists because language models tend to answer instead of asking, and ask even less once documents are in context. The loop makes asking a required step with a record.

## Contents

- 1. Ingest before asking
- 2. Rank the gaps
- 3. Write the question
- 4. Lint the question
- 5. Run rounds
- 6. Probes that surface the real job
- 7. Logs and statuses
- 8. Simulated stakeholders
- 9. Mini-playback and final playback

## 1. Ingest before asking

Read every supplied source and relevant workspace record. For each fact, add a claim to the register with source, tag and status. Pre-fill the coverage grid. Turn every fact you found into a confirmation, not a question:

> "Your SOP v3 says invoices above RM50k need CFO sign-off. Is that still current?" — not "What is your approval threshold?"

## 2. Rank the gaps

Score each open coverage item or claim:

| Score | Impact (if wrong) | Uncertainty |
|---|---|---|
| 3 | Changes Pod shape, authority, scope or price | Nothing known |
| 2 | Changes a requirement or an output | Conflicting or second-hand |
| 1 | Changes wording or detail | Likely but unconfirmed |

Ask in order of impact × uncertainty. Items scoring 1 can wait for the playback.

## 3. Write the question

Each question has: the coverage item it serves, who must answer (role), the question, a **recommended answer** with 2–4 options where the space is known, and why it matters. Example:

```
Q-07 · C10 Authority · Ask: process owner
Today, who presses the final button to release a refund?
  a) Team lead, every refund (recommended — matches the SOP you shared)
  b) Any agent under RM200; team lead above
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
- **Jargon** — uses Pod, Talent, ontology or harness level with a client who does not use those words.

## 5. Run rounds

- **Live session:** one question at a time; update the register after each answer.
- **Asynchronous:** a round of 3–7 ranked questions, each self-contained, sent with the client’s permission. Do not exceed seven; a long list gets partial answers.
- Stop a round early when an answer changes the ranking.
- Plan the next round from the updated ranking, not the original list.

## 6. Probes that surface the real job

| Probe | Question pattern | Feeds |
|---|---|---|
| Last real case | "Walk me through the last time this happened, start to finish." | C6 |
| Trigger | "What happened that made this a priority now?" | C1 |
| Push and anxiety (JTBD) | "What is painful about today? What worries you about changing it?" | C2, C10 |
| Workaround | "What do people do today when the system can’t help?" | C6, C12 |
| Outcome first (opportunity tree) | "If this worked perfectly, what number would move, and by how much?" | C3, C11 |
| Done | "Show me a good example of the output. What makes a bad one bad?" | C9, C11 |
| Never | "What must this never do, even if asked?" | C10 |
| Unchanged | "What must keep working exactly as it does today?" | C12 |

## 7. Logs and statuses

**Clarification log** (append-only): `Q-ID | date | coverage item | question | answer (verbatim or summary) | who answered (role) | tag | resulting claim IDs`.

**Coverage status per item:** `Clear` (confirmed, no gap) · `Partial` · `Missing` · `Deferred` (owner agreed to resolve later; must have an owner and date) · `Absent-recorded` (does not exist; reason recorded, e.g. "no baseline — volumes never measured").

**Claim status:** `Confirmed` · `Unconfirmed` · `Contradicted` (two sources disagree; list both and ask) · `Outstanding`.

## 8. Simulated stakeholders

A simulated user, approver or compliance reviewer can stress-test the brief and expose missing questions. Label all output `SIM`. A `SIM` item may only become a new question; it never fills a coverage item, a KPI, a rule or an approval.

## 9. Mini-playback and final playback

After each round, read back the changed items in plain sentences and ask "correct, change, or don’t know?". The final playback (Stage 5) uses the client template: conclusion first, client vocabulary, one confirm-or-correct line per item, a reply date, and the statement "for validation, not commitment". Record each reply with an evidence reference (email, minutes, signed copy). A non-reply is `Outstanding`, never `Confirmed`.
