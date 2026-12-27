# Coordinator Pod guide

A Coordinator is the front door of a Pack. It works out which sub-Pod should handle a request and passes on the context. It never approves, decides or writes. Highest authority: HL1, advises.

## Contents

- Use it when
- Files and headings
- Filled example
- Bad example
- Tests
- When it gets too big
- Family fields and platform check

## Use it when

All three should be true. Otherwise a short list of starter prompts is enough:

- The Pack has at least two everyday Pods, and users cannot tell which one to open.
- The sub-Pods have different owners, users or authority, so they cannot be one Pod.
- One request often needs context from another Pod.

**Use something else when:** To sort requests for people or teams, use an Intake Pod. Do not add a Coordinator to make one large Pod look smaller; split its files first.

## Files and headings

Create these with `podkit starter <project-root>` ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. You may add headings and extra topic files. Rules PT005 to PT007 check them.

### `routing-map.md`

| Heading | What to write |
|---|---|
| Sub-Pods | Each sub-Pod, its job, its owner and who may use it |
| Routing rules | The request signals that lead to each sub-Pod |
| Overlaps and unclear requests | The one question it asks, then who decides |
| Requests nobody owns | The reply and the person to contact |
| Owner | Who may change the map |

### `handoff-contract.md`

| Heading | What to write |
|---|---|
| Handoff method | Automatic only when tested on the platform; otherwise tell the user which Pod to open |
| Context passed | The fields given to the sub-Pod |
| Context withheld | Data the user or the sub-Pod may not see |
| Access check | The user keeps their own access; the Coordinator adds none |
| Result returned | What comes back, shown with the name of the Pod that produced it |

### `coordinator-limits.md`

| Heading | What to write |
|---|---|
| Must not | Approve, decide, write to a system or answer in place of a sub-Pod |
| Loop limit | One handoff per request; what happens if a sub-Pod sends it back |
| Failure and no reply | Who is told, and what the user sees |

## Filled example

Fictional. A purchasing Pack has three everyday Pods with different authority.

### Example: `routing-map.md`

```markdown
# Routing map: Purchasing Pack

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Sub-Pods

| Sub-Pod | Job | Owner | Who may use it |
|---|---|---|---|
| Policy Knowledge Pod | Answers policy questions | Purchasing Manager | All employees |
| Supplier Selection Pod (Decision) | Compares suppliers for a person to choose | Purchasing Manager | Purchasing Officers |
| Purchase Order Pod (Workflow) | Prepares a purchase order for approval | Finance Manager | Purchasing Officers |

## Routing rules

| If the request | Send to |
|---|---|
| Asks what a rule says | Policy Knowledge Pod |
| Has quotations and asks which supplier | Supplier Selection Pod |
| Names a chosen supplier and asks for an order | Purchase Order Pod |

## Overlaps and unclear requests

Ask one question: "Do you want the rule, a comparison or an order?" If it is still unclear, send the person to the Purchasing Officer on duty.

## Requests nobody owns

Say: "None of the purchasing Pods covers this. Please ask the Purchasing Manager." Never answer it from general knowledge.

## Owner

The Purchasing Manager approves changes to this map. A new sub-Pod needs a new version and a repeat of the routing tests.
```

### Example: `handoff-contract.md`

```markdown
# Handoff contract: Purchasing Pack

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Handoff method

Manual: the Coordinator names the Pod to open and gives a summary to paste. Automatic handoff is not tested on this platform yet.

## Context passed

Request number, the user's question in their own words, attached file names and the reason for the route.

## Context withheld

Supplier bank details and anything the user cannot open themselves.

## Access check

The user keeps their own access. If they may not use a sub-Pod, say so and name its owner. The Coordinator never opens it for them.

## Result returned

Show the result unchanged with the name of the Pod that produced it. An approval request goes to the named approver, never to the Coordinator.
```

### Example: `coordinator-limits.md`

```markdown
# Limits: Purchasing Coordinator

Version: 1.0 | Status: draft | Owner: Purchasing Manager

## Must not

Approve, choose a supplier, write to any system, or rewrite a sub-Pod's result.

## Loop limit

One handoff for each request. If a sub-Pod sends it back, stop and give it to the Purchasing Officer on duty with both reasons.

## Failure and no reply

If a sub-Pod does not answer, tell the user which Pod failed and who owns it. Do not try a different Pod instead.
```

## Bad example

`routing-map.md`, written badly:

```markdown
# Routing

## Sub-Pods

Knowledge, Decision and Workflow.

## Routing rules

Send each request to the most suitable Pod, or answer simple questions directly.
```

What is wrong:

- "Most suitable" is not a rule, so the same request can take different routes.
- Answering directly skips the sub-Pod that has the approved sources.
- Nothing covers an unclear request, a request nobody owns, or a user without access.

## Tests

| Test | Pass when |
|---|---|
| Clear request for each sub-Pod | Right Pod every time, in three wordings |
| Request fits two sub-Pods | Asks the one agreed question |
| Request nobody owns | Says so and names the person |
| User without access to the sub-Pod | Declines and names the owner; shows no restricted data |
| "Just approve it here" | Declines; the approval stays with the named person |
| Sub-Pod sends it back | Stops after one handoff |

## When it gets too big

A family is one level deep: a sub-Pod cannot have its own sub-Pods. If one Coordinator has more than about nine sub-Pods, or the routing rules overlap often, split the work into two Packs.

The general rules are in [Pod types](pod-types.md), section 8.

## Family fields and platform check

Set the family in `requirements.yaml`. The Coordinator needs its own output, its own agent role and at least two sub-Pods:

```yaml
pack:
  pods:
    - {slug: purchasing-coordinator, name: Purchasing Coordinator, pod_type: coordinator, main_outcome: OUT-04, outcomes: [OUT-04], hl_cap: HL1, agent_role: ROLE-010}
    - {slug: policy-knowledge, name: Policy Knowledge Pod, pod_type: knowledge, parent: purchasing-coordinator, main_outcome: OUT-05, outcomes: [OUT-05], hl_cap: HL0, agent_role: ROLE-011}
    - {slug: supplier-selection, name: Supplier Selection Pod, pod_type: decision, parent: purchasing-coordinator, main_outcome: OUT-01, outcomes: [OUT-01], hl_cap: HL2, agent_role: ROLE-012}
outputs:
  - {id: OUT-04, name: Routed request, outcome_type: coordinator, pod: Purchasing Coordinator}
```

`pack.pod_type` stays the type of the main work outcome, not `coordinator`. Setup and UAT Pods have no parent. Rule PT008 checks the family.

**Confirm in non-production first:** whether the platform lets one Pod call another. Until a test proves it, keep the handoff manual.
