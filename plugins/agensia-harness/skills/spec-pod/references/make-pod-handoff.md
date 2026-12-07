# Handoff to make-pod (Step 3)

The B1 baseline is the input to make-pod, not a replacement for it. make-pod still runs every gate. With a pack, Stage 0 **confirms** existing material instead of capturing it from scratch.

## Mapping

| Pack item | make-pod destination | Gate |
|---|---|---|
| RP-01 problem, NEEDs, KPIs, sponsor and owner | Pod Charter drivers, goals, owner, stakeholders | G0 |
| RP-01 epics and stories with named outputs | Outcome candidates (one named output each) | G2 |
| RP-02 to-be activity table (exact columns) | Stage 0 activity table | G0 |
| RP-02 SIPOC and RACI | `sipoc-raci-<slug>.md` | G0–G1 |
| RP-02 data and integrations | Data and connector catalogue | G0, G3 |
| RP-02 role-permission matrix and proposed HLs | Harness spec inputs; HL proposals | G3 (decided there) |
| RP-02 escalation and checkpoints | Escalation table, human decision routes, Decision Desk candidates | G4 |
| RP-03 output specs, templates, golden samples | Promise-to-source check; Workflow template registry; ontology report-layout sources | G2, G6 |
| RP-04 story-workflow cards | Saved Workflow specifications (task kinds, gates, receipts) | G6, G8 |
| RP-04 eval packs and RP-05 acceptance plan | Golden-set seeds across five strata; draft owner goal | G7 |
| RP-06 REQ rows (with tags) | Pod spec requirements register | All |
| RP-07 baseline record and CR log | Pod Contract references; change classification | G8 onward |

## Rules on import

- Keep IDs. make-pod adds its own (skill, outcome, golden case IDs) and links them in the RTM `DESIGN` and `TEST` columns.
- Provenance tags carry over. `WEB` and `SIM` are treated as `INF` at make-pod gates.
- Every harness level arrives "proposed — confirm". G3 is still the authority decision.
- The owner goal is signed at make-pod G7; it is not inherited from RP-05.
- Any make-pod design choice that departs from a baselined requirement is raised as a change request (classification and impact per `baseline-and-change-control.md`) before the gate passes.
- make-pod’s G8 Pod Contract becomes baseline B2 and cites the B1 baseline version.
