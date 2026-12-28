# Pod types and typed outcomes

Use at R0 to classify, and at R1-R3 to check each outcome and Pod. Give every outcome one **type**, then name the Pod after its main outcome's type. A Pack ships one **Setup** Pod; the other Pods do the daily work. Every Pod carries [golden prompts](golden-prompts.md). This is a design framework, not a claim that any platform enforces it: `podkit check --scope spec` lints the declared types (rules PT001-PT008) and flags missing type artefacts or format sections.

## Contents

- 1. The types
- 2. Choosing the type
- 3. Pack and Pod fields in `requirements.yaml`
- 4. Type guides, starter files and format check (PT005 to PT007)
- 5. Type ceilings and authority (PT004)
- 6. Gates R0-R3
- 7. Handoff to make-pod
- 8. When a Pod gets too big: split files, then Pods (PT008)

## 1. The types

**Four core types** do the daily work and support it; **three add-on types** and the **Coordinator** are available when needed. **Assurance** is reserved for later and is not accepted by the linter yet.

| Type | Question it answers | Ends with | Highest authority | When it runs |
|---|---|---|---|---|
| `knowledge` | What does our approved source say? | A cited answer, or "not in the sources" | HL0 read only | Whenever someone asks |
| `decision` | Which option should we choose? | Options checked against set criteria, with one suggested | HL2 prepares for approval | When the choice comes up |
| `workflow` | How do we produce this output the same way each time? | One named output, plus a receipt for any change made | HL2 prepares for approval | On request, event or schedule |
| `setup` | What must be ready before first use? | A working workspace and a setup record | HL2 prepares for approval | At subscription, then when settings change |
| `drafting` | What first draft fits this request? | A draft for a person to edit and approve | HL1 advises | When each request needs different content |
| `monitoring` | Did anything cross an agreed limit? | An alert or digest, or "nothing to report" | HL0 read only | On a schedule or record change |
| `intake` | Where should this request go? | A sorted request with a label and route | HL1 advises | When a request arrives |
| `coordinator` | Which Pod should handle this request? | A request passed to the right sub-Pod with its context | HL1 advises | When a Pack has several everyday Pods |

A **Pack** ships exactly one Pod whose `pod_type` is `setup`. A single Knowledge Pod with no connections needs only a short welcome message from Setup, not a full setup flow.

**Testing is not a Pod type.** User acceptance testing is still required for every outcome: `tests`, the acceptance plan and the golden set hold the cases, a script or a person scores them against fixed expected results, and a named person accepts. A Pod should not score itself.

Reserved for later: `assurance` samples live output and flags exceptions, with a different owner from the Pod it checks. `outcome_type` and `pod_type` reject it until it is added.

## 2. Choosing the type

Ask these questions about each outcome, in order. The first "yes" sets the type.

1. Does it only prepare the workspace for first use? -> `setup`
2. Does it only test another Pod? -> no Pod; write `tests` and an acceptance plan
3. Does it only send a user to the right Pod in this Pack? -> `coordinator` (section 8)
4. Does it check records on a schedule or on change, and report only what crosses a limit? -> `monitoring`
5. Does it label each incoming request and forward it to a person or team, without comparing options? -> `intake`
6. Does it answer a question from approved sources or live records, and change nothing? -> `knowledge`
7. Do agreed rules decide which options qualify, and does a named person choose one? -> `decision`
8. Does it write a first version whose content changes with each request, for a person to edit? -> `drafting`
9. Must the same steps produce the same named output each time? -> `workflow`
10. None of these? Record an open question or return to research-pod. Coaching, role play and open conversation are not covered by these types.

| Outcome | Type | Why |
|---|---|---|
| Answer staff questions about leave | `knowledge` | Approved source, nothing changes |
| "What were sales last month?" from the sales system | `knowledge` | Live records: name the system as the source and show the time it was read |
| Every Friday, list invoices over 30 days late | `monitoring` | A limit and a schedule, no finished report |
| Set the priority of each support ticket | `intake` | One label for each request |
| Shortlist suppliers on set criteria | `decision` | Rules qualify the options, a person chooses |
| Draft a reply to a complaint | `drafting` | New content each time, a person edits |
| Turn meeting notes into the standard minutes | `workflow` | Same steps, same sections |
| Refund a customer without a person | None | A payment always needs a person: redesign it as a `workflow` with a checkpoint |

**Stop for legal review first** if the result could affect someone's job, pay, credit, education, health, benefits, legal rights or safety. This includes shortlisting people and choosing who gets training. You may draft while you wait: add a blocking open question, and do not pass R1 until it is answered. The skills do not give legal advice.

A **Talent** is one skill inside a Pod: a trigger ("Use when…") with its own steps. A **Pack** is several Pods delivered together.

One Pod or several: keep outcomes in one Pod when they share an owner, an audience and an authority band; split them when any of these differ. A Pod is a job role, so a step inside that role stays a Talent. Across a Pack, every output belongs to exactly one Pod.

## 3. Pack and Pod fields in `requirements.yaml`

Declaring any of these fields turns on the Pod type lint (PT001-PT008):

```yaml
pack:
  pod_type: decision          # core lead type of the Pack: knowledge | decision | workflow | setup
  companions: [setup]         # exactly this companion
  main_outcome: OUT-01        # lead output; its outcome_type must equal pod_type
  pods:
    - slug: supplier-selection   # lower-kebab; used as the artefact folder name
      name: Supplier Selection Pod
      pod_type: decision         # must equal its main_outcome's outcome_type
      main_outcome: OUT-01
      outcomes: [OUT-01, OUT-02]
      outcome_types: [decision, workflow]   # optional; must equal the types derived from its outputs
      hl_cap: HL2                 # highest level this Pod may use; at or below its main type ceiling, lower is allowed
      agent_role: ROLE-002        # an agent ROLE
      owner_role: ROLE-001        # a human ROLE
      audience_roles: [ROLE-004]
      next_step: yes              # ask the owner: suggest a next step after each chat answer? yes or no
      parent: purchasing-coordinator   # optional; slug of the Coordinator, only when the Pack has one (section 8)
outputs:
  - id: OUT-01
    outcome_type: decision        # knowledge | decision | workflow | setup | drafting | monitoring | intake | coordinator
    pod: Supplier Selection Pod   # owning Pod name when pack.pods is used
```

Rules (PT001-PT004):

- PT001: `pack.pod_type` is one of the four core types; `pack.companions` is `[setup]`; `pack.main_outcome` exists and its `outcome_type` equals `pack.pod_type`. A Pack always declares a core main type even when it also uses add-on types.
- PT002: every output has an `outcome_type` from the eight current types.
- PT003: `pack.pods` fields are complete; slugs are lower-kebab; slugs and names are unique; every output belongs to exactly one Pod; `output.pod` matches the owning Pod name; Pod `pod_type` equals its `main_outcome` type; agent, owner and audience roles resolve with the right kind; there is exactly one `setup` Pod; `next_step` is yes or no (a warning until the owner has answered). A single Pod sets `pack.next_step`.
- PT004: a Pod's `hl_cap` is at or below its main type ceiling (a lower cap is allowed); each agent requirement's `autonomy` is within its Pod's `hl_cap` (or within the Pack ceiling for a single Pod without `pack.pods`).

A single Pod without `pack.pods` uses `pack.pod_type` and its outputs' types; its artefacts live in `1-requirements/pod-type-artefacts/<pack.key>/`.

## 4. Type guides, starter files and format check (PT005 to PT007)

Each type has its own guide with fixed headings, what to write under each one, a filled example and a bad example. Open only the guides for the types in your Pack.

| Type | Guide | Files in the Pod's folder |
|---|---|---|
| `knowledge` | [Knowledge](pod-type-knowledge.md) | `knowledge-scope.md`, `source-register.md`, `glossary.md`, `answer-format.md` |
| `decision` | [Decision](pod-type-decision.md) | `decision-sop*.md`, `decision-parameters*.md` |
| `workflow` | [Workflow](pod-type-workflow.md) | `workflow-*.md`, `template-*.md`, `rules-*.md` |
| `setup` | [Setup](pod-type-setup.md) | `setup-00-checklist.md`, `setup-01-settings.md`, `starter-prompts.md`, `sample-data-*.md` |
| `drafting` | [Drafting](pod-type-drafting.md) | `approved-facts.md`, `brief-template.md`, `samples.md`, `style-guide.md` |
| `monitoring` | [Monitoring](pod-type-monitoring.md) | `watch-list.md`, `thresholds.md`, `alert-format.md`, `schedule-*.md` |
| `intake` | [Intake](pod-type-intake.md) | `labels.md`, `required-fields.md`, `routing-table.md`, `urgent-rules.md` |
| `coordinator` | [Coordinator](pod-type-coordinator.md) | `routing-map.md`, `handoff-contract.md`, `coordinator-limits.md` |
| Every type | [Golden prompts](golden-prompts.md) | `golden-prompts.md` |

1. Fill the type fields in `requirements.yaml` (section 3).
2. Run `podkit starter <project-root>`. It creates the missing files in `1-requirements/pod-type-artefacts/<pod-slug>/` with the fixed headings, and never overwrites a file. Add `--pod <slug>` for one Pod or `--dry-run` to list the files first.
3. Replace every `TODO` using the guide. Ask the owner for missing facts; do not invent them.
4. Run `podkit check <project-root> --scope spec`. For a draft without the other volumes, add `--only PT` to see just the Pod type rules.

`podkit` is short for `python3 -I <skill-dir>/scripts/podkit.py`, where `<skill-dir>` is the installed `spec-pod` folder. Without Python, copy the headings from the guide by hand.

A Pod that owns outcomes of more than one type needs the files of each type.

| Rule | Finds | Severity |
|---|---|---|
| PT005 | A required file is missing | Error |
| PT006 | A required topic is missing, empty, denied ("no trigger") or a placeholder anywhere in the Pod's files | Error |
| PT007 | A file does not follow its template: a heading is missing, empty or out of order, or a starter hint, `TODO`, `TBD` or `<placeholder>` is left | Warning; blocks `--strict` at R3 |

**Older files.** A file with none of the template headings gets information, not a warning, when the Pod's files cover every topic of the type (PT006) and nothing is left to fill in. It does not block `--strict`. A file that uses some of the headings must use all of them.

Use level-2 headings (`## Trigger`). Numbering such as `## 2. Trigger` is accepted, and so are extra headings and extra files. If a client needs other headings, waive PT007 for that Pod with a reason and an approver. These rules check structure, not whether the content is right: a person still reviews it at R2.

## 5. Type ceilings and authority (PT004)

Type never raises authority. The ceiling caps the proposed harness level of every outcome of that type: knowledge and monitoring HL0; intake, drafting and coordinator HL1; workflow, decision and setup HL2. A Pod's `hl_cap` is the highest level that Pod may use. Set it to what the work needs: it may be below its main type ceiling, never above it. An outcome that needs more than its Pod's main type allows belongs in another Pod. At make-pod G3 confirm every HL; if a desired action exceeds the ceiling, change the outcome type or split the outcome, do not raise the HL inside the same type.

## 6. Gates R0-R3

| Gate | What the type framework adds |
|---|---|
| R0 Pack plan | Classify every outcome; set `pack.pod_type`, `companions: [setup]`, `main_outcome` and `pack.pods`; ask the owner for each Pod if it should [suggest a next step](golden-prompts.md#ask-the-owner-about-the-next-step) |
| R1 Outcome and scope | Each output's `outcome_type` matches its shape (for example options for a decision, one named output for a workflow) |
| R2 Design review | Type artefacts exist under `1-requirements/pod-type-artefacts/<slug>/`; PT001-PT006 and PT008 pass, and PT007 has no open warning (`podkit check --scope spec`) |
| R3 Baseline | Type tests are seeded in `tests`, separate from the golden prompts; a named acceptance owner is recorded; the acceptance plan adopts the three-runs-all-pass rule for typed outcomes |

## 7. Handoff to make-pod

`requirements.yaml` is imported at make-pod Stage 0. make-pod keeps the type fields, caps each outcome's proposed HL at its type ceiling, plans one Setup Pod per Pack, loads each Pod's `golden-prompts.md` into its knowledge, and seeds a separate golden set per outcome from `tests` and the type tests. Type classification does not replace the authority decision, the production prohibition or the human gates.

## 8. When a Pod gets too big: split files, then Pods (PT008)

Large content is not a reason for a new Pod. Work down this list and stop at the first step that solves the problem.

| Step | When | What to do |
|---|---|---|
| 1. Split the file | One file covers several topics, or passes 500 lines | Keep the required file with its fixed headings as the index. Move detail to extra files, one topic each, such as `glossary-imports.md` |
| 2. Split the capability | One Pod, one owner, but several distinct jobs | Keep the Pod and give each job its own Talent or Workflow |
| 3. Split the Pod | The owner, audience, access or authority differs, or there are more than seven capabilities | Make a Pod for each group. Each output stays with exactly one Pod |
| 4. Add a parent | Users cannot tell which everyday Pod to open | Add one Coordinator and set `parent` on its sub-Pods |

The 500 lines are a review trigger in this method, not a platform limit. Check the real upload and context limits in the target platform.

**How a family works**

```text
Pack
├── Setup Pod
└── Coordinator Pod           routes and passes context; never approves, decides or writes
    ├── Knowledge sub-Pod     HL0
    ├── Decision sub-Pod      HL2, a person chooses
    └── Workflow sub-Pod      HL2, a person approves
```

- **One level only.** A sub-Pod has no sub-Pods. If you need another level, make a second Pack.
- **No inherited authority.** A sub-Pod keeps its own `hl_cap`, owner and access. The Coordinator adds none, and has its own agent role.
- **Approval stays put.** An approval goes to the named person in the sub-Pod, not through the Coordinator.
- **One source for shared rules.** Put a rule that several sub-Pods use in one file with one owner, and refer to it. Do not copy it.
- **Test the routes.** Write a routing test set: each clear route, an unclear request, a request nobody owns, a user without access and a handoff that comes back.
- **Handoff is manual until proven.** Automatic handoff needs a passed non-production test on the target platform. Otherwise the Coordinator tells the user which Pod to open and gives a summary to paste.

PT008 checks that the parent is a Coordinator; that there is at most one, with at least two sub-Pods; that Setup and the Coordinator have no parent; and that the Coordinator owns only routing outcomes, has its own agent role, holds no right beyond R and performs no step that changes another system.
