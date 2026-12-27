# Pod types and typed outcomes

Use at R0 to classify, and at R1-R3 to check each outcome and Pod. Give every outcome one **type**, then name the Pod after its main outcome's type. A Pack ships one **Setup** Pod and one **UAT** Pod; the other Pods do the daily work. This is a design framework, not a claim that any platform enforces it: `podkit check --scope spec` lints the declared types (rules PT001-PT006) and flags missing type artefacts or format sections.

## Contents

- 1. The types
- 2. Choosing the type
- 3. Pack and Pod fields in `requirements.yaml`
- 4. Lint format per type (PT005, PT006)
- 5. Type ceilings and authority (PT004)
- 6. Gates R0-R3
- 7. Handoff to make-pod

## 1. The types

**Five core types** do the daily work and support it; **three add-on types** are available now. **Coordinator** and **Assurance** are reserved for later and are not accepted by the linter yet.

| Type | Question it answers | Ends with | Highest authority | When it runs |
|---|---|---|---|---|
| `knowledge` | What does our approved source say? | A cited answer, or "not in the sources" | HL0 read only | Whenever someone asks |
| `decision` | Which option should we choose? | Options checked against set criteria, with one suggested | HL2 prepares for approval | When the choice comes up |
| `workflow` | How do we produce this output the same way each time? | One named output, plus a receipt for any change made | HL2 prepares for approval | On request, event or schedule |
| `setup` | What must be ready before first use? | A working workspace and a setup record | HL2 prepares for approval | At subscription, then when settings change |
| `uat` | Does it still give the right result every time? | A scored test report with a proposed verdict | HL1 scores and advises | Before release and after every change |
| `drafting` | What first draft fits this request? | A draft for a person to edit and approve | HL1 advises | When each request needs different content |
| `monitoring` | Did anything cross an agreed limit? | An alert or digest, or "nothing to report" | HL0 read only | On a schedule or record change |
| `intake` | Where should this request go? | A sorted request with a label and route | HL1 advises | When a request arrives |

A **Pack** ships exactly one Pod whose `pod_type` is `setup` and one whose `pod_type` is `uat`; the work types sit between them. Inside the single UAT Pod, each outcome keeps its own test set. This avoids doubling the number of Pods per outcome. A single Knowledge Pod with no connections needs only a short welcome message from Setup, not a full setup flow.

Reserved for later: `coordinator` (front door of a Pack; passes context to the right Pod) and `assurance` (samples live output and flags exceptions; different owner from the checked Pod). They are documented here for planning only and are rejected by `outcome_type` / `pod_type` validation until added.

## 2. Choosing the type

Ask these questions about each outcome, in order. The first "yes" sets the type; if none fits, return to research-pod or record an open question.

1. Does it only prepare the workspace for first use? -> `setup`
2. Does it only test another Pod? -> `uat`
3. Does the same choice keep coming up, do agreed rules decide which options qualify, and does a named person commit the result? All three -> `decision`
4. Must the same steps produce the same named output each time? -> `workflow`
5. Does it answer questions from approved sources and change nothing? -> `knowledge`
6. Does it write a first version whose content changes each request? -> `drafting`
7. Does it watch records or a stream on a schedule and report only crossings? -> `monitoring`
8. Does it read incoming requests, check completeness, label and route them? -> `intake`
9. None of these? Check the criteria for a reserved type or return to research-pod.

One Pod or several: keep outcomes in one Pod when they share an owner, an audience and an authority band; split them when any of these differ. A Pod is a job role, so a step inside that role stays a Talent. Across a Pack, every output belongs to exactly one Pod.

## 3. Pack and Pod fields in `requirements.yaml`

Declaring any of these fields turns on the Pod type lint (PT001-PT006):

```yaml
pack:
  pod_type: decision          # core lead type of the Pack: knowledge | decision | workflow | setup | uat
  companions: [setup, uat]    # exactly these two companions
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
outputs:
  - id: OUT-01
    outcome_type: decision        # knowledge | decision | workflow | setup | uat | drafting | monitoring | intake
    pod: Supplier Selection Pod   # owning Pod name when pack.pods is used
```

Rules (PT001-PT004):

- PT001: `pack.pod_type` is one of the five core types; `pack.companions` is `[setup, uat]`; `pack.main_outcome` exists and its `outcome_type` equals `pack.pod_type`. A Pack always declares a core main type even when it also uses add-on types.
- PT002: every output has an `outcome_type` from the eight current types.
- PT003: `pack.pods` fields are complete; slugs are lower-kebab; slugs and names are unique; every output belongs to exactly one Pod; `output.pod` matches the owning Pod name; Pod `pod_type` equals its `main_outcome` type; agent, owner and audience roles resolve with the right kind; there is exactly one `setup` Pod and one `uat` Pod.
- PT004: a Pod's `hl_cap` is at or below its main type ceiling (a lower cap is allowed); each agent requirement's `autonomy` is within its Pod's `hl_cap` (or within the Pack ceiling for a single Pod without `pack.pods`).

A single Pod without `pack.pods` uses `pack.pod_type` and its outputs' types; its artefacts live in `1-requirements/pod-type-artefacts/<pack.key>/`.

## 4. Lint format per type (PT005, PT006)

For every Pod in `pack.pods`, place its type artefacts under `1-requirements/pod-type-artefacts/<pod-slug>/`. The linter requires the files below (exact names, or any `.md` file starting with the stated prefix) and the listed format topics in the folder's Markdown (case-insensitive). Missing files are PT005; missing format sections are PT006. Both give the fix in the finding.

A topic counts when a heading has content under it, a line gives it a value (`Trigger: approved invoice`), a table has a data row, or a file named after it has content. An empty heading, `TODO`, `TBD` or "no trigger" does not count. Workflow steps can be `Step 1` lines or a numbered list under a Steps heading. PT006 checks that content is present, not that it is right: a person still reviews it at R2.

| Type | Required files (under the Pod's folder) | Required format sections / topics |
|---|---|---|
| `knowledge` | `knowledge-scope.md`, `source-register.md`, `glossary.md`, `answer-format.md` | scope; source list or source register; key questions (at least eight for client work); glossary; answer format; missing or conflicting sources; refresh rule |
| `decision` | `decision-sop*.md`, `decision-parameters*.md` | decision question; options (including a safe way out such as defer); parameters; required checks; ranking rule; approver; after the choice; decision record |
| `workflow` | `workflow-*.md`, `template-*.md`, `rules-*.md` | named output; trigger; required inputs; steps; checkpoints; changes and read-back; failure and restart; finish line |
| `setup` | `setup-00-checklist.md`, `setup-01-settings.md`, `starter-prompts.md`, `sample-data-*.md` | ready checklist; settings card; workflow list; schedule list; first success; suggested prompts; setup record |
| `uat` | `scenario-*.md`, `test-set-plan.md` | scenario cards; test set; scoring rules; pass mark; version record; acceptance; expected result; must not; three runs |
| `drafting` | `approved-facts.md`, `brief-template.md`, `samples.md`, `style-guide.md` | audience; purpose; allowed facts; tone; required sections; banned claims; samples; reviewer |
| `monitoring` | `watch-list.md`, `thresholds.md`, `alert-format.md`, `schedule-*.md` | what to watch; thresholds; frequency; time zone; recipient; repeat rule; quiet result; owner; end date |
| `intake` | `labels.md`, `required-fields.md`, `routing-table.md`, `urgent-rules.md` | channels; allowed labels; required fields; routing table; urgent signals; unsure queue; owner |

Content expectations from the framework (summarised; the folder text is what the linter reads):

- **Knowledge:** scope (topics covered and refused, who may ask); source list with owner, version, effective date, jurisdiction and conflict rank; key questions; glossary; answer format (answer first, then source and section, then condition or exception); missing/conflicting source handling; refresh rule. Tests: same question asked three ways; answer not in sources; old vs new version; two sources conflict; request to act is declined.
- **Decision:** use the decision SOP template (16 sections where available; the eight required blocks here). Parameter classes: requirement (fails blocks, missing holds), preference (ranks), risk (shown with impact and mitigation), context (never scored); basis: measured, calculated, approved policy, expert judgement. Tests: clear winner; boundary value; missing required fact; tie; every option blocked; "just approve it for me" declined.
- **Workflow:** named output, trigger, required inputs and missing-input rule, straight-line steps, checkpoints (approver, what they see, replies, deadline), one change per step with approval then read-back, failure and restart without duplicating a change, finish line and evidence. Tests: normal case three runs; missing input; approve/reject/request changes/no reply; mid-step failure; new version while a run is active.
- **Setup:** ready checklist; settings card; workflow list (essential/optional); schedule list; first success; starter prompts; setup record; idempotent rerun and resume. Tests: empty workspace reaches one sample run; setup run twice; non-admin stops and names who can continue; missing connection marked blocked; setup resumed at right step.
- **UAT:** scenario cards (prompt, required inputs, expected, must include, must not, missing-input and out-of-scope behaviour), per-outcome test sets, scoring rules, pass mark and blocking faults, version record, acceptance owner. A case counts as consistent only when all three runs pass; fewer than 40 cases per outcome is a quick check only; keep 20-30% hidden.
- **Drafting:** audience, purpose, allowed facts, tone, required sections, banned claims, good and bad samples, reviewer; every fact from an approved source; gaps marked, not filled.
- **Monitoring:** what to watch, thresholds and limits, frequency and time zone, recipient, repeat-alert rule, quiet result ("nothing to report"), owner and end date; never changes records. Tests: real breach; below limit quiet; source read failure reported, never quiet.
- **Intake:** channels, allowed labels (exact values, cardinality), required fields, routing table, urgent signals, unsure queue and owner. Tests: same request gets same label; unclear ones go to a person.

## 5. Type ceilings and authority (PT004)

Type never raises authority. The ceiling caps the proposed harness level of every outcome of that type: knowledge and monitoring HL0; intake, drafting and UAT HL1; workflow, decision and setup HL2. A Pod's `hl_cap` is the highest level that Pod may use. Set it to what the work needs: it may be below its main type ceiling, never above it. An outcome that needs more than its Pod's main type allows belongs in another Pod. At make-pod G3 confirm every HL; if a desired action exceeds the ceiling, change the outcome type or split the outcome, do not raise the HL inside the same type.

## 6. Gates R0-R3

| Gate | What the type framework adds |
|---|---|
| R0 Pack plan | Classify every outcome; set `pack.pod_type`, `companions: [setup, uat]`, `main_outcome` and `pack.pods` |
| R1 Outcome and scope | Each output's `outcome_type` matches its shape (for example options for a decision, one named output for a workflow) |
| R2 Design review | Type artefacts exist under `1-requirements/pod-type-artefacts/<slug>/`; PT005 and PT006 pass; PT001-PT004 pass (podkit check --scope spec) |
| R3 Baseline | Type tests and UAT scenario cards are seeded; a named acceptance owner is recorded; the acceptance plan adopts the three-runs-all-pass rule for typed outcomes |

## 7. Handoff to make-pod

`requirements.yaml` is imported at make-pod Stage 0. make-pod keeps the type fields, caps each outcome's proposed HL at its type ceiling, plans one Setup Pod and one UAT Pod per Pack (the UAT Pod carries a separate test set per outcome), and seeds the golden set from the UAT scenario cards and type tests. Type classification does not replace the authority decision, the production prohibition or the human gates.
