# Writing requirements that can be tested and defended

Use at Stage 1–2. Requirements in this pack follow the intent of ISO/IEC/IEEE 29148:2018 (which replaced IEEE 830) and the INCOSE Guide to Writing Requirements. PRD, BRD, FDS and SRS are industry names for levels of the same requirements information, not separate standards.

## Contents

- 1. IDs
- 2. Requirement attributes
- 3. Quality checklist
- 4. User stories and INVEST
- 5. EARS acceptance rules
- 6. Gherkin examples
- 7. Prioritisation
- 8. Non-functional requirements
- 9. AI and agent constraints
- 10. Ambiguity pass

## 1. IDs

IDs are never reused. Superseded items keep their ID with status `superseded`.

| Prefix | Item | Example |
|---|---|---|
| `NEED-nn` | Confirmed client need or outcome (from discovery) | NEED-03 |
| `BR-nn` | Business rule | BR-07 |
| `REQ-FR-nnn` | Functional requirement | REQ-FR-012 |
| `REQ-NFR-nnn` | Non-functional requirement | REQ-NFR-004 |
| `REQ-DAT-nnn` | Data requirement | REQ-DAT-002 |
| `REQ-CMP-nnn` | Compliance requirement | REQ-CMP-001 |
| `REQ-HITL-nnn` | Human checkpoint requirement | REQ-HITL-003 |
| `EP-nn` / `ST-nnn` | Epic / user story | ST-012 |
| `AC-nnn.n` | Acceptance criterion of a story | AC-012.2 |
| `UB-nnn.n` | Unchanged behaviour | UB-012.1 |
| `WF-nnn` / `WF-nnn.Sn` | Workflow of a story / step | WF-012.S3 |
| `SCR-nn`, `DOC-nn`, `CHT-nn`, `CTR-nn` | Wireframe screen, document spec, chart spec, output contract | DOC-02 |
| `EV-nnn.na` | Evaluation case (`a`, `b` …; `+`/`-` noted in the row) | EV-012.2b |
| `DLV-nn` | Deliverable | DLV-04 |
| `CR-nnn` | Change request | CR-007 |

## 2. Requirement attributes

ID · statement · type · rationale · source (person-role, document + version, claim ID) · provenance tag · priority · owner · verification method (test, demonstration, inspection, analysis) · acceptance criterion · status (draft, agreed, baselined, superseded) · baseline version introduced · scope flag (in scope, excluded, assumption).

## 3. Quality checklist

Each requirement is:

- **Necessary** — traces to a NEED; remove it otherwise.
- **Singular** — one "shall"; split "and/or".
- **Unambiguous** — no "fast", "user-friendly", "as appropriate", "etc.", "should be able to".
- **Verifiable** — a test can pass or fail it.
- **Feasible** — within known platform capability, or flagged as a dependency.
- **Complete** — names the actor, the trigger or condition, and the response.
- **Consistent** — uses the glossary’s terms and the matrices’ role names.
- **Implementation-free** — states what, not how, unless the "how" is a client constraint.
- **Traceable** — has a source and a downstream test.

## 4. User stories and INVEST

`As a <role> I want <capability> so that <outcome>`. Check: **I**ndependent, **N**egotiable, **V**aluable, **E**stimable, **S**mall, **T**estable. A story that fails T is not Ready. A story spanning several approvers or lanes is usually two stories.

## 5. EARS acceptance rules

One rule = one "shall", actor named. Patterns:

| Pattern | Template | Becomes in the workflow |
|---|---|---|
| Ubiquitous | The `<actor>` shall `<response>`. | Invariant checked at every run |
| Event-driven | When `<trigger>`, the `<actor>` shall `<response>`. | Start event or step trigger |
| State-driven | While `<state>`, the `<actor>` shall `<response>`. | Guard or precondition |
| Unwanted behaviour | If `<condition>`, then the `<actor>` shall `<response>`. | Error path, escalation or stop rule |
| Optional feature | Where `<feature is included>`, the `<actor>` shall `<response>`. | Configuration flag |
| Complex | Combinations of the above, in the order While, When, If. | Combined guard and trigger |

Example: *If PO matching fails, then the Intake Agent shall route the case to the AP Supervisor with the mismatch reasons.*

## 6. Gherkin examples

Use `Rule:` to carry the EARS text and examples beneath it. Each rule gets at least one positive and one negative example. `Then` lines check both what a user sees and the resulting system state (record created, approval receipt stored).

```gherkin
Rule: AC-012.3 The Pod shall not post an invoice to the ERP without an AP Supervisor approval receipt.
  Example: EV-012.3a (+) approved invoice is posted
    Given an invoice matched to PO 4410 and an approval receipt from AP Supervisor
    When the posting step runs
    Then the ERP shows the invoice posted and the read-back matches
  Example: EV-012.3b (-) no receipt, no post
    Given an invoice matched to PO 4410 and no approval receipt
    When the posting step runs
    Then no ERP write occurs and the case is held for approval
```

## 7. Prioritisation

MoSCoW: **Must** (the release fails without it), **Should**, **Could**, **Won’t this time** (record these: they are evidence of agreed exclusions). Keep Musts to roughly 60% of effort so Shoulds and Coulds act as contingency.

## 8. Non-functional requirements

Use the ISO/IEC 25010:2023 product quality characteristics as the checklist: functional suitability, performance efficiency, compatibility, interaction capability (formerly usability), reliability, security, maintainability, flexibility (formerly portability) and safety. Write each as a measurable shall with a verification method.

## 9. AI and agent constraints

Add explicit requirements for: accuracy or task success with a target and a floor (measured on a named golden-set version); reliability across repeated runs; citation of sources; behaviour on missing, stale or conflicting sources; refusal and out-of-scope handling; human checkpoints; maximum authority per action; data handling (what is read, copied, logged, retained); latency and cost budgets; pinned model and judge configuration for acceptance; language and tone where they are binding.

## 10. Ambiguity pass

Before R2, read every requirement and card as a sceptical tester. Mark each unclear point `[NEEDS CLARIFICATION: question — owner role]`, ask it with a recommended answer, and record the answer in the PRD’s clarification log. None may remain at R3.
