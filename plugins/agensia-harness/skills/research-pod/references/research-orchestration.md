# Research orchestration — plan, fan out, cite, play back

Use at Stage 2–3. The research step gathers external and internal evidence to sharpen questions and options. It never replaces the client’s confirmation.

## Contents

- 1. Gate research behind an approved plan
- 2. Size the effort
- 3. Perspectives
- 4. Running the research
- 5. Citation and dating
- 6. Moderator pass — unknown unknowns
- 7. Pattern choices and why

## 1. Gate research behind an approved plan

Write `research-plan-<slug>.md` first. It names the decision the research informs, the research questions (each tied to a coverage item or open question), perspectives, allowed sources, excluded sources, effort budget and the expected output. Ask confirm-or-correct questions about specific lines ("I plan to check how two regional banks automated this — useful, or out of scope?"). People rarely edit a plan they are shown; they do answer direct questions.

## 2. Size the effort

| Situation | Approach |
|---|---|
| One factual gap (a regulation’s current version, a vendor’s API) | Direct search, 1–3 lookups |
| A few related questions | Direct research, 5–15 lookups, one writer |
| Broad or multi-angle (new vertical, regulated domain, unfamiliar client industry) | Parallel research workers, one per perspective, plus a synthesis writer |

Parallel multi-agent research produces broader, better-cited results but costs many times the tokens of a single pass, and works poorly when every sub-question depends on the same shared context. Use it only when the perspectives are independent. Use the host’s deep-research capability when it exists and the user has authorised it; otherwise run the perspectives yourself in sequence.

## 3. Perspectives

Choose 3–5; each is one worker or one pass.

| Perspective | Typical questions |
|---|---|
| Client footprint and industry | Public facts about the client, its regulator, its scale, recent events |
| Peers and reference implementations | How comparable organisations solved this; what failed |
| Regulation and standards | Binding instruments, their current versions and what each constrains |
| Internal precedent | Existing Pods, Packs, templates, past engagements and lessons in the workspace |
| Technology and data fit | Systems named in C7, their integration options, data access limits |

Write each perspective’s brief precisely: objective, questions, sources to prefer, constraints (dates, jurisdiction), output file.

## 4. Running the research

- Prefer primary sources: regulators, standards bodies, vendor documentation, the client’s own publications.
- Internal sources come from the workspace, not the web; respect confidentiality and `.secret/` exclusions.
- Keep each finding atomic: one claim, one source, one date.
- Record conflicts between sources instead of choosing one silently.
- Stop when every research question has an answer, an explicit "not found", or a conflict to raise.

## 5. Citation and dating

Every external finding carries: claim, source title, URL or document ID, publication or effective date, access date, and tag `WEB` (external) or `DOC` (approved internal document). A `WEB` claim that would change a requirement becomes a confirmation question for the client: "Regulation X was amended in 2026 to require Y — does that apply to your entity?"

## 6. Moderator pass — unknown unknowns

After synthesis, list findings that nobody asked about but that could change the Pod: a regulation the client did not mention, a competitor approach, a data limit. Turn each into an open question ranked by impact × uncertainty. This is the most valuable output of the research step.

## 7. Pattern choices and why

| Pattern | What this skill takes from it |
|---|---|
| Orchestrator plus parallel research workers plus report writer | The fan-out for broad, independent perspectives |
| Scope-then-brief research flows | Clarify first; the approved brief is the research’s "north star" |
| Perspective-guided question asking | Questions generated from distinct stakeholder perspectives; the moderator pass |
| Clarify-step protocols in spec-driven tools | One question at a time, a recommended answer, a dated log and coverage statuses |
| Business analysis practice | Confirm-or-correct playback before anything becomes a requirement |
| Autonomous ML-experiment research loops | **Not used as a base.** They are built to run without asking the user and to optimise a numeric metric. Only the idea of a resumable state file is borrowed. |
