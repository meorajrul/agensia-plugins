---
doc_id: <CLIENT>-<POD>-PLAN
title: Requirements Pack Plan — <pod>
artifact: requirements-pack-plan
version: 0.1.0-draft
status: draft            # draft | agreed
owner: <delivery lead role>
client: <client>
pod: <pod slug>
gate: R0
updated: <YYYY-MM-DD>
glance:
  - {label: Tier, value: "<bronze | silver | gold>"}
  - {label: Volumes, value: "<n> of 8"}
  - {label: Signatory roles, value: "<n>"}
  - {label: Research index, value: "<ready-for-prd | none>"}
---

# Requirements Pack Plan — <pod>

> **At a glance**
> What: which volumes this pack contains, who signs what, and how large a change has to be before it is major.
> For whom: delivery lead, process owner, sponsor.
> Status: <draft | agreed> at gate R0. Tier <tier> because <reason>.
> Source of truth for requirements: `1-requirements/requirements.yaml`.

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 0.1.0-draft | | First draft | — | | |

## 1. Tier and reason

Expected highest harness level: <HLn (proposed — confirm)>. Client type: <internal | external>. Regulatory context: <none | named instruments>. Tier: <Bronze | Silver | Gold> because <reason>.

| Tier | When | Volumes |
|---|---|---|
| Bronze | Internal, expected HL0–HL1 | RP-01 lite, RP-02, RP-03 (swimlane, activity table), RP-05 lite, RP-07, RP-08 |
| Silver | External client, or any HL2 step | All eight |
| Gold | HL3+ track, regulated, public sector | All eight plus the regulated annex in RP-03 |

## 2. Volumes and document IDs

```mermaid
flowchart LR
  Y["requirements.yaml<br/>canonical source"] --> P1["RP-01 PRD"]
  Y --> P2["RP-02 User and role matrix"]
  Y --> P3["RP-03 FDS"]
  Y --> P4["RP-04 Output specs"]
  Y --> P5["RP-05 Story cards"]
  Y --> P6["RP-06 Acceptance plan"]
  Y --> P7["RP-07 Traceability"]
  P1 & P2 & P3 & P4 & P5 & P6 & P7 --> P8["RP-08 Baseline record and CR log"]
```

*Figure 1 — Volumes of the pack: one canonical source, generated and written views, one baseline record.*

| Vol | Document ID | File (under `1-requirements/`) | Included | Signatory roles |
|---|---|---|---|---|
| RP-01 PRD | <CLIENT>-<POD>-RP01 | `prd.md` | yes | Sponsor, process owner |
| RP-02 User & role matrix | <CLIENT>-<POD>-RP02 | `user-matrix.md` | yes | Process owner, client IT/security |
| RP-03 FDS | <CLIENT>-<POD>-RP03 | `fds.md` | yes | Process owner, client IT/security |
| RP-04 Output specs | <CLIENT>-<POD>-RP04 | `output-specs.md` | | Process owner |
| RP-05 Story cards | <CLIENT>-<POD>-RP05 | `stories/st-###.md` | | Process owner |
| RP-06 Acceptance plan | <CLIENT>-<POD>-RP06 | `acceptance-plan.md` | | Acceptance authority |
| RP-07 Traceability | <CLIENT>-<POD>-RP07 | `traceability.md` (generated) | yes | Delivery lead |
| RP-08 Baseline record + CR log | <CLIENT>-<POD>-RP08 | `baseline/baseline-record.md`; `5-evolve/cr-log.md` | yes | Both parties |

## 3. Signatories as authorised in the commercial agreement

| Role | Organisation | Signs | Authority source (clause or letter) |
|---|---|---|---|

## 4. Thresholds

| Topic | Threshold |
|---|---|
| Minor change | No change to acceptance rules, authority, data handling or milestones; effort at most <n> person-days |
| Major change | Anything else; any harness-level increase; a withdrawn or meaning-changed approved requirement; a moved scope boundary |
| Clarification tolerance | At most <n> hours per item |
| Acceptance thresholds | Agreed at gate R3 in RP-06 |

## 5. Engagement-framework crosswalk (if the workspace runs one)

| Pack volume | Framework artefact code and template | Which one is filled |
|---|---|---|

## 6. Project folder paths

Paths are relative to the project root (created by `podkit init`; resolve the root through the workspace placement contract when present, otherwise ask).

| Item | Path |
|---|---|
| Canonical source | `1-requirements/requirements.yaml` |
| Volumes | `1-requirements/prd.md`, `user-matrix.md`, `fds.md`, `output-specs.md`, `stories/`, `acceptance-plan.md`, `traceability.md` |
| Diagrams (sources and renders) | `1-requirements/diagrams/` |
| Baseline record and snapshots | `1-requirements/baseline/`, `1-requirements/_versions/` |
| Check and diff reports | `1-requirements/_build/` |
| Change requests | `5-evolve/change-requests/`, log `5-evolve/cr-log.md` |
| Handover pack | `handover/handover.html` (Word / PDF on request) |

Client copies: <Word | PDF | HTML>, brand guideline: <selected guideline>.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
