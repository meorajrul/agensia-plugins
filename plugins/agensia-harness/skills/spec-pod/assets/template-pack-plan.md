---
artifact: requirements-pack-plan
framework: p2a
version: "0.1"
status: draft
owner: <delivery lead role>
client: <client>
pod: <pod slug>
discovery_brief: discovery-brief-<slug>.md
tier: <bronze | silver | gold>
gates: {R0: open, R1: open, R2: open, R3: open}
updated: <YYYY-MM-DD>
---

# Requirements Pack Plan — <pod>

## Tier and reason

Expected highest harness level: <HLn (proposed)>. Client type: <internal | external>. Regulatory context: <none | named instruments>. Tier: <Bronze | Silver | Gold> because <reason>.

## Volumes

| Vol | Document ID | File | Included | Signatory roles |
|---|---|---|---|---|
| RP-01 PRD | <CLIENT>-<POD>-RP01 | prd-<slug>.md | yes | Sponsor, process owner |
| RP-02 FDS | <CLIENT>-<POD>-RP02 | fds-<slug>.md | yes | Process owner, client IT/security |
| RP-03 Output spec | <CLIENT>-<POD>-RP03 | output-spec-<slug>.md | | Process owner |
| RP-04 Story workflows | <CLIENT>-<POD>-RP04 | story-workflows-<slug>.md | | Process owner |
| RP-05 Acceptance plan | <CLIENT>-<POD>-RP05 | acceptance-plan-<slug>.md | | Acceptance authority |
| RP-06 RTM | <CLIENT>-<POD>-RP06 | rtm-<slug>.md | yes | Delivery lead |
| RP-07 Baseline and CR log | <CLIENT>-<POD>-RP07 | baseline-<slug>.md, cr-log-<slug>.md | yes | Both parties |

## Signatories as authorised in the commercial agreement

| Role | Organisation | Signs | Authority source (clause or letter) |
|---|---|---|---|

## Change thresholds

- Minor: no change to acceptance rules, authority, data handling or milestones; effort ≤ <n> person-days.
- Major: anything else; any harness-level increase.
- Clarification tolerance: ≤ <n> hours per item.

## Engagement-framework crosswalk (if the workspace runs one)

| Pack volume | Framework artefact code and template | Fill which |
|---|---|---|

## Output home and client format

Home: <resolved folder>. Client copies: <Word / PDF>, brand: <guideline>.
