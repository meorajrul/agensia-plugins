---
doc_id: <project-key>-failure-modes
title: Failure-mode inventory — <engagement>
artifact: failure-modes
version: "0.1"
status: draft
owner: <accountable role>
client: <client or business unit>
pod: <Pod working name>
gate: {D2: open}
updated: <YYYY-MM-DD>
glance:
  - {label: Failure modes, value: "<n>"}
  - {label: High severity, value: "<n>"}
  - {label: Layers covered, value: "<n of 7>"}
---

<!-- Project path: 0-research/synthesis/failure-modes.md. Phase 0 of the Agensia Harness Lifecycle (platform-neutral). Method: references/harnessability-and-failure-modes.md.
     `FM-###` blocks are parsed by `podkit index` / `podkit check`. Later, make-pod must map every FM to at least one guide and one sensor in the harness specification (rule P005).
     The worked example is in an HTML comment: copy it, do not uncomment it. -->

# Failure-mode inventory — <engagement>

> **At a glance.** <n> failure modes: <n> in today's process, <n> likely for an agent. Most severe: <FM-###>. Layers with no failure mode yet: <layers>, meaning "not examined", not "safe".

## 1. Overview

```mermaid
flowchart LR
  P["Process failures (today)"] --> FM["FM inventory"]
  A["Agent failure modes (likely)"] --> FM
  FM --> L["ETCLOVG layer"]
  L --> G["Guide needed later"]
  L --> S["Sensor needed later"]
```
*Figure 1 — Failure modes are collected now and become controls in the Pod's harness specification.*

| Layer | Name | FMs | Count |
|---|---|---|---|
| E | Execution environment | | |
| T | Tool interface | | |
| C | Context and memory | | |
| L | Lifecycle and orchestration | | |
| O | Observability and operations | | |
| V | Verification and evaluation | | |
| G | Governance and security | | |

## 2. Fields

| Key | Required | Meaning |
|---|---|---|
| `description` | yes | What goes wrong, in one or two sentences |
| `layer` | yes | `E` · `T` · `C` · `L` · `O` · `V` · `G` |
| `claims` | yes | CLM ids that show it happens today, or that make it likely (for an agent mode, the claim that shows the exposure) |
| `severity` | yes | `high` (harm, irreversible cost, compliance breach) · `medium` · `low` |
| `kind` | no | `process` (today) or `agent` (likely) |
| `trigger` | no | What sets it off |
| `evidence` | no | Observed incident, baseline figure, or "none: inferred" |
| `likelihood` | no | `frequent` · `occasional` · `rare` · `unknown` |
| `control_guide` | no | Control needed later that steers before the action (rule, checklist, decision table, limit) |
| `control_sensor` | no | Control needed later that observes after (validator, read-back, alert, review, regression case) |
| `owner` | no | Role who would own the control |
| `status` | no | `open` · `accepted` · `mapped` (the later harness maps it) |

A prompt rule is not a control. When the only listed guide is "tell the agent", the failure mode needs a computational sensor too.

## 3. Failure-mode catalogue to start from

Likely agent failure modes to test against the client's process (keep, drop or add; each kept one becomes an FM block):

| Candidate | Typical layer | Question to ask the client |
|---|---|---|
| Premature completion (declares done before the receipt exists) | L, V | What proves the task finished? |
| Wrong source or superseded rule applied | C | Which document wins when versions conflict? |
| Unsafe write to a live system | T, E, G | Which actions cannot be undone? |
| Approval bypass or self-approval | G, L | Who may approve what, and can one person do both steps? |
| Hallucinated record, number or citation | C, V | What must always be quoted from a system? |
| Escalation missed (low confidence, rule breach, novelty) | L, G | When must a human take over? |
| Drift (rules or data change, behaviour slowly shifts) | V, O | How would we notice? |
| Tool misuse or over-broad permission | T, G | Which permissions does the connector really need? |
| Context overload or missing context | C | What does an expert look up that the agent will not? |
| Silent failure (error swallowed, no log) | O | Who would know it failed? |
| Environment mix-up (test versus live) | E | How is the target environment confirmed? |
| Sensitive data exposure | G, C | Which fields are classified, and who may see them? |

## 4. Register

<!-- Worked example (copy and edit; do not uncomment):

## FM-004: Approval threshold read from a superseded policy
- description: The agent applies an out-of-date approval limit because two policy versions are in circulation, and routes an invoice to the wrong approver.
- layer: C
- kind: agent
- claims: [CLM-021, CLM-030]
- severity: high
- trigger: Policy updated but the old version still sits in the shared folder.
- evidence: CLM-030 (two versions found in client documents)
- likelihood: occasional
- control_guide: Source inventory names the one current policy with its effective date; superseded versions excluded from the uploaded knowledge.
- control_sensor: Citation check that every threshold quoted matches the current version; regression case with the old limit.
- owner: Process owner
- status: open
-->

## 5. Summary view

| FM | Failure mode | Kind | Layer | Severity | Control needed later: guide | Control needed later: sensor |
|---|---|---|---|---|---|---|

## Open items

| ID | Item | Owner (role) | Due | Blocking? |
|---|---|---|---|---|

## Approval

| Role | Decision | Date | Evidence reference |
|---|---|---|---|
