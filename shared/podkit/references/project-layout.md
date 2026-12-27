# Pod project layout

Shared reference for `research-pod`, `spec-pod` and `make-pod`. Every new Pod project (the governed agent you design: a Pod on Agensia; an agent, assistant or GPT elsewhere) gets the same folder, so any builder, reviewer or agent can find any artefact without asking. The folders follow the six phases of the Agensia Harness Lifecycle (`harness-lifecycle.md`), which is platform-neutral. Phases 0, 1, 3, 4 and 5 are identical on every platform; only the contents of `2-pod/` vary by profile.

## Contents

- 1. Where the project lives
- 2. Create it
- 3. The tree
- 3a. Project folder by profile
- 4. Rules
- 5. ID scheme
- 6. Which skill writes where
- 7. Existing projects and legacy flat files
- 8. podkit commands

## 1. Where the project lives

The project root is the **one home of the thing it serves** (a Pod, a client engagement or a deal). Resolve it through the workspace's output placement contract or folder router when one exists; otherwise ask the user. Never default to a drafts or scratch folder. Files that local rules make mandatory for every Pod home (for example a scoping note or listing file) sit at the project root beside `README.md`; they do not replace the phase folders.

## 2. Create it

The first skill that runs for a new project creates the folder:

```sh
python3 -I <skill-dir>/scripts/podkit.py init <project-root> --key <pod-slug> --title "<Pod title>" --client "<client>" --tier silver --owner-role "<accountable role>" --platform generic
```

`--platform` is one of `generic` (default), `agensia`, `claude-agent-sdk`, `openai-agents`, `chatgpt`; it is recorded as `project.platform` in `pod-project.yaml` and selects the `2-pod/` contents (section 3a). Ask which platform at G0; if unknown, use `generic` and convert later.

`scripts/` is relative to the skill directory; `<project-root>` is relative to the user's workspace. `init` never overwrites: it refuses when `pod-project.yaml` already exists and skips any existing file. Without a shell, create the same tree by hand and say so.

## 3. The tree

```
<project-root>/
├── README.md                 status board, gates, counts, reading order (generated block)
├── pod-project.yaml          manifest: key, client, tier, owner role, gate status, baselines
├── 0-research/               Phase 0 · research-pod · gates D0–D3
│   ├── research-brief.md     research questions, scope, plan, benchmark outline
│   ├── research-log.md       append-only log and resume point
│   ├── inputs/               raw material, never edited
│   │   ├── user-research/    the consultant's own interviews, surveys, observations
│   │   ├── meetings/         YYYYMMDD-<slug>/ meeting record, transcript, notes
│   │   ├── client-docs/      documents and data as received
│   │   └── web-captures/     snapshot of every cited web page
│   ├── sources/              source-register.md (SRC-*)
│   ├── evidence/             evidence-register.md (EV), claims.md (CLM), tensions.md (TEN),
│   │                         stakeholders.md (P, STK), glossary.md, open-questions.md (OQ)
│   ├── benchmark/            outline.yaml, fields.yaml, selection-rationale.md,
│   │                         items/BMK-###-<slug>.md, benchmark-matrix.md (generated)
│   ├── synthesis/            problem-map.md, harnessability.md, failure-modes.md (FM),
│   │                         prd-inputs.md (NEED, CON, KPI, RSK, ASM, DEC), findings.md
│   ├── ideation/             directions.md (DIR-A to DIR-C), _concepts/ (rejected, with reason)
│   ├── playback/             discovery-brief.md, YYYYMMDD-playback.md, validation-log.md
│   └── handoff/              research-index.yaml (generated: every citable ID)
├── 1-requirements/           Phase 1 · spec-pod · gates R0–R3
│   ├── requirements.yaml     canonical source of every requirement, role, step and test
│   ├── prd.md                RP-01 Pod Requirements Document
│   ├── user-matrix.md        RP-02 User and Role Matrix
│   ├── fds.md                RP-03 Functional Design Specification
│   ├── pod-type-artefacts/   one folder per typed Pod (`podkit starter` creates the files)
│   ├── output-specs.md       RP-04 expected-output specifications
│   ├── stories/              RP-05 one story-workflow card per file (st-001.md …)
│   ├── acceptance-plan.md    RP-06
│   ├── traceability.md       RP-07 (generated)
│   ├── baseline/             RP-08 baseline-record.md and signature evidence references
│   ├── diagrams/             diagram sources and renders (human reference only)
│   ├── CHANGELOG.md
│   ├── _versions/            frozen baselines vX.Y.Z/ with receipt.sha256
│   └── _build/               check reports and diffs
├── 2-pod/                    Phase 2 · make-pod · gates G0–G6
│   ├── harness.md            all profiles: ETCLOVG harness spec
│   ├── workflows/            all profiles: workflows.yaml registry (+ wf-###-<slug>.md when long)
│   ├── knowledge/            all profiles: knowledge packs (authoring view)
│   ├── adapters/<profile>/   all profiles: generated platform configuration
│   ├── process.md, pod-charter.md, sipoc-raci.md, data-connector.md, role-binding.md
│   │                         consultant files (see 3a)
│   ├── agent-spec.md, instructions.md, capabilities/, tools-and-permissions.yaml,
│   │   environments.yaml     generic, claude-agent-sdk, openai-agents, chatgpt profiles
│   ├── pod-spec.md           Agensia profile
│   ├── ontology/             Agensia profile: ontology-<outcome>.md packs (Agensia name for knowledge packs)
│   ├── upload/               Agensia profile: the flat upload set, exactly as uploaded
│   └── platform-fields.json  Agensia profile: paste-ready values for the four creation steps
├── 3-verify/                 Phase 3 · make-pod G7
│   ├── goldens/              goldens-<outcome>.md
│   ├── runs/                 YYYYMMDD-<run>.md run records
│   └── verification-log.md   append-only results with evidence
├── 4-operate/                Phase 4 · make-pod G8 and handoff
│   └── pod-contract.md (B2), deployment-handoff.md, operating-playbook.md, trace-ledger.md
├── 5-evolve/                 Phase 5 · change and learning
│   └── cr-log.md, change-requests/CR-###.md, steering-log.md, hl-history.md
└── handover/                 rendered human handover (handover.html, Word or PDF exports)
```

## 3a. Project folder by profile

`2-pod/` always holds `harness.md`, `workflows/workflows.yaml`, `knowledge/` (the authoring view of knowledge packs) and `adapters/` (generated platform configuration, one subfolder per profile). The rest depends on `project.platform` in `pod-project.yaml`:

| Profile (`project.platform`) | Also in `2-pod/` |
|---|---|
| `generic`, `claude-agent-sdk`, `openai-agents`, `chatgpt` | `agent-spec.md`, `instructions.md`, `capabilities/`, `tools-and-permissions.yaml`, `environments.yaml` |
| `agensia` | `pod-spec.md`, `ontology/` (the Agensia name for knowledge packs; `knowledge/` may stay empty), `upload/` (flat), `platform-fields.json`, and the consultant files as before (`process.md`, `pod-charter.md`, `sipoc-raci.md`, `data-connector.md`, `role-binding.md`) |

`upload/`, `ontology/`, `pod-spec.md` and `platform-fields.json` are Agensia profile artefacts: do not create them for another platform unless that platform ingests the same flat set. Adapter files under `adapters/<profile>/` are generated from the neutral files; edit the sources, not the adapter. Profile detail is in make-pod's `references/platform-profiles.md` and the profile reference files.

## 4. Rules

1. **Raw is read-only.** `0-research/inputs/` holds material as received. Normalised copies (numbered transcript lines, extracted text) sit beside the original. Never edit a raw file.
2. **One visible version per folder.** A superseded version moves to `_versions/` in the same step. Unselected options go to `_concepts/`. Check reports, renders and diffs go to `_build/`.
3. **Generated means generated.** `research-index.yaml`, `benchmark-matrix.md`, `traceability.md` and every `<!-- BEGIN GENERATED:… -->` block are rebuilt by `podkit`; edit the source registers or `requirements.yaml` instead. A hand edit inside a generated block fails the drift check.
4. **The flat rule is scoped.** It applies to the Agensia upload set (`2-pod/upload/`) and to any other platform that ingests a flat file set: those files, and every file reference inside them, must use bare, unique filenames with no folders. Project documents may link with project-relative paths.
5. **Diagrams never upload.** Files in `diagrams/` and any rendered picture are human reference only, whatever the platform.
6. **Names.** Lower-kebab-case; dated files start `YYYYMMDD-`; never `final`, `copy` or `new` in a name. Document identity lives in frontmatter (`doc_id`, `version`), not in the filename.
7. **Secrets and restricted data.** Never copy credentials into the project. Record classification for client documents and data; keep restricted material where the client's rules require.

## 5. ID scheme

IDs are unique across the whole project, zero-padded, never reused and never renumbered. A superseded item keeps its ID, with `status: superseded` and `superseded_by`.

| Phase | Prefixes |
|---|---|
| 0 research | `SRC-UR` `SRC-MTG` `SRC-DOC` `SRC-WEB` `SRC-INT` · `P` `STK` · `RQ` · `EV` · `CLM` · `TEN` · `OQ` · `BMK` `PAT` · `FM` · `NEED` `CON` `KPI` `RSK` `ASM` `DEC` · `DIR-A..C` |
| 1 requirements | `ROLE` · `PS` · `EP` · `ST` · `OUT` · `DT` · `FR` `AG` `HC` `DR` `IR` `NFR` `SEC` `CMP` · `OOS` · `AC-<REQ>-##` · `TC` · `CR` |
| 2–5 Pod | `WF` (tasks `WF-###-T#`) · `GS` · `RUN-YYYYMMDD-##` · `STR` · make-pod skill, outcome and golden-set IDs |

Trace chain: `SRC@locator → EV → CLM → NEED/CON/KPI → FR/AG/HC… → AC → TC → WF/capability/knowledge pack → RUN`.

## 6. Which skill writes where

| Skill | Writes | Reads |
|---|---|---|
| research-pod | `0-research/`, root README status | user inputs |
| spec-pod | `1-requirements/`, `5-evolve/` change requests, `handover/` | `0-research/handoff/research-index.yaml` and registers |
| make-pod | `2-pod/`, `3-verify/`, `4-operate/`, `5-evolve/`, `handover/` | `requirements.yaml`, research index, story cards |

Update gate status in `pod-project.yaml` only after an explicit gate approval, with date and approver role.

## 7. Existing projects and legacy flat files

- A project folder with a different layout: do not move files without the user's approval. Map existing files to the phases in a short table, then create only the missing folders.
- Legacy flat files from earlier versions (`discovery-brief-<slug>.md`, `prd-<slug>.md`, `fds-<slug>.md`, `rtm-<slug>.md`, `baseline-<slug>.md`, `cr-log-<slug>.md`) remain valid inputs. Import them; offer to migrate.

## 8. podkit commands

| Command | Use |
|---|---|
| `init` | Create the project folder (section 2) |
| `init <root> --lite --key <slug> --title <t>` | Create a Lite project: one page and 20 tests for a small, low-risk assistant. Check it with `--scope lite` |
| `status <root> [--write]` | Phase, gates, counts, latest checks and the next step; `--write` refreshes the README status block |
| `index <root>` | Build `research-index.yaml` and the benchmark matrix from the research registers |
| `check <root> --scope research\|spec\|pod\|all\|lite [--strict] [--json] [--only PT]` | Validators with stable codes and a fix for each finding. `--only PT` shows one group of rules for a partial draft and counts the rest. A clean check is not approval. |
| `generate <root>` | Rebuild generated tables and Mermaid diagrams from `requirements.yaml` |
| `starter <root> [--pod <slug>] [--dry-run]` | Create the missing type files of each Pod with their fixed headings. Never overwrites a file. |
| `baseline <root> --version X.Y.Z` | Freeze the requirements pack with SHA-256 receipts |
| `diff <root> --from X.Y.Z` | ID-level change and impact report against a baseline |
| `handover <root>` | Build the single-file HTML handover from the project's documents |

All commands need Python 3.10+. A YAML reader is bundled, so PyYAML is optional. If a command cannot run, do the step by hand and record that the check was not run.
