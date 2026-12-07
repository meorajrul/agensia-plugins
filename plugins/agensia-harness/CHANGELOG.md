# Agensia Harness changelog

## 1.3.0 — 2026-12-04

Adds two skills that run before `make-pod`, making it Step 3 of a three-step Pod chain. The chain is recommended, not a gate: `make-pod` still runs on its own.

- **`research-pod` (Step 1):** discovery that forces the question step. Ingest, ranked clarifying interview, approved research plan, multi-source research, 2–3 candidate Pod outcome directions and a client confirm-or-correct playback. Gates D0–D2. Adds provenance tags `WEB` (external research) and `SIM` (simulated stakeholder, never evidence).
- **`spec-pod` (Step 2):** client-deliverable requirements pack and signed baseline B1. PRD, FDS (swimlanes with agent lanes, activity table in make-pod format, RACI, role-permission matrix, decision tables), expected-output specs (wireframes with state matrix, document, chart and output-contract specs, binding versus variable), story-workflow cards (EARS, Gherkin, typed steps, proposed HL, gates, eval packs), acceptance plan, traceability matrix, baseline record with SHA-256 manifest, and change control (log, classify, impact, reopened gates, minor/major). Gates R0–R3.
- **`make-pod`:** labelled Step 3; new `references/requirements-pack-intake.md`; Stage 0 imports a research-pod or spec-pod pack with IDs and tags, treats `WEB`/`SIM` as `INF`, keeps every HL proposed for G3 and routes departures from a baselined requirement to change control. Pod spec frontmatter gains optional `discovery_brief` and `requirements_baseline`; file schemas list the new artefacts. One new evaluation case. Approval gates, harness-level caps and the production prohibition are unchanged.

Also includes the 1.2.2 output-placement sentence (26 November 2026).

## 1.2.1 — 2026-11-13

Audit 2026-11-13: added contents lists to nine long `make-pod` references (case operations contract, Converse prompt playbook, elicitation cards, invoice-approval example, file schemas, ontology design, Pod evaluation, prompt framework, Workflow execution contract). No wording, method, gate or behaviour change.

## 1.2.0

Generic P2A method with G0–G8 design gates, harness levels, ontology packs, golden sets, saved Workflow specifications and a non-waivable production prohibition. Includes consultant mode for builders who are not the process owner: elicitation cards with provenance tags and owner playback, role-based naming with a role-binding source, a TOGAF ADM crosswalk, retrofit review of existing Pods, and templates for Pod Charter, SIPOC + RACI, Data and Connector Catalogue, role binding and Pod Contract. No platform behaviour or runtime certification is implied.
