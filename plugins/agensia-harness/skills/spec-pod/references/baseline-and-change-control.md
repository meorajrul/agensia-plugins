# Baseline, sign-off and change control

Use at Stage 3 and for every change request. A baseline is a formally approved, identified version that later work is measured against. It protects scope only when the change procedure is actually followed.

## Contents

- 1. Baselines
- 2. Configuration items
- 3. Sign-off evidence
- 4. Fingerprints and the baseline receipt
- 5. Versioning
- 6. Change request procedure
- 7. Classification
- 8. AI-specific change types and materiality
- 9. Impact analysis and reopened gates
- 10. Minor and major
- 11. Evidence hierarchy in a dispute

## 1. Baselines

| Baseline | Frozen when | Contents |
|---|---|---|
| B0 Commercial | Commercial agreement or statement of work signed | Scope, deliverables, exclusions, acceptance clause, change clause |
| B1 Requirements | spec-pod Gate R3 | `requirements.yaml` and RP-01 to RP-08, signed |
| B2 Design | make-pod Gate G8 (Pod Contract) | Pod spec (agent spec), harness, knowledge packs, workflow specs, golden-set version, thresholds, pinned model and judge configuration |
| B3 Accepted release | Client acceptance of the delivered Pod | Test results per test ID, acceptance record or deemed-acceptance date |

Each later baseline traces up to the earlier one. B1 is the reference for scope questions; B2 for design questions; B3 for "it used to work" questions.

## 2. Configuration items

`requirements.yaml`; requirements pack volumes; traceability (RP-07); output specs and golden samples; and, once make-pod runs: Pod spec, harness spec, capability definitions (Talent operations on Agensia), role instructions, knowledge-pack versions and source inventory, Workflow definitions, connector scopes, model identifier, evaluation set version and thresholds, judge configuration. Each item has an ID, version and owner.

## 3. Sign-off evidence

Record per volume and for the baseline as a whole: document ID; version; baseline label; date; approver name, role and organisation (as authorised in the commercial agreement); delivery counterpart; method (signature, e-signature, recorded email with message ID, minutes reference); evidence location. Missing evidence → `pending-signature`. Never write a signature or approval that did not happen.

**Finalising after signature.** Run `baseline <project> --version X.Y.Z`; without signoff evidence the snapshot is `pending-signature`. Record the signatures (name, date, method, evidence) in `signoff`, then run `baseline <project> --version X.Y.Z --finalise`: the snapshot gets the signoff and the receipt is rewritten as baselined. Any other content change since the snapshot means a new version.

The signed export (PDF or similar) is the baseline evidence. The markdown source stays editable for the next version only.

## 4. Fingerprints and the baseline receipt

`python3 -I <skill-dir>/scripts/podkit.py baseline <project> --version 1.0.0` does the mechanical part:

1. It requires `check --scope spec --strict` to have no blocking findings and `signoff` evidence in the YAML; without signoff evidence it writes the baseline as `pending-signature`.
2. It copies the volumes (not `_versions` or `_build`) to `1-requirements/_versions/v1.0.0/`.
3. It writes `receipt.sha256` with the SHA-256 of every copied file and of the normalised `requirements.yaml`.
4. It updates `pack.baseline`, `pack.status` and the manifest (`baselines.B1`), and refuses to overwrite an existing version.

The baseline record (RP-08, `baseline/baseline-record.md`) copies the receipt values and adds the hashes of the **signed exports** (PDF or similar), which the tool cannot know. Compute those with any standard tool (for example `sha256sum <file>` or `shasum -a 256 <file>`). The hash proves which exact text was agreed. A clean check and a receipt are preconditions, not approval; a person decides to baseline (`references/requirements-as-code.md` §14).

## 5. Versioning

Pack version is semantic: `0.x.y-draft` while drafting · `1.0.0` first baseline · MINOR for approved additions · MAJOR when an approved requirement is withdrawn or changes meaning, autonomy or harness level is raised, or the scope boundary moves · PATCH for wording with no change in meaning. Released versions are never edited; each stays in `_versions/` and is marked superseded when replaced. Every volume carries a document-control table: `version | date | change | CR | author role | approver role`, and `CHANGELOG.md` records the same in plain words.

## 6. Change request procedure

1. **Log** every request, any size and channel (meeting, email, chat), as `CR-###` within two working days: one file `5-evolve/change-requests/CR-###.md` (from `assets/template-change-request.md`) and one row in `5-evolve/cr-log.md`.
2. **Classify** against the current baseline (§7), quoting the deciding requirement and acceptance-criterion IDs from `traceability.md`.
3. **Analyse impact** (§8, §9): requirements, stories, steps, outputs, tests, gates, effort, schedule, risk, authority, data handling. Run `python3 -I <skill-dir>/scripts/podkit.py diff <project> --from <baseline version>`: it lists added, withdrawn and modified items at field level, flags priority, autonomy and harness-level changes as MAJOR, and follows the trace links to the affected stories, acceptance criteria, tests, steps and outputs. Paste or link the report (`1-requirements/_build/diff-<from>..<to>.md`) into the CR.
4. **Size** minor or major (§10).
5. **Decide**: approve, reject or defer, by the authorised role. Price and commercial treatment are human judgements: `[JUDGEMENT — commercial owner]`.
6. **Apply** only after approval: set `change_ref: CR-###` on every modified approved item, update the YAML, run `generate` and `check --strict`, then baseline the new version (`podkit baseline --version <new>`); update the baseline record and reopen and re-approve the listed gates.
7. **Close**: link the evidence of implementation and the regression run.

**No work starts on an unapproved CR.** Work done without the required written approval may be unpaid and can weaken the change clause for everything after it.

## 7. Classification

| Test against the baseline | Class | Treatment |
|---|---|---|
| No baselined requirement or acceptance rule covers the request | Change — new scope | CR; commercial treatment per agreement |
| Covered, and the delivered Pod fails the rule as written | Defect | Fix under delivery obligations; defect log linked to REQ and test IDs |
| Covered, the Pod meets the rule, the client wants different behaviour | Change — modification | CR |
| The rule is ambiguous and both readings are plausible | Clarification | Signed clarification record; wording fixed in the next version; treated as a change if it exceeds the agreed tolerance |
| A named baseline assumption proves false | Failed assumption | Re-plan the affected scope and estimate; not a defect |
| Provider deprecation or silent model change | Supplier-initiated | CR with cost allocation per agreement; regression against the pinned evaluation set; a failure against baseline thresholds is a defect |
| Difference only in a *variable* output element (the `variable` list of the OUT) | Clarification | No change to binding elements; note in the log |

## 8. AI-specific change types and materiality

Record the AI change type: model · prompt or system message · tool or connector · workflow or authority · knowledge source · evaluation set or thresholds · provider-initiated.

Materiality test — a change is material when it plausibly moves any of: **capability** (new things the Pod can do), **behaviour** (answers that matter change), **data handling** (what is read, copied, retained or sent), or **approved workflow and authority**. Prompt, tool and workflow changes are often more material than a model update. Material changes require a regression run against the pinned evaluation set with results attached; non-material changes are logged.

## 9. Impact analysis and reopened gates

Trace forward from each affected requirement through the generated traceability and the `diff` impact list: stories → workflow steps → output specs → tests → make-pod components. Apply make-pod’s rule that a change to an approved gate reopens it and every later dependent gate, and list them, for example: new outcome → G2, G6, G7, G8; authority change → G3 onward; new source → G6 onward; new output field → G6, G7.

## 10. Minor and major

Set thresholds in the pack plan. Default (the pack plan sets the real numbers):

- **Minor:** no change to acceptance rules, authority, data handling or milestones, and effort under the agreed tolerance. Approved by the client’s project owner and the delivery lead.
- **Major:** anything else. Approved by the steering role named in the agreement, with a signed change order. **Any harness-level increase is always major** and needs a new harness-spec version in make-pod.

## 11. Evidence hierarchy in a dispute

1. Signed commercial agreement with exclusions, acceptance procedure and change clause (B0).
2. Signed requirements baseline and traceability showing what was agreed and that each delivered element traces to it (B1).
3. Test results per test ID with acceptance or deemed-acceptance date (B3).
4. CR log and each signed CR showing what changed and who approved it.
5. Clarification records and meeting evidence.

Legal effect depends on the governing law and the contract. Have counsel review change-order and acceptance clauses before relying on them.
