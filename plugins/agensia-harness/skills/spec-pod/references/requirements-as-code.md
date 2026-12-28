# Requirements as code

The pack has **one canonical source**, `1-requirements/requirements.yaml`, and a set of human documents generated from or written around it. A script checks the source; a human approves it. This file explains the principles, the IDs, the schema, the lint rules and the versioning. Template: `assets/template-requirements.yaml`.

## Contents

- 1. Principles
- 2. ID table
- 3. Schema walkthrough
- 4. EARS patterns
- 5. Acceptance criterion kinds
- 6. Auto-expected acceptance criteria by type
- 7. Sizing and splitting
- 8. Status ladder
- 9. podkit commands for spec work
- 10. Rule codes
- 11. Waivers
- 12. Drift
- 13. Versioning
- 14. Never baseline because lint passed

## 1. Principles

1. **One canonical YAML, generated human views.** Atoms (roles, requirements, acceptance criteria, process steps, tests, risks, trace links) live in YAML. Markdown volumes hold narrative plus blocks between `GENERATED` markers. `podkit generate` rebuilds the blocks; the S006 check fails when a block differs from a fresh rebuild.
2. **Every statement is sourced or labelled.** A requirement cites at least one research ID (CLM, NEED, CON, KPI) or an explicit assumption (`ASM-`) or decision (`DEC-`). Never state something the source did not say; never strengthen the client's own commitment level silently.
3. **One testable statement.** One sentence, one *shall*, one test or eval that can pass or fail it.
4. **Adjectives become numbers.** "Fast" becomes a percentile and a limit; "accurate" becomes a pass rate on a named eval set; "appropriately escalates" becomes a named trigger and a named role.
5. **The gate is a script and the approval is a human.** `podkit check` says whether the pack is internally consistent. Only a person can say it is right.
6. **Diagrams are traced artefacts.** Every lane, node and step in a diagram resolves to an ID in the YAML (see `references/diagram-standard.md`).

## 2. ID table

IDs are unique across the whole project, never reused and never renumbered. A superseded item keeps its ID with `status: superseded` and `superseded_by`. Versions are never embedded in IDs.

| Prefix | Item | Minted in |
|---|---|---|
| `ROLE-###` | Role; kind is human, agent or system | Step 2 |
| `PS-###` | Process step (to-be activity; becomes the make-pod activity ID) | Step 2 |
| `EP-##` / `ST-###` | Epic / story | Step 2 |
| `OUT-##` | Named output | Step 2 |
| `DT-##` | Decision table | Step 2 |
| `FR-###` | Functional requirement | Step 2 |
| `AG-###` | Agent behaviour and authority | Step 2 |
| `HC-###` | Human checkpoint | Step 2 |
| `DR-###` | Data requirement | Step 2 |
| `IR-###` | Integration requirement | Step 2 |
| `NFR-###` / `SEC-###` / `CMP-###` | Non-functional / security / compliance | Step 2 |
| `OOS-###` | Out-of-scope item | Step 2 |
| `AC-<REQ>-##` | Acceptance criterion, for example `AC-FR-012-02` | Step 2 |
| `TC-###` | Test or eval case | Step 2 |
| `CR-###` | Change request | Step 2 (after baseline) |
| `ASM- DEC- OQ- RSK- CON-` | Continue the Step 1 numbering | Steps 1–2 |
| `SRC- EV- CLM- TEN- NEED- KPI- FM-` | Research items; cited here, never re-minted | Step 1 |

Requirement ID prefix follows `type`: functional FR · agent AG · checkpoint HC · data DR · integration IR · nfr NFR · security SEC · compliance CMP · constraint CON.

## 3. Schema walkthrough

| Section | What it holds | Notes |
|---|---|---|
| `schema` | `agensia-requirements/1` | |
| `pack` | key, doc_prefix, title, semver version, status, tier, owner_role, research_index, baseline; with the Pod type framework: `pod_type` (core type), `companions: [setup]`, `main_outcome`, `pods`; optional `access_matrix: {status: approved, source, approved_by}` for an approved client access matrix | `-draft` suffix until baselined; owner is a role; Pod type fields turn on PT001–PT008 (see `references/pod-types.md`) |
| `roles` | id, name, kind, org, description; agents add `talent` (the key is a stable code: the capability name, a Talent on Agensia); human roles may add `access_level` 1–8 for the synthetic access ladder | The only place role names are defined; lanes, RACI and permissions repeat them exactly |
| `needs` | Needs not already in the research index | Tag every one; an `ASM` need is listed in open items |
| `kpis` | id, name, kind (primary / secondary / guardrail), baseline, target, floor, unit, timeframe, method, needs | Exactly one primary, at least one guardrail |
| `scope` | `in`, `out` (OOS items with reason and optional revisit), `unchanged` | Exclusions protect scope more than inclusions |
| `epics`, `stories` | Grouping and the story record | The story card is `stories/st-###.md` |
| `outputs` | Named outputs with audience, `binding` and `variable` elements, spec anchor; with the Pod type framework: `outcome_type` (knowledge, decision, workflow, setup, drafting, monitoring, intake, coordinator) and `pod` (owning Pod name) | Binding = contractual structure; variable = normal variation |
| `process` | To-be steps (and as-is steps with `asis: true`) | Lane is a ROLE ID; `hl_status` is always `proposed`; gateways have two or more `next` entries |
| `requirements` | Statement, type, EARS pattern, actor, priority, provenance, verification, status, acceptance criteria | Extra fields by type below |
| `raci` | activity (PS id), R, A, C, I | One human A per row |
| `permissions` | role, object, rights (subset of C R U D A X), `enforced_by`; for restricted data also `duty_reason`, `approved_by`, `expires` | Control named, not just asserted; when empty, the user matrix falls back to the synthetic 8-level access-right ladder and A009 notes it. Use `-` for no access |
| `decisions` | Decision tables with hit policy and rules | Rules cite a source |
| `tests` | id, ac, polarity, stratum, input, expected, status, passes, evidence | Seeds the make-pod golden set |
| `risks`, `assumptions`, `decisions_log`, `open_questions` | RSK, ASM, DEC, OQ | Owners and triggers are mandatory |
| `waivers` | rule, item id, reason, approver role, expiry | See §11 |
| `signoff` | role, name, org, date, method, evidence | Evidence references only |

Extra fields by requirement type:

| Type | Adds |
|---|---|
| agent (AG) | `autonomy` (HL0–HL4), `hl_status: proposed`, `tools` (IR ids), `data` (DR ids), `escalate_to`, `irreversible`, `consequential` |
| checkpoint (HC) | `approver` (human ROLE), `sla`, `shows`, `on_approve`, `on_reject`, `on_timeout`, `receipt` |
| data (DR) | `pii_class` (none / internal / confidential / restricted), `retention`, `residency` |
| integration (IR) | `system` (ROLE), `direction` (read / write / both), `auth`, `on_error` |

Provenance fields (same meaning as Step 1): `tag` OWN, DOC, SME, OBS, WEB, INF, ASM, SIM · `commitment` mentioned, wish, need, requirement, mandated · `priority: must` needs commitment of *need* or above, or a `DEC-` that accepts it.

### Optional comparison for human review

For calculated choices add `review` under the relevant `decisions` item. See the [requirements template](../assets/template-requirements.yaml). List the actual choices in `options`. Use `classify` to assess each independently or `compare` for two or more choices. Link the active human `checkpoint`.

Give each input a unique parameter name, unit, rule, versioned or dated source and `if_unknown` response. Classify it as `requirement`, `preference`, `risk` or `context`. A requirement must use `if_unknown: hold`. Any binding prohibition is a requirement. Keep optional company and Pod rules separate by source and apply all enabled restrictions.

Generate the functional design to see the comparison plan. The checker validates the plan’s structure. The decision service evaluates real evidence and the person decides. Ordinary decision tables can omit `review`.

## 4. EARS patterns

| `ears` value | Template |
|---|---|
| ubiquitous | The `<actor>` shall `<response>`. |
| event | When `<trigger>`, the `<actor>` shall `<response>`. |
| state | While `<state>`, the `<actor>` shall `<response>`. |
| unwanted | If `<condition>`, then the `<actor>` shall `<response>`. |
| optional | Where `<feature or configuration>`, the `<actor>` shall `<response>`. |

The actor in the statement must be the name of a ROLE, never "the user" or "the system". Rationale goes in its own field, never in the statement.

## 5. Acceptance criterion kinds

| Kind | Shape | Use for |
|---|---|---|
| `gherkin` | one or more Given, exactly one When, exactly one Then | Behaviour. An "And Then" is a signal to split |
| `metric` | metric, operator, target, unit, method | NFR and SEC thresholds |
| `eval` | eval set, pass rate, minimum cases, judge (code / human / llm) | Agent quality. A model judge is validated against a human-labelled sample; use pass or fail, not a scale |
| `table` | condition → action → expected, one row per variation | Rule variations; each row becomes its own criterion |

Every acceptance criterion links to at least one test (`tests`), and every criterion needs one positive and one negative test.

## 6. Auto-expected acceptance criteria by type

Add these without being asked; reviewers will look for them.

| When the requirement is | Expect an acceptance criterion that |
|---|---|
| An AG with write authority | An audit record with actor, input reference, decision and outcome is written |
| A DR with a PII class above none | No PII field appears in logs or prompts outside the allowed list |
| An HC | The reject path returns the case to the named role with the reason recorded |
| An HC | A timeout holds the case (fails closed) and escalates |
| An irreversible AG or write-capable IR | A read-back confirms the write |

## 7. Sizing and splitting

At most six acceptance criteria per requirement and about 40 words per statement; more means split. Split in this order and describe the result in your own words:

1. By workflow step (separate the stages of the process).
2. By operation (create, read, update, delete).
3. By rule variation (one requirement per business rule).
4. By data variation (types, formats, channels).
5. By entry method (email, upload, API).
6. By major effort (build the core path first).
7. By simple versus complex case.
8. Defer performance tuning behind a working path.
9. Spike: a time-boxed investigation when the answer is unknown.

The Level 1 decomposition has at most seven capabilities, the same limit as make-pod G2; eight or more means the Pod is too large to specify as one.

## 8. Status ladder

`draft → proposed → approved → implemented → verified`, plus `withdrawn` (with `superseded_by` when replaced). Test status: `not-run`, then `pass` or `fail` with an evidence reference. After baseline, modifying an `approved` item needs `change_ref: CR-###`.

## 9. podkit commands for spec work

All run from the workspace as `python3 -I <skill-dir>/scripts/podkit.py <command> <project-root>` (`<skill-dir>` is this skill's folder).

| Command | Use |
|---|---|
| `check <project> --scope spec` | Run the S, Q, T, A and V rules; writes `1-requirements/_build/check-spec.json` and `.md` |
| `check <project> --scope spec --strict` | Warnings and placeholders become blocking; required before a baseline |
| `generate <project>` | Rebuild every GENERATED block from `requirements.yaml` (PRD, user matrix, FDS, traceability) |
| `baseline <project> --version 1.0.0 [--finalise]` | Freeze `_versions/v1.0.0/` with a SHA-256 receipt; `--finalise` adds later signoff to that snapshot (see §14); writes `pending-signature` when signoff evidence is missing |
| `diff <project> --from 1.0.0` | ID-level semantic diff with an impact list; report in `_build/diff-<from>..<to>.md` |
| `handover <project>` | Build the single-file HTML handover (see `references/handover-documents.md`) |

Exit codes: 0 no errors, 1 errors, 2 could not assess (for example an empty pack, broken YAML or a key written twice). The tool never prints "pass": a clean check is not approval. Every finding carries `code, severity, id, file, message, fix`.

## 10. Rule codes

### Structure and integrity (S)

| Code | Meaning | How to fix |
|---|---|---|
| S001 | Required keys or allowed values are wrong in `requirements.yaml`, or a safety field is misspelt or missing (`direction`, `pii_class`, `irreversible`, `consequential`). An unknown `direction` counts as write and an unknown `pii_class` counts as restricted, so a typo never switches a safety rule off | Match the template's keys and allowed values |
| S002 | An ID is missing (the other rules wait until every entry has one), has the wrong format, is duplicated, or its prefix does not match `type` | Rename the new item; never reuse an existing ID |
| S003 | An ID from the last baseline vanished or changed type | Restore it and set `status: withdrawn` instead of deleting |
| S004 | A reference does not resolve (actor, lane, source, need, story, output, decision, test, RACI or permission role) | Correct the ID or add the missing item |
| S005 | A required section heading is missing from the PRD, FDS or user matrix | Restore the heading from the template |
| S006 | A GENERATED block differs from a fresh rebuild | Run `generate`; edit the YAML rather than the block |
| S007 | A placeholder (`TBD`, `TODO`, `<…>`, `[NEEDS CLARIFICATION`) is outside the open questions | Resolve it or move it to `open_questions` |
| S008 | A waiver names a non-waivable rule (A001, A002, A004, A006, A008, T010); the waiver is ignored — error at `--strict` | Remove the waiver and fix the finding |
| S009 | A question marked `blocking: true` is still open. Warning in a draft, error with `--strict`, so it stops the baseline | Record the owner's answer and set `status: answered` |

### Requirement quality (Q)

| Code | Meaning | How to fix |
|---|---|---|
| Q001 | A requirement of a testable type has no acceptance criterion | Add at least one criterion |
| Q002 | More than one *shall*, or "and/or" | Split into two requirements |
| Q003 | The sentence does not match its `ears` pattern, or the actor is not a role name | Rewrite using the template; name the role |
| Q004 | A vague word or a weak modal (should, may, might, could, will) is used | Replace with a number, threshold, named rule, eval set or explicit behaviour; use *shall* |
| Q005 | A Gherkin criterion lacks a Given, or has more or fewer than one When or Then | Split into several criteria |
| Q006 | A metric criterion lacks metric, operator, target, unit or method | Fill all five |
| Q007 | More than six criteria, or a statement over 40 words | Split the requirement (§7) |
| Q008 | The actor or lane is a generic "user" or "system" | Name the ROLE |
| Q009 | No MoSCoW priority, or no *must* in the pack | Set the priority; a pack needs at least one *must* |

### Traceability and provenance (T)

| Code | Meaning | How to fix |
|---|---|---|
| T001 | A requirement has no source | Cite a research ID, an ASM or a DEC |
| T002 | A cited research ID does not exist or is superseded or contradicted | Cite the live item, or take the need to the client |
| T003 | More than 20% of *must* requirements rest only on ASM | Validate the assumptions with the client; downgrade or remove |
| T004 | An acceptance criterion has no test, a test has no criterion, or a criterion lacks a positive or a negative test | Add the missing test or fix the link |
| T005 | A need has no requirement, or the KPI set lacks exactly one primary or any guardrail | Trace the need, or record it out of scope; fix the KPI kinds |
| T006 | A process step has no requirement, a lane is not a ROLE, or a ROLE is never used | Link the step; use role IDs for lanes; remove or use the role |
| T007 | A *must* rests on a source with commitment mentioned or wish and no DEC | Raise it with the client or record a DEC that accepts it |
| T008 | An assumption has no owner or no validation | Add both |
| T009 | A risk lacks owner, trigger or mitigation, or the mitigation is just "monitor" | Name an action, an owner and a trigger |
| T010 | A *must* requirement is tagged INF, ASM, WEB or SIM (error under `--strict`) | Confirm the source with the client before baseline |

### Agent and authority (A)

| Code | Meaning | How to fix |
|---|---|---|
| A001 | An AG lacks autonomy, tools or data, or escalation; autonomy above HL2 when irreversible or consequential; any item above HL2 | Complete the fields; cap at HL2 (a new Pod launches at HL0–HL2) |
| A002 | A write-capable IR or irreversible AG has no earlier HC in the process and no read-back | Add the checkpoint before the write and a read-back step or criterion |
| A003 | An AG has no eval or gherkin criterion with a negative test | Add the criterion and a negative case |
| A004 | An HC lacks approver (a human role), sla, shows, on_reject, on_timeout or receipt, or `on_reject`/`on_timeout` lets the action go on without a yes | Complete the checkpoint fields |
| A005 | A DR lacks pii_class, retention or residency | Ask the client's data owner; do not guess |
| A006 | A RACI row has no A, more than one A, an A that is not human, or an agent as A | Name exactly one human A |
| A007 | A step or AG is not `hl_status: proposed` | Set it back; authority is decided at make-pod G3 |
| A008 | Incomplete comparison, unknown parameter class, unsafe missing-data rule or invalid human checkpoint | Correct the review and rerun generate and check |
| A009 | A human role holds restricted data without a complete job need (`duty_reason` names a task, not a rank; `approved_by` is another human role; `expires` is within 12 months and not past) or with more than R; `pack.access_matrix` is incomplete or its source is not a registered `SRC-` ID; or an `access_level` is outside 1-8. A warning: no recorded job need in a project that uses neither Pod types nor access levels. Information only: no permission rows | Set `-` for no access, complete the job need, or record the approved client matrix in `pack.access_matrix` |

### Pod types (PT)

Active when the pack declares `pack.pod_type`, `pack.companions`, `pack.main_outcome`, `pack.pods` or any `outputs[].outcome_type`. Format details and the required files per type: `references/pod-types.md`.

| Code | Meaning | How to fix |
|---|---|---|
| PT001 | `pack.pod_type` is not a core type, `companions` is not `[setup]`, or `main_outcome` is missing or its type differs from `pod_type` | Set the Pack main type, companions and lead outcome consistently |
| PT002 | An output has no valid `outcome_type` | Use knowledge, decision, workflow, setup, drafting, monitoring, intake or coordinator |
| PT003 | `pack.pods` is malformed, names/slugs repeat, a slug is not lower-kebab, an output is unassigned or duplicated, roles do not resolve, or the Pack does not have exactly one setup Pod. Warning: nobody has answered `next_step` for a Pod | Fix the Pod fields and assignments in `pack.pods`; ask the owner about the next step |
| PT004 | A Pod `hl_cap` exceeds its type ceiling, or an agent's `autonomy` exceeds its Pod cap | Keep `hl_cap` at or below the main type ceiling (lower is allowed); lower autonomy |
| PT005 | Required files for a Pod's type are missing from `1-requirements/pod-type-artefacts/<pod-slug>/` | Run `podkit starter`, then fill the files with the guide for that type (`references/pod-type-<type>.md`) |
| PT006 | A required format section is missing, empty or a placeholder | Add the named sections with content to the Pod's type files |
| PT007 | Warning: a type file does not follow its template (heading missing, empty or out of order, a starter hint, `TODO`, `TBD`, `<placeholder>` or `[NEEDS CLARIFICATION]` left). Information: a type file has more than 500 lines, or it was written before the templates (none of the headings, but every topic is covered and nothing is left to fill in) | Use the fixed headings in order, each with content. Split long files by topic. Move an older file to the headings when you next change it |
| PT008 | The Pod family is wrong: the parent is not a Coordinator, more than one Coordinator or fewer than two sub-Pods, a Setup or Coordinator Pod has a parent, or the Coordinator owns other outcomes, shares an agent role, holds more than R or performs a write step | Follow `references/pod-types.md` section 8 |

### Visual (V)

| Code | Meaning | How to fix |
|---|---|---|
| V001 | A required diagram is missing (PRD overview, FDS context, decomposition, to-be swimlane) | Run `generate`; add the D1 skeleton |
| V002 | A gateway step has fewer than two `next` entries | Add every branch |

## 11. Waivers

A waiver is explicit, per item and time-limited: `{rule, id, reason, approved_by, expires}`. The approver is a human role. A waiver never covers the production prohibition or the non-waivable rules A001 (authority caps), A002 (checkpoint before write), A004 (complete checkpoint with a human approver), A006 (one human Accountable), A008 (decision review) and T010 (*must* on INF/ASM/WEB/SIM): those are fixed by evidence, not waived. A waiver that names one of them is ignored and raises S008 (error at `--strict`). List every waiver in the baseline record.

## 12. Drift

Drift is any difference between the YAML and what depends on it: a GENERATED block out of date (S006), a diagram whose labels no longer resolve, an exported Word or PDF copy older than its source. Run `generate` after every YAML change and `check` before every review. A signed export is compared with the baseline receipt, not with the working copy.

## 13. Versioning

Semantic versioning on `pack.version`, `-draft` until baselined.

| Level | When |
|---|---|
| MAJOR | An approved requirement is withdrawn or changes meaning; autonomy or harness level is raised; the scope boundary moves |
| MINOR | Requirements or acceptance criteria are added |
| PATCH | Wording that does not change meaning (the author confirms there is no semantic change) |

After B1, changing an approved item requires `change_ref: CR-###`; the old text stays in the snapshot. `podkit diff` flags priority, autonomy and HL changes as MAJOR automatically.

## 14. Never baseline because lint passed

A clean `check --strict` means the pack is consistent, not that it is correct or agreed. Before `baseline`, a person has read the volumes, the open items are owned, the client's authorised signatories have approved, and the evidence is recorded. If any of that is missing, the baseline is written as `pending-signature` or not at all.

### Finalising a baseline with `baseline --finalise`

1. Run `baseline <project-root> --version X.Y.Z`. Without signoff evidence the snapshot is written with status `pending-signature`.
2. Record the signatures (name, date, method, evidence) in `signoff` in `requirements.yaml`.
3. Run `baseline <project-root> --version X.Y.Z --finalise`. The snapshot gets the signoff and the receipt is rewritten as baselined.
4. Any other content change since the snapshot means a new version, not a finalise.
