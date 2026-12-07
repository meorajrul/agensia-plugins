# Requirements pack intake — starting make-pod as Step 3

make-pod is Step 3 of the Pod chain: **research-pod** (discovery brief and confirmed playback) → **spec-pod** (requirements pack and signed baseline B1) → **make-pod** (governed Pod design, G0–G8). Steps 1–2 are **recommended, not required**. When their files exist, read them first and confirm rather than re-capture. When they do not, run make-pod as usual; for an external-client Pod or a builder who is not the owner, mention once that research-pod and spec-pod give the client signed evidence for later change requests, then proceed with the user’s choice.

## Contents

- 1. What to look for
- 2. Import map
- 3. Rules on import
- 4. Deviations and change requests

## 1. What to look for

| File | From | Status that matters |
|---|---|---|
| `discovery-brief-<slug>.md`, `discovery-playback-<slug>.md` | research-pod | `confirmed` (Gate D2) or draft |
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
