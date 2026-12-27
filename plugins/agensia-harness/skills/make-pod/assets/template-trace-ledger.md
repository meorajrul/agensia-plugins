---
artifact: trace-ledger
framework: agensia-harness
pod: <pod name>
status: active
owner: <accountable role>
updated: <YYYY-MM-DD>
---

> **Non-production only.** Record only runs in a verified non-production target. Never create or push changes to production on the target platform (Agensia or any other) or any downstream system. No approval waives this rule.

# Trace ledger

Home: `4-operate/trace-ledger.md`. One entry per operating run or case. It is the observability record (layer O): what the Pod saw, decided, called and changed, and what a human approved. Mark unavailable telemetry **Not exposed**; never reconstruct it from prose. Exclude credentials and unnecessary personal data; reference the system of record instead of copying records.

Overrides, failures and incidents found here feed the steering log (`5-evolve/steering-log.md`): an issue seen twice becomes an entry, and an override or incident becomes a golden regression case.

## Entry template

Copy one block per run or case.

### TL-<YYYYMMDD>-<##> — <case id / revision>

- **Run and step ids:** <WF-### run id; step ids>  ·  Links: <run record or Workflow run, steering entry if any>
- **Pod, role and Talent versions:** <observed>
- **Saw (sources and versions):** <bare source filenames with version; records read with read time>
- **Decided:** <classification / recommendation / routing, with the rule that applied>
- **Called (tools and Workflow task ids):** <WF-###-T#: kind, input summary, result>
- **Changed (writes and read-back):** <target, before-value, intended change, actual state, read-back result>
- **Failed or retried:** <what, how many times, who owned recovery>
- **Human approved:** <approver role, decision value, reason, receipt id, time>
- **Cost and latency:** <if exposed, else Not exposed>
- **Outcome:** <delivered | held | escalated | failed>
- **Completeness check:** see below.

## Completeness check (per entry)

- [ ] Every source used is listed with its version
- [ ] Every tool or Workflow task call is listed with its task id
- [ ] Every write has a before-value, an after-state and a read-back
- [ ] Every consequential write has a human receipt dated before the write
- [ ] Failures and retries are recorded with an owner
- [ ] Links to run and step ids resolve
- [ ] Missing telemetry is marked Not exposed, not guessed

An entry that fails a check is marked `incomplete` and gets a follow-up row.

## Index

| Ledger id | Date | Case / revision | Workflow | Outcome | Human receipt | Complete? | Steering / incident link |
|---|---|---|---|---|---|---|---|
| TL-<YYYYMMDD>-01 | | | WF-### | | | yes / no | |
