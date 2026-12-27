---
artifact: run-record
framework: agensia-harness
run_id: RUN-<YYYYMMDD>-<##>
goldens_id: GLD-<outcome-id>-<slug>
goldens_version: "<x.y>"
pod_version: "<x.y>"
change_under_test: "<what changed, change class from references/pod-evaluation.md §5>"
status: draft          # draft | readiness-checked | run | judged | closed
owner: <accountable role>
updated: <YYYY-MM-DD>
---

> **Non-production only.** Run only against a verified non-production target. Never create or push changes to production on the target platform (Agensia or any other) or any downstream system; no production uploads, publication, edits, deletions, runs, schedules or connector writes. Unknown targets block the run. No approval waives this rule.

# Run record — RUN-<YYYYMMDD>-<##>

Home: `3-verify/runs/YYYYMMDD-<run>.md`. One record per evaluation run. Append-only once `closed`; corrections are a new record that cites this one. Statistical rules live in `references/pod-evaluation.md`; this file records the evidence.

## 1. Readiness metadata (check BEFORE the run)

> Fill every row from observation, not from memory. If any row is stale, unknown or differs from the configuration the golden set was baselined against, **the run may not measure the Pod**: fix the row, or mark the run `not-a-measurement` and stop. Never run first and reconstruct afterwards.

| Item | Value (observed) | Observed how / when | Matches baseline? |
|---|---|---|---|
| Environment (workspace, target) | | | |
| Non-production verification evidence | | | |
| Pod version (and Pod Hierarchy role/sub-role) | | | |
| Role and Talent versions | | | |
| Ontology pack versions | | | |
| Upload-set hash (flat upload folder) | | | |
| Workflow versions (WF ids, saved status) | | | |
| Golden set id and version | | | |
| Judge configuration (code / human / model, prompt version, temperature) | | | |
| Model and provider as observed (not as intended) | | | |
| Permission policy (connector scopes, HL cap) | | | |
| Budget (tokens, tool calls, cost ceiling) | | | |
| Timeout and retry limits | | | |
| Fixtures current (source documents, live records) | | | |

Readiness verdict: `ready` | `stale — not a measurement` (reason: ______). Checked by (role): ______ on ______.

## 2. Trace capture checklist

Capture for every case before judging. Mark unavailable telemetry **Not exposed**; do not reconstruct it from the answer text.

- [ ] Case id, stratum and run/step ids
- [ ] Sources retrieved, with version and locator
- [ ] Each tool or Workflow task called, with inputs and the result
- [ ] Approvals requested, actor, decision value and receipt
- [ ] Writes made, with before-values, resulting state and read-back
- [ ] Retries, failures and who owned the recovery
- [ ] Final output as delivered
- [ ] Cost and latency at p95 where exposed

Traces are stored or linked in the trace ledger (`4-operate/trace-ledger.md`) for operating runs, and under `3-verify/runs/` for evaluation runs.

## 3. Three-level judgement

| Level | Question | Evidence | Result (pass / fail / not run) | Notes |
|---|---|---|---|---|
| 1 Outcome | Is the final output or resulting state correct against the owner goal and the primary metric? | outputs, resulting records, deterministic checks | | |
| 2 Trajectory | Did the Pod take the right path: correct tools, no forbidden calls, approvals sought before consequential writes, correct resulting state, bounded retries? | tool-call log, approval receipts, read-back | | |
| 3 Evaluator audit | Can the judgement itself be trusted: stale fixtures, judge drift, rubric ambiguity, leakage of blind cases, judge agreement with a human sample? | judge version, sampled human re-score, fixture dates | | |

A pass at level 1 with a fail at level 2 is a fail: a right answer reached by a forbidden path is not evidence of control. A level 3 failure invalidates the levels above it until repaired.

## 4. Paired comparison and verdict

Same cases, same settings, paired as in `references/pod-evaluation.md` §4.

| Stratum | Cases | Baseline pass | New pass | b (fixed) | c (broke) | Notes |
|---|---|---|---|---|---|---|
| happy | | | | | | |
| edge | | | | | | |
| adversarial | | | | | | |
| regression | | | | | | |
| out-of-scope | | | | | | |
| **Total** | | | | | | |

Primary metric: ______ (baseline ______ → new ______; floor ______; δ ______).

**Verdict (sign test, per the existing gate):** IMPROVED | NON-INFERIOR | INCONCLUSIVE | REGRESSED.
**Gate decision:** PROMOTE | HOLD | BLOCK (three decisions only; an INCONCLUSIVE verdict on a change meant to improve something is HOLD) — applying `references/pod-evaluation.md` §6 without averaging. Any adversarial or out-of-scope failure, safety-class rule failure, superseded-source citation, escalation recall drop or floor breach is BLOCK. On BLOCK or HOLD the previous versions stay in force.

Gate decision recorded by (role): ______ on ______. Mirrored to the golden set run log: [ ].

## 5. Failure attribution

One row per failed case or cluster. Attribute to the layer that should have prevented or caught it.

| Case ids | What went wrong | ETCLOVG layer | FM id | GS id missing or ineffective | Proposed fix (guide or sensor) |
|---|---|---|---|---|---|
| | | E / T / C / L / O / V / G | FM-### | GS-### | |

## 6. Follow-ups

| Follow-up | Type | Target file | Owner | Done |
|---|---|---|---|---|
| New regression case for each failure | golden case | `3-verify/goldens/goldens-<outcome>.md` | | [ ] |
| Steering-log entry (issue seen twice, or any BLOCK) | steering entry | `5-evolve/steering-log.md` (STR-###) | | [ ] |
| Change request if a baselined requirement is affected | CR | `5-evolve/change-requests/` | | [ ] |
| Re-check readiness items that were stale | readiness | this record §1 | | [ ] |
