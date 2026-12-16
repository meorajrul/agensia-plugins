---
doc_id: <CLIENT>-<POD>-RP08
title: Requirements Baseline B1 — <pod>
artifact: baseline-record
version: 1.0.0
status: pending-signature   # pending-signature | baselined | superseded
owner: <delivery lead role>
client: <client>
pod: <pod slug>
gate: R3
updated: <YYYY-MM-DD>
glance:
  - {label: Baseline, value: "B1 v<x.y.z>"}
  - {label: Signatures, value: "<n> of <n>"}
  - {label: Files fingerprinted, value: "<n>"}
  - {label: Status, value: pending-signature}
---

# Requirements Baseline B1 — <pod>

> **At a glance**
> What: the exact version of the requirements pack that both parties agreed, with its fingerprints and signature evidence.
> For whom: delivery lead, process owner, the client's authorised signatories.
> Status: `pending-signature` until every required signatory has an evidence reference.
> Later requests are classified against this record (see `5-evolve/cr-log.md`).

## Document control

| Version | Date | Change | CR | Author role | Approver role |
|---|---|---|---|---|---|
| 1.0.0 | | First baseline | — | | |

## 1. Baseline receipt (from `podkit baseline`)

```mermaid
flowchart LR
  CHK["check --scope spec --strict<br/>no blocking findings"] --> REV["Human review and sign-off"]
  REV --> BASE["podkit baseline --version x.y.z"]
  BASE --> SNAP["_versions/vx.y.z/ + receipt.sha256"]
  REV -. no signature evidence .-> PEND["pending-signature"]
```

*Figure 1 — Baseline path: a clean check is a precondition, never the approval; without signature evidence the baseline is written as pending-signature.*

| Field | Value |
|---|---|
| Baseline version | v<x.y.z> |
| Snapshot folder | `1-requirements/_versions/v<x.y.z>/` |
| Receipt file | `receipt.sha256` |
| SHA-256 of normalised `requirements.yaml` | |
| Check run | `check --scope spec --strict` on <date>, result: <no blocking findings | waived items listed> |
| Commercial baseline (B0) reference | <agreement reference> |
| Effective date | |

## 2. Configuration items

| Item | Document ID | Version | Source file | Signed export | SHA-256 (export) | SHA-256 (source, from receipt) |
|---|---|---|---|---|---|---|
| Requirements source | <CLIENT>-<POD> | | `requirements.yaml` | n/a | n/a | |
| PRD (RP-01) | <CLIENT>-<POD>-RP01 | | `prd.md` | | | |
| User & role matrix (RP-02) | <CLIENT>-<POD>-RP02 | | `user-matrix.md` | | | |
| FDS (RP-03) | <CLIENT>-<POD>-RP03 | | `fds.md` | | | |
| Output specs (RP-04) | <CLIENT>-<POD>-RP04 | | `output-specs.md` | | | |
| Story cards (RP-05) | <CLIENT>-<POD>-RP05 | | `stories/` | | | |
| Acceptance plan (RP-06) | <CLIENT>-<POD>-RP06 | | `acceptance-plan.md` | | | |
| Traceability (RP-07) | <CLIENT>-<POD>-RP07 | | `traceability.md` | | | |

## 3. Signatures

| Role | Name | Organisation | Date | Method (signature / e-signature / email / minutes) | Evidence reference |
|---|---|---|---|---|---|

Signature evidence is a reference (signed PDF ID, email message ID, minutes reference) to the signed export, which is the baseline evidence. Status stays `pending-signature` until every required signatory has one. Never record a signature that did not happen.

## 4. Gate R3 checklist

| Check | Result | Evidence |
|---|---|---|
| Strict spec check has no blocking findings (or each finding is waived, with approver and expiry) | | |
| Traceability coverage complete | | |
| Every acceptance criterion has positive and negative tests with reference answers | | |
| No *must* requirement tagged INF / ASM / WEB / SIM | | |
| Thresholds name the golden-set version | | |
| No open `[NEEDS CLARIFICATION]` or blocking open question | | |
| Signed exports hashed; receipt stored | | |

A clean check does not replace the human decision to baseline.

## 5. Baseline history and change log

| Baseline version | Date | Reason | CR-IDs | Supersedes | Diff report |
|---|---|---|---|---|---|
| 1.0.0 | | First baseline | — | — | — |

The change-request log is `5-evolve/cr-log.md`; each CR is a file in `5-evolve/change-requests/`.

## Open items

| ID | Item | Owner | Due | Blocking | Status |
|---|---|---|---|---|---|

## Approval

| Role | Name | Organisation | Date | Method and evidence reference |
|---|---|---|---|---|
