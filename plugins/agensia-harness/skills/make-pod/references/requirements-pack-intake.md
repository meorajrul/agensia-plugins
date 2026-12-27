# Requirements pack intake — starting make-pod as Step 3

make-pod is Step 3 of the Pod chain: **research-pod** (discovery brief and confirmed playback) → **spec-pod** (requirements pack and signed baseline B1) → **make-pod** (governed Pod design, G0–G8). Steps 1–2 are **recommended, not required**. When their files exist, read them first and confirm rather than re-capture. When they do not, run make-pod as usual; for an external-client Pod or a builder who is not the owner, mention once that research-pod and spec-pod give the client signed evidence for later change requests, then proceed with the user’s choice.

## Contents

- Project folder intake
- Legacy flat files
  - 1. What to look for
  - 2. Import map
  - 3. Rules on import
  - 4. Deviations and change requests

## Project folder intake

When the working folder is an Agensia Harness Lifecycle project (layout in [project-layout.md](project-layout.md)), import from it directly rather than re-capturing.

1. **Detect** `pod-project.yaml` at the project root. If present, use the project paths it declares. If absent, use [Legacy flat files](#legacy-flat-files).
2. **Read machine sources.** Read `0-research/handoff/research-index.yaml` (generated; never hand-edit it) and `1-requirements/requirements.yaml` directly. Prefer these to the Markdown volumes; the volumes are the human view. Note the research status and the requirements `pack.status` and `pack.version`; a draft or `pending-signature` pack is useful input but not signed evidence.
3. **Map and write** as below. Draft files carry `status: draft` and live in the folder shown.

| Source | make-pod destination | Where it is written | Gate |
|---|---|---|---|
| `roles` (ROLE-###) and `raci` | RACI, role-binding, role catalogue | `2-pod/sipoc-raci.md`, `2-pod/role-binding.md` | G0–G1 |
| `process` (PS-###) | Stage 0 activity table (columns below) | `2-pod/process.md` | G0 |
| `stories` and `outputs` | Outcome candidates (one per named output) | `2-pod/agent-spec.md` (Outcomes); on Agensia `2-pod/pod-spec.md` | G2 |
| `requirements` of type AG, HC, DR, IR and `permissions` | Harness inputs; one control verification row per enforcing control | `2-pod/harness.md` | G3–G4 |
| `decisions` (DT-##) | Decision rules per outcome | `2-pod/knowledge/`; on Agensia `2-pod/ontology/ontology-<outcome>.md` Part 3 | G5–G6 |
| `tests` (TC-###) | Golden seeds, sorted by stratum | `3-verify/goldens/goldens-<outcome>.md` | G7 |
| `kpis` | Draft owner goal (signed at G7, not inherited) | `3-verify/goldens/goldens-<outcome>.md` | G7 |
| FM-### in the research index | Guides and sensors register: each FM gets at least one guide and one sensor | `2-pod/harness.md` | G3–G6 |
| Story cards (`stories/st-###.md`) | Workflow registry: one Workflow per repeatable named output | `2-pod/workflows/workflows.yaml` | G6, G8 |
| Upload-set sources | Flat upload set (no subfolders, no diagrams) | `2-pod/upload/` | G6 |
| Baseline record, CR log | Pod Contract references | `4-operate/pod-contract.md` | G8 |

Other make-pod outputs go to `3-verify/` (runs, verification log), `4-operate/` (pod contract, trace ledger) and `5-evolve/` (steering log, HL history).

**Process (PS) to Stage 0 activity table:**

| PS field | Activity column |
|---|---|
| `id` | Activity id (kept; extend with make-pod ids, never renumber) |
| `name` | Name |
| `bpmn_type` | BPMN type |
| `lane` (ROLE-###) | Lane (use the role name) |
| `systems` | Systems |
| `data` (DR-###) | Data |
| `decision` (DT-##) | Decision rule |
| `hl` with `hl_status: proposed` | Proposed HL, decided at G3 |
| `escalate_to` | Escalate to |
| `evidence` | Evidence |

**Checks.** Run `python3 -I <skill-dir>/scripts/podkit.py check <project> --scope pod` before G6 and again before G8. A clean check is not approval; read the findings. Resolve workflow integrity (P001, P002), flat upload set (P003), ETCLOVG and register coverage (P005) and gate order (P006) before asking for the gate.

The [rules on import](#3-rules-on-import) apply equally to project imports: IDs are kept, WEB and SIM are treated as INF, HLs arrive proposed, the owner goal is signed at G7, and deviations from a baselined requirement become change requests. The G8 Pod Contract is design baseline B2.

## Legacy flat files

The flat-file layout below is still recognised when no `pod-project.yaml` exists.

## 1. What to look for

| File | From | Status that matters |
|---|---|---|
| `discovery-brief-<slug>.md`, `discovery-playback-<slug>.md` | research-pod | `confirmed` (Gate D3) or draft |
| `prd-`, `fds-`, `output-spec-`, `story-workflows-`, `acceptance-plan-`, `rtm-<slug>.md` | spec-pod | `baselined`, `agreed` or draft |
| `baseline-<slug>.md`, `cr-log-<slug>.md` | spec-pod | `baselined` or `pending-signature` |

Record in the Pod spec frontmatter which versions were read (`discovery_brief`, `requirements_baseline`). A draft or `pending-signature` pack is useful input but is not signed evidence; say so.

## 2. Import map

| Pack item | make-pod destination | Gate |
|---|---|---|
| PRD problem, NEEDs, KPIs, sponsor, owner | Pod Charter | G0 |
| FDS to-be activity table (make-pod column order) | Stage 0 activity table | G0 |
| FDS SIPOC and RACI | SIPOC + RACI | G0–G1 |
| FDS data and integrations | Data and connector catalogue | G0, G3 |
| PRD stories with named outputs | Outcome candidates | G2 |
| FDS role-permission matrix, proposed HLs | Harness inputs and HL proposals | G3 |
| FDS checkpoints and escalation | Escalation, human decision routes, Desk candidates | G4 |
| Output specs, templates, golden samples | Promise-to-source check, template registry, layout sources | G2, G6 |
| Story-workflow cards | Saved Workflow specifications | G6, G8 |
| Eval packs and acceptance plan | Golden-set seeds; draft owner goal | G7 |
| RTM REQ rows | Requirements register (keep IDs and tags) | All |
| Baseline record and CR log | Pod Contract references | G8 |

## 3. Rules on import

- Do not re-ask what the pack states; play it back at the gate for confirmation.
- Provenance tags carry over. Treat `WEB` and `SIM` as `INF`: they cannot pass a gate on a *must* item.
- Harness levels arrive "proposed — confirm". G3 still decides each one by name.
- The owner goal is signed at G7, not inherited from the acceptance plan.
- Diagrams in the pack are human reference; never add them to the ontology upload set.
- Add make-pod IDs (skills, outcomes, golden cases) to the RTM design and test columns so the trace stays complete.
- The G8 Pod Contract becomes design baseline B2 and cites the B1 version it implements.

## 4. Deviations and change requests

If a design choice at any gate departs from a baselined requirement (a different output, an extra Talent, a higher authority, a new source), stop that item and raise it as a change request using spec-pod’s change control: log, classify against the baseline, trace impact, record the decision with evidence. Continue independent work meanwhile. A deviation from a draft pack is simply a revision of the draft.
