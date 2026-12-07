---
artifact: validation-log
project: <project-key>
status: open              # open | complete
updated: <YYYY-MM-DD>
---

<!-- Project path: 0-research/playback/validation-log.md. Append-only: add rows, never edit past ones; a changed answer is a new row that supersedes the earlier one by reference.
     One row per item presented in the playback. A provenance or commitment upgrade is allowed only for an item the client explicitly confirmed (or revised, in the revised form).
     No reply is `outstanding`, never `confirmed`. -->

# Validation log

Records the client's answer to each item presented in the playback. Feeds gate D3: every item has a recorded reply, and no must-level item rests only on `INF`, `ASM`, `WEB` or `SIM`.

```mermaid
flowchart LR
  P["Item presented (CLM, NEED, CON, KPI, DIR)"] --> R{"Client reply"}
  R -->|confirmed| C["status: confirmed; commitment may rise"]
  R -->|revised| V["new or revised item; old one superseded"]
  R -->|rejected| X["status: contradicted or superseded; reason recorded"]
  R -->|no reply| O["status: outstanding"]
```
*Figure 1 — What each reply does to the register.*

## Log

| Item | Playback | Decision (confirmed / revised / rejected / outstanding) | By (role) | Date | Evidence ref (email id, minutes ref, signed copy) | Revision or reason | Register updated |
|---|---|---|---|---|---|---|---|
| CLM-014 | <YYYYMMDD-playback> | confirmed | Process owner | <YYYY-MM-DD> | <ref> | | status set to confirmed |

## Summary

| Decision | Count |
|---|---|
| confirmed | |
| revised | |
| rejected | |
| outstanding | |

## Direction chosen

| Direction | Chosen by (role) | Date | Evidence ref | Provenance updated to |
|---|---|---|---|---|
