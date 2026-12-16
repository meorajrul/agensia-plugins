# Writing requirements that can be tested and defended

Use at Stage 1–2. Requirements in this pack follow the intent of ISO/IEC/IEEE 29148:2018 (which replaced IEEE 830) and the INCOSE Guide to Writing Requirements. PRD, BRD, FDS and SRS are industry names for levels of the same requirements information, not separate standards.

## Contents

- 1. IDs
- 2. Requirement attributes
- 3. Quality checklist
- 4. Vague words
- 5. User stories and INVEST
- 6. EARS acceptance rules
- 7. Gherkin examples
- 8. Prioritisation
- 9. Non-functional requirements
- 10. AI and agent constraints
- 11. Ambiguity pass

## 1. IDs

The canonical ID table, the YAML schema and the lint rules are in `references/requirements-as-code.md`. In short: `ROLE-### PS-### EP-## ST-### OUT-## DT-## FR-### AG-### HC-### DR-### IR-### NFR-### SEC-### CMP-### OOS-### TC-### CR-###`, and acceptance criteria as `AC-<REQ>-##` (for example `AC-FR-012-02`). Research IDs (`SRC- EV- CLM- NEED- KPI- FM-`) are cited, never re-minted. IDs are never reused or renumbered; a superseded item keeps its ID with `status: superseded`.

Two further ID families are used only inside human documents and are not checked by `podkit`: `UB-###.#` (unchanged behaviour on a story card) and `SCR-## DOC-## CHT-## CTR-##` (screen, document, chart and contract specs inside an output).

## 2. Requirement attributes

ID · statement · type · EARS pattern · actor (a role) · rationale · sources (research IDs, or ASM / DEC) · provenance tag · commitment (mentioned, wish, need, requirement, mandated; never strengthened silently) · priority · verification method (test, inspection, demo, analysis) · acceptance criteria · status (draft, proposed, approved, implemented, verified, withdrawn) · change reference. A *must* needs commitment of *need* or above, or a decision that accepts it.

## 3. Quality checklist

Each requirement is:

- **Necessary** — traces to a NEED; remove it otherwise.
- **Singular** — one "shall"; split "and/or".
- **Unambiguous** — none of the words in §4; every adjective is a number, a threshold or a named rule.
- **Verifiable** — a test can pass or fail it.
- **Feasible** — within known capability of the target platform, or flagged as a dependency.
- **Complete** — names the actor, the trigger or condition, and the response.
- **Consistent** — uses the glossary’s terms and the matrices’ role names.
- **Implementation-free** — states what, not how, unless the "how" is a client constraint.
- **Traceable** — has a source and a downstream test.

## 4. Vague words

`podkit check` applies these lists (rule Q004). They are matched as whole words or phrases, case-insensitive, in requirement statements and acceptance-criterion text. The lists below are the canonical lists; the tool embeds the same ones.

**Error** (blocks the baseline):

fast, quick, quickly, easy, easily, simple, simply, intuitive, user-friendly, seamless, seamlessly, smooth, modern, clean, nice, good, better, best, optimal, robust, flexible, efficient, efficiently, effective, effectively, powerful, high-quality, state-of-the-art, best-in-class, world-class, enterprise-grade, appropriate, appropriately, adequate, sufficient, reasonable, as needed, as appropriate, as required, if possible, where possible, where applicable, etc., and so on, including but not limited to, and/or, just, obviously, smart, intelligent, human-like, accurately, reliably, timely, soon.

**Warning** (justify or replace):

some, several, many, few, most, various, large, small, significant, minimal, regularly, periodically, frequently, support, handle, manage, facilitate, enable, allow, ensure.

**Weak modals** (error, in the statement field only): should, may, might, could, will. Use *shall*.

How to fix a hit: replace the word with a number and a unit ("within 30 seconds at the 95th percentile"), a threshold ("at least 95% of cases on golden set GLD-intake v1"), a named rule ("per decision table DT-01"), an eval set, or an explicit behaviour ("route to ROLE-004 with the mismatch reasons"). For agent wording: "accurately" becomes a pass rate on a named set, "appropriately escalates" becomes a trigger and a role, "understands" becomes an observable extraction or classification.

## 5. User stories and INVEST

`As a <role> I want <capability> so that <outcome>`. Check: **I**ndependent, **N**egotiable, **V**aluable, **E**stimable, **S**mall, **T**estable. A story that fails T is not Ready. A story spanning several approvers or lanes is usually two stories.

## 6. EARS acceptance rules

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

## 7. Gherkin examples

Use `Rule:` to carry the EARS text and examples beneath it. Each rule gets at least one positive and one negative example, each with exactly one *When* and one *Then* (an "And Then" means split). In `requirements.yaml` each example is an acceptance criterion linked to its test cases. `Then` lines check both what a user sees and the resulting system state (record created, approval receipt stored).

```gherkin
Rule: AG-012 The Intake Agent shall not post an invoice to the ERP without an AP Supervisor approval receipt.
  Example: AC-AG-012-01 (+) approved invoice is posted
    Given an invoice matched to PO 4410 and an approval receipt from AP Supervisor
    When the posting step runs
    Then the ERP shows the invoice posted and the read-back matches
  Example: AC-AG-012-02 (-) no receipt, no post
    Given an invoice matched to PO 4410 and no approval receipt
    When the posting step runs
    Then no ERP write occurs and the case is held for approval
```

## 8. Prioritisation

MoSCoW: **Must** (the release fails without it), **Should**, **Could**, **Won’t this time** (record these: they are evidence of agreed exclusions). Keep Musts to roughly 60% of effort so Shoulds and Coulds act as contingency.

## 9. Non-functional requirements

Use the ISO/IEC 25010:2023 product quality characteristics as the checklist: functional suitability, performance efficiency, compatibility, interaction capability (formerly usability), reliability, security, maintainability, flexibility (formerly portability) and safety. Write each as a measurable shall with a verification method.

## 10. AI and agent constraints

Add explicit requirements for: accuracy or task success with a target and a floor (measured on a named golden-set version); reliability across repeated runs; citation of sources; behaviour on missing, stale or conflicting sources; refusal and out-of-scope handling; human checkpoints; maximum authority per action; data handling (what is read, copied, logged, retained); latency and cost budgets; pinned model and judge configuration for acceptance; language and tone where they are binding.

## 11. Ambiguity pass

Before R2, read every requirement and card as a sceptical tester. Mark each unclear point `[NEEDS CLARIFICATION: question — owner role]`, ask it with a recommended answer, and record the answer in the PRD’s clarification log. None may remain at R3.
