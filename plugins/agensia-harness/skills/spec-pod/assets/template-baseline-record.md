---
artifact: baseline-record
framework: p2a
doc_id: <CLIENT>-<POD>-RP07
baseline: B1
version: "1.0"
status: pending-signature   # pending-signature | baselined | superseded
owner: <delivery lead role>
pod: <pod slug>
commercial_baseline: <B0 agreement reference>
effective: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Requirements Baseline B1 — <pod>

This record identifies the exact versions agreed. Later requests are classified against it (see `cr-log-<slug>.md`).

## Configuration items and manifest

| Item | Document ID | Version | Source file | Signed export | SHA-256 (export) | SHA-256 (source) |
|---|---|---|---|---|---|---|
| PRD | <CLIENT>-<POD>-RP01 | 1.0 | prd-<slug>.md | | | |
| FDS | <CLIENT>-<POD>-RP02 | 1.0 | fds-<slug>.md | | | |
| Output spec | <CLIENT>-<POD>-RP03 | 1.0 | output-spec-<slug>.md | | | |
| Story workflows | <CLIENT>-<POD>-RP04 | 1.0 | story-workflows-<slug>.md | | | |
| Acceptance plan | <CLIENT>-<POD>-RP05 | 1.0 | acceptance-plan-<slug>.md | | | |
| RTM | <CLIENT>-<POD>-RP06 | 1.0 | rtm-<slug>.md | | | |

## Signatures

| Role | Name | Organisation | Date | Method (signature / e-signature / email / minutes) | Evidence reference |
|---|---|---|---|---|---|

Status stays `pending-signature` until every required signatory has an evidence reference.

## Gate R3 checklist

| Check | Result |
|---|---|
| RTM coverage complete | |
| Every AC has positive and negative tests with reference answers | |
| No *must* requirement tagged INF / ASM / WEB / SIM | |
| Thresholds name the golden-set version | |
| No open `[NEEDS CLARIFICATION]` | |
| Manifest hashes recorded | |

## Baseline history

| Baseline version | Date | Reason | CR-IDs | Supersedes |
|---|---|---|---|---|
| 1.0 | | First baseline | — | — |
