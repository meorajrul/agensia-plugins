# Changelog

What changes for people who use the skills. Newest first.

## 3.0.0

**Added**
- Golden prompts for every Pod: three good and three bad example prompts. New guide, starter file and checks (PT005 to PT007).
- An optional next step for Pods: each chat answer ends with a suggested action that the user accepts by replying "1". The assistant asks the owner for each Pod and records `next_step: yes` or `no`. It is off without an answer, and it is never used in workflows.
- The Agensia profile lists what we saw when a source is added to an existing Pod: Talents and the role message can be rewritten, and the new version can go live at once.

**Removed**
- The UAT Pod type. Acceptance testing stays: the cases live in `tests`, the acceptance plan and the golden set, a script or a person scores them, and a named person accepts. A Pod no longer scores itself.

**Upgrade: older projects will report errors until you do this**
1. Set `companions: [setup]`, and remove the UAT Pod and its output from `requirements.yaml`.
2. Move its scenarios to `tests` and the acceptance plan.
3. Answer `next_step` for each Pod.
4. Run `podkit starter` to add `golden-prompts.md` to each Pod, then fill it. Do not copy test prompts into it.

## 2.5.0

**Added:** lessons from a live rehearsal of an approved write.
- The write relay guide now covers seven more points: close the direct route to the records, name the exact approval control, treat a refusal as a normal result, refuse out-of-date items, keep one record per case, mark missing numbers, and tell the approver that an item is waiting.
- Workflow tasks use fixed words for found, not found and read failed. A human choice has an explicit way to refuse an option.
- The Agensia profile lists what we saw in the Workflow editor.

**Changed**
- PT007 gives information, not a warning, for a file written before the templates when its topics are covered and nothing is left to fill in. It no longer blocks `--strict` for those projects.

**Upgrade:** for each write relay, check who can still change the target records directly.

## 2.4.0

**Added**
- The Lite path for small, low-risk assistants: one page, 20 tests and two approvals (`podkit init --lite`, `check --scope lite`, `approve`). An approval is tied to exactly what the owner saw.

**Changed: your checks may report more**
- Restricted data is closed to every role by default. No access level opens it. Give one role read-only access with `duty_reason`, `approved_by` and `expires`, or record your approved access matrix (A009). A rank such as "director" is not a reason, and access lasts at most 12 months.
- A project from before Pod types and access levels gets a warning, not an error. The warning still stops `--strict`.
- `make-pod` loads faster. Each stage now has its own file, so a long conversation can reload just the part it needs. The rules did not change.
- Stage 0 now settles sensitive information first: is it needed, who may use it and who confirms that.
- `podkit status` follows the phase you set. It no longer sends you back to optional steps.

**Upgrade:** for each A009 finding, set the rights to `-` or complete the three fields.

## 2.3.0

**Added**
- One guide for each Pod type, with fixed headings, a filled example and a bad example.
- `podkit starter` creates the files for a Pod type, and `check --only PT` checks a partial draft.
- The Coordinator type, which routes to sub-Pods (PT008).
- Credits, a security policy and automatic tests.

**Changed: your checks may report more**
- P008 now runs on every platform. A write or irreversible tool must name a real `HC-###` checkpoint, an irreversible tool stays at HL2 or lower, and a Workflow may not target production.
- An empty pack, a key written twice or a file that is not UTF-8 now stops the check with exit code 2.
- A misspelt or unknown safety value in the requirements, tools, environments or Workflow files is an error. It used to switch the rule off without a word.
- S009 is new: a question marked `blocking: true` now stops a baseline while it is open.
- A004 can no longer be waived. A checkpoint counts only when it is active, has a human approver, and holds the action when nobody replies.
- A write in a loop, in an `asis` step or in an unknown task kind is no longer missed.
- P007 warns about placeholders left in the `2-pod/` files.
- P002 skips a write only when `irreversible` and `consequential` are both `false`.
- PT007 warns when a type file differs from its template or still has placeholders. The warning blocks `--strict`.
- A case passes only if all three runs pass. Earlier text also allowed a majority.
- The limit is seven capabilities for each Pod in every step. `spec-pod` used to say nine.

**Fixed: security**
- The handover page no longer runs script or loads images that are hidden in a document. Its two libraries are pinned.
- `podkit` refuses links that lead outside the project, and `handover --out` no longer overwrites project files.
- `diff` and `baseline --finalise` stop when a saved baseline no longer matches its receipt.

**Fixed: `podkit`**
- Line ends changed by Git on Windows, and files added by macOS, no longer make a saved baseline look changed.
- `diff` reports changes to scope, exclusions, Pod types and the access matrix.
- `baseline` keeps the comments and the approval status in your files.
- Values that the tool recommends, such as `pii_class: none` and `R (logged)`, are accepted.
- Research items with a slightly wrong heading are reported, not skipped.
- Output works when it is captured on Windows.

**Fixed: content**
- The invoice example had impossible test scores. The supplier example could change its answer when a weaker supplier was added.

**Upgrade:** run `podkit check <project> --scope all`, then fix or waive the new findings before you use `--strict`.

## 2.2.0

- Pod types, proposed access levels and the write relay pattern.

## 2.1.0

- Decision Pod detection and the decision SOP template.
