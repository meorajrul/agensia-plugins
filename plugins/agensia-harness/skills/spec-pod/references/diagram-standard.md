# Diagram standard

Diagrams are traced artefacts, not decoration. This file lists the mandatory set D1–D10, the rules every diagram obeys, a Mermaid skeleton for each, and how diagrams are rendered. Diagrams are human reference for review and sign-off; they never go into any platform's upload or knowledge set.

## Contents

- 1. The diagram set
- 2. Rules for every diagram
- 3. Rendering route
- 4. Skeletons
  - D1 Pod overview
  - D2 Level 0 context
  - D3 Level 1 decomposition
  - D4 As-is swimlane
  - D5 To-be swimlane
  - D6 Role and authority matrix
  - D7 Checkpoint sequence
  - D8 Case state machine
  - D9 Traceability graph
  - D10 User journey

## 1. The diagram set

| # | Diagram | Lives in | When | Must show |
|---|---|---|---|---|
| D1 | Pod overview | PRD §1 | Always | Outcome, inputs, capabilities, outputs, humans in the loop, KPIs |
| D2 | Level 0 context | FDS §3 | Always | The Pod as one process; external human roles, systems and data stores; flows labelled with IR and DR IDs |
| D3 | Level 1 decomposition | FDS §4 | Always | At most seven capabilities (future capabilities or workflows) with data stores and flows |
| D4 | As-is swimlane | FDS §5 | Per core process | Lanes are roles; pain points tagged with the CLM that supports them |
| D5 | To-be swimlane(s) | FDS §5 | Per core process | Human, agent and system lanes; PS IDs; HC gates drawn distinctly; escalation paths; both branches of every gateway |
| D6 | Role and authority matrix | User matrix | Always | Roles against capabilities: RACI and proposed HL; human and agent visibly distinct |
| D7 | Checkpoint sequence | FDS §8 | One per HC | Agent prepares, human sees, approve / reject / timeout, single write, read-back, receipt |
| D8 | Case state machine | FDS §6 | Each case or work item with statuses | Every state, including reject, retry and expired |
| D9 | Traceability graph | Traceability | Always | Need → requirement → acceptance criterion → test coverage |
| D10 | User journey | PRD §5 | Optional | Persona steps, touchpoints, emotions and pains |

`podkit generate` produces D2, D3, D5, D6 and D9 as Mermaid from the YAML. D1, D4, D7, D8 and D10 are drawn by the author from the skeletons below and kept consistent with the YAML.

## 2. Rules for every diagram

1. **ID labelling.** Every node and every lane resolves to an ID in `requirements.yaml`: lanes are ROLE IDs, steps are PS IDs, gates are HC IDs, flows carry IR or DR IDs, pain points carry CLM IDs. A node with no ID is a drawing error.
2. **Caption.** Directly under each figure: `*Figure n — what it shows (D#)*`, numbered per document.
3. **Legend for swimlanes.** Human lane (ink outline) · agent lane (green fill) · system lane (grey fill) · human checkpoint (amber hexagon). Human and agent roles are never drawn the same way.
4. **Both branches.** Every gateway shows every outgoing branch with a label. An unlabelled or missing branch is a defect (check V002).
5. **At most seven capabilities** in D3. If you need more, the Pod is too large.
6. **One subject per diagram.** Do not mix an as-is and a to-be flow, or two processes, in one figure.
7. **Short labels, facts in tables.** The activity table and decision tables are the controlled text; the picture helps people see it.
8. **No private data.** Use role names, not people, and no client secrets in labels.
9. **Fail-closed paths are drawn.** A timeout leads to hold and escalate, not onward.

## 3. Rendering route

1. **Generated Mermaid** (by `podkit generate`, or from the skeletons below) is the drift-checked source and the fallback that always works. It renders in the handover HTML and in most Markdown viewers.
2. **Preferred render**: when the host offers a diagram skill or capability, use it to produce a polished version from the same source. When the workspace has a diagram rule or placement contract, follow it. Do not open web-based generators unless the user asks.
3. **Storage**: put the render source and the export beside the volume in `1-requirements/diagrams/`, named `<volume>-<id>.<ext>` (for example `fds-d5-tobe.svg`) in lower-kebab-case. Embed with `![Figure caption](diagrams/fds-d5-tobe.svg)`.
4. **Consistency**: a polished render is checked against the YAML by the author before review; if they disagree, the YAML wins and the picture is redrawn.
5. **Upload**: diagrams are never in the platform's upload or knowledge set (on Agensia, `2-pod/upload/`). The platform receives text; the picture is for people.

## 4. Skeletons

Copy a skeleton, replace the bracketed text, and keep the IDs real.

### D1 Pod overview

```mermaid
flowchart LR
  IN["Inputs: DR-001 inbound invoices"] --> POD(("Pod: invoice exceptions<br/>outcome: cleared in 1 day"))
  POD --> OUT1["OUT-01 exception summary"]
  POD -. prepares .-> HC{{"HC-001 approver ROLE-001"}}
  HC -. approves .-> POD
  POD -.-> KPI["KPI-001 clearance time<br/>KPI-002 wrong-posting rate"]
```

### D2 Level 0 context

```mermaid
flowchart LR
  R1["ROLE-001 Process owner"] -- "DR-002 decisions" --> POD(("Pod"))
  POD -- "OUT-01" --> R1
  S1[("ROLE-003 ERP")] -- "IR-001 read PO" --> POD
  POD -- "IR-002 write posting" --> S1
  D1[("DR-001 invoice store")] -- "DR-001" --> POD
```

### D3 Level 1 decomposition

```mermaid
flowchart LR
  C1["1 Intake<br/>FR-001..003"] --> C2["2 Match<br/>FR-004..006"]
  C2 --> C3["3 Prepare exception<br/>FR-007, AG-001"]
  C3 --> C4["4 Approve and post<br/>HC-001, AG-002"]
  C1 --> ST1[("DR-001 invoice store")]
  C4 --> ST2[("DR-002 case record")]
```

### D4 As-is swimlane

```mermaid
flowchart LR
  subgraph L1["ROLE-001 Clerk"]
    A1["Open invoice"] --> A2["Re-key fields<br/>pain: CLM-004"]
  end
  subgraph L2["ROLE-004 Supervisor"]
    A3{"Exception?"}
  end
  A2 --> A3
  A3 -- yes --> A4["Email back and forth<br/>pain: CLM-009"]
  A3 -- no --> A5["Post"]
```

### D5 To-be swimlane

```mermaid
flowchart LR
  subgraph H["Human lane: ROLE-001 Process owner"]
    HC1{"HC-001 approve?"}
  end
  subgraph A["Agent lane: ROLE-002 Intake Agent"]
    P1["PS-002 extract fields<br/>HL1 proposed"] --> P2["PS-003 prepare case<br/>HL1 proposed"]
    P4["PS-005 post<br/>HL2 proposed"] --> P5["PS-006 read back"]
  end
  subgraph S["System lane: ROLE-003 ERP"]
    P0(["PS-001 receive invoice"])
    P6(["PS-007 posted"])
  end
  P0 --> P1
  P2 --> HC1
  HC1 -- approve --> P4
  HC1 -- reject --> P2
  HC1 -- timeout --> ESC["PS-008 escalate to ROLE-004"]
  P5 --> P6
  classDef human fill:#FFFFFF,stroke:#0B0C0A,color:#0B0C0A;
  classDef agent fill:#8AD000,stroke:#0B0C0A,color:#0B0C0A;
  classDef system fill:#D9DBD6,stroke:#5A5B5B,color:#0B0C0A;
  classDef checkpoint fill:#FFC93C,stroke:#0B0C0A,color:#0B0C0A;
  class P1,P2,P4,P5 agent;
  class P0,P6 system;
  class ESC human;
  class HC1 checkpoint;
```

Legend (print it under every swimlane): human lane (ink outline) · agent lane (green fill) · system lane (grey fill) · human checkpoint (amber hexagon).

### D6 Role and authority matrix

Draw as a table heat map when the matrix is large, or as a graph when it is small:

```mermaid
flowchart LR
  H1["ROLE-001 Process owner"]
  A1["ROLE-002 Intake Agent"]
  K1["Capability 1: Intake"]
  K2["Capability 2: Approve and post"]
  A1 -- "R, HL1 proposed" --> K1
  A1 -- "R, HL2 proposed" --> K2
  H1 -- "A" --> K2
  classDef human fill:#FFFFFF,stroke:#0B0C0A,color:#0B0C0A;
  classDef agent fill:#8AD000,stroke:#0B0C0A,color:#0B0C0A;
  class H1 human;
  class A1 agent;
```

### D7 Checkpoint sequence

```mermaid
sequenceDiagram
  autonumber
  participant AG as ROLE-002 Intake Agent
  participant AP as ROLE-001 Approver
  participant SY as ROLE-003 ERP
  AG->>AP: HC-001 prepared case with evidence
  alt approve
    AP->>AG: approve (receipt stored)
    AG->>SY: single write
    AG->>SY: read back
    AG->>AP: write receipt and read-back result
  else reject
    AP->>AG: reject with reason
  else timeout
    Note over AG,AP: hold, escalate to ROLE-004, no write
  end
```

### D8 Case state machine

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> Prepared
  Prepared --> AwaitingApproval
  AwaitingApproval --> Approved: approve
  AwaitingApproval --> Rejected: reject
  AwaitingApproval --> Expired: timeout
  Rejected --> Prepared: rework
  Expired --> Escalated
  Escalated --> AwaitingApproval
  Approved --> Done: write and read-back
  Done --> [*]
```

### D9 Traceability graph

```mermaid
flowchart LR
  N1["NEED-001"] --> F1["FR-001"]
  F1 --> AC1["AC-FR-001-01"]
  AC1 --> T1["TC-001 positive"]
  AC1 --> T2["TC-002 negative"]
  N2["NEED-002"] --> X1["no requirement yet"]
  classDef gap fill:#FFFFFF,stroke:#B00020,color:#B00020,stroke-dasharray: 4 3;
  class X1 gap;
```

### D10 User journey

```mermaid
journey
  title ROLE-001 Process owner handles an exception
  section Today
    Search emails for the case: 2: ROLE-001
    Ask for missing data: 1: ROLE-001
  section With the Pod
    Review the prepared case: 4: ROLE-001
    Approve in one pass: 5: ROLE-001
```

Scores run from 1 (painful) to 5 (good). Pain steps cite the CLM that evidences them in the caption or a table beside the figure.
