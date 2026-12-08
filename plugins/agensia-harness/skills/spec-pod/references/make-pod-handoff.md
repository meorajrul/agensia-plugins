# Handoff to make-pod (Step 3)

The B1 baseline is the input to make-pod, not a replacement for it. make-pod still runs every gate. With a pack, Stage 0 **confirms** existing material instead of capturing it from scratch. The import reads `1-requirements/requirements.yaml` by section; the volumes are the human view of the same data.

## Contents

- Mapping by YAML section
- Mapping by volume
- Rules on import

## Mapping by YAML section

| `requirements.yaml` section | make-pod destination | Gate |
|---|---|---|
| `pack`, `needs`, `kpis`, `scope` | Pod Charter drivers, goals, owner, stakeholders, exclusions | G0 |
| `roles`, `raci` | SIPOC and RACI (`sipoc-raci.md`) and the role-binding source (roles only; holders are bound in make-pod) | G0–G1 |
| `process` | Stage 0 activity table (the PS IDs become activity IDs; the columns match make-pod's import order) | G0 |
| `stories` + `outputs` | Outcome candidates (one named output each) and the Workflow registry (`workflows.yaml`: `stories`, `output`) | G2, G6 |
| `requirements` type AG, `process` HL values | Harness-level proposals (still "proposed — confirm") | G3 (decided there) |
| `requirements` type HC, `process` escalations | Escalation table, human decision routes, decision-service candidates (Decision Desk on Agensia); approval steps in workflows (`human_request` tasks on Agensia) | G4, G6 |
| `permissions`, `requirements` type IR and DR | Role-permission verification, connector catalogue and scopes, control verification (each `enforced_by` becomes a control to prove) | G3, G6 |
| `decisions` | Decision tables in knowledge packs (ontology packs on Agensia) | G2, G6 |
| `tests` | Golden-set seeds across the five strata (positive and negative cases); draft of the owner goal | G7 |
| `requirements` types NFR, SEC, CMP | Harness spec constraints and target-platform pre-check inputs | G3, G7 |
| Failure modes (`FM-###`) from the research index | Guides and sensors in the harness spec (every FM maps to at least one guide and one sensor) | G3 |
| `risks`, `assumptions`, `open_questions` | Pod spec risk and open-question registers | All |
| `signoff`, baseline receipt | Pod Contract references; change classification | G8 onward |

## Mapping by volume

| Pack volume | make-pod destination | Gate |
|---|---|---|
| RP-01 problem, needs, KPIs, sponsor and owner | Pod Charter drivers, goals, owner, stakeholders | G0 |
| RP-01 epics and stories with named outputs | Outcome candidates (one named output each) | G2 |
| RP-02 role catalogue, RACI, permissions, authority | `sipoc-raci.md`, role binding, harness spec inputs, HL proposals | G0–G3 |
| RP-03 activity table (exact columns), swimlane | Stage 0 activity table | G0 |
| RP-03 data and integrations | Data and connector catalogue | G0, G3 |
| RP-03 checkpoints and escalation | Escalation table, human decision routes, decision-service candidates | G4 |
| RP-04 output specs, templates, golden samples | Promise-to-source check; Workflow template registry; knowledge-pack report-layout sources | G2, G6 |
| RP-05 story cards | Saved Workflow specifications (task kinds, gates, receipts) | G6, G8 |
| RP-06 acceptance plan and test cases | Golden-set seeds across five strata; draft owner goal | G7 |
| RP-07 traceability | Pod spec requirements register (IDs and tags carry over) | All |
| RP-08 baseline record and CR log | Pod Contract references; change classification | G8 onward |

Diagrams in `1-requirements/diagrams/` are human reference. They are not copied into the platform's upload or knowledge set (on Agensia, `2-pod/upload/`), and the platform never receives them.

## Rules on import

- Keep IDs. make-pod adds its own (`WF-###`, `GS-###`, golden and run IDs) and links them back to `ST-`, `FR-`, `AG-`, `HC-` and `TC-` IDs.
- Provenance tags carry over. `WEB` and `SIM` are treated as `INF` at make-pod gates.
- Every harness level arrives "proposed — confirm". G3 is still the authority decision.
- The owner goal is signed at make-pod G7; it is not inherited from RP-06.
- Any make-pod design choice that departs from a baselined requirement is raised as a change request (classification and impact per `references/baseline-and-change-control.md`) before the gate passes.
- make-pod's G8 Pod Contract becomes baseline B2 and cites the B1 baseline version.
- Legacy packs (flat `prd-<slug>.md`, `fds-<slug>.md` and similar) are still accepted: read them as the human view and build or ask for the YAML before relying on automated checks.
