# Expected outcome design — wireframes, documents, charts and output contracts

Use at Stage 2 for RP-04 (`output-specs.md`). The purpose is to let the client see and sign what the Pod will produce before it is built, and to give every visible element a stable ID that a later change request can cite.

## Contents

- 1. Binding versus variable
- 2. Wireframes
- 3. State matrix
- 4. Document and report specs
- 5. Chart specs
- 6. Output contracts
- 7. Golden samples
- 8. Sign-off
- 9. Output IDs and the YAML link

## 1. Binding versus variable

Split every output spec into:

- **Binding:** sections and their order, required fields, data values and calculations, units, citations, thresholds, file format, accessibility, language where contractual.
- **Variable:** phrasing, sentence order inside a section, synonyms, length within a stated range.

A delivered output that meets every binding element is conformant even when its wording differs from the golden sample. Disputes about variable elements are clarifications, not defects.

## 2. Wireframes

Fidelity: **mid** by default — real labels and layout, no visual polish. Low fidelity for early exploration; high fidelity only when the client’s brand team must approve visuals.

What to wireframe for a Pod: the chat or request surface, the approval view a human checkpoint shows, the case or dashboard view, and any generated page. Each screen `SCR-nn` has:

- Purpose and the story/AC it serves.
- Numbered callouts, read left to right, top to bottom; notes beside the frame, one per callout: content source, behaviour, rule, validation, copy status (final or placeholder).
- The state matrix (below).
- Accessibility notes (labels, contrast, keyboard path, alt text).

Formats: HTML or SVG mock-ups render most faithfully and suit client review; text or ASCII wireframes are fast and diff-friendly for internal drafts; flow diagrams suit navigation. Produce with the host’s diagram or design capability; save in `1-requirements/diagrams/` as `output-specs-scr-<nn>.<ext>`. Wireframes are human reference and are never uploaded as Pod knowledge.

## 3. State matrix

For each screen and for each agent response surface, specify:

| State | What the user sees | Trigger |
|---|---|---|
| Empty / first use | | |
| Loading / working | | |
| Success | | |
| Partial (some sources missing) | | |
| Error | | |
| Awaiting approval | | |
| Escalated / handed to a human | | |
| Refused / out of scope | | |

## 4. Document and report specs

For each generated document `DOC-nn`: purpose, audience and the action they take; owner; trigger and delivery channel; template version; page structure (header, body sections in order, footer); per-field table `field | source (system/object/field or knowledge-pack source) | transformation or calculation | unit | required | missing-value treatment`; citations and provenance note; branding source; export formats; print rules; length range; binding/variable split; acceptance checks; golden sample reference. State whether the runtime delivers a generated file or chat text: a generated file needs a bound template version; where the target returns text in chat, specify a text output and do not declare a document step kind.

## 5. Chart specs

For each chart `CHT-nn`: the question it answers and the decision it supports; audience; what it is **not** for; metric definitions (`name | calculation | source | grain | baseline | target | threshold`); chart type and why; encodings (x, y, colour, size) with field and type; sort; filters and interactivity; reference lines and thresholds; refresh and freshness; empty-data behaviour; accessibility (alt text: chart type, data, the one-sentence takeaway; colour-blind-safe palette); export. Attach a machine-readable stub so the intent is unambiguous:

```json
{
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "CHT-02: weekly complaints by category vs 4-hour SLA",
  "data": {"name": "complaints_weekly"},
  "mark": "bar",
  "encoding": {
    "x": {"field": "week", "type": "temporal"},
    "y": {"field": "count", "type": "quantitative", "aggregate": "sum"},
    "color": {"field": "category", "type": "nominal"}
  }
}
```

If the target platform renders charts through its own composer (Composer on Agensia), name the target chart or layout type and keep the stub as the specification.

## 6. Output contracts

For structured agent outputs `CTR-nn`: JSON Schema or field list with types, required fields, allowed values (exact case), ranges; citation format; reasoning or evidence fields placed before conclusion fields; refusal and "cannot complete" forms; truncation behaviour. A schema guarantees shape, not truth: pair every contract with semantic acceptance checks in the evaluation plan.

## 7. Golden samples

For each output, one approved example built from realistic (anonymised) input, plus at least one bad example with the reason it fails. Golden samples seed make-pod’s golden set and the template sources make-pod binds to Workflows.

## 8. Sign-off

Each spec carries an approval row (role, date, version, evidence reference). Signed specs join baseline B1; later changes to any binding element go through a change request that cites the element ID.

## 9. Output IDs and the YAML link

Every output has an `OUT-##` ID in `requirements.yaml` (`outputs`): name, kind (document, chart, screen, decision, action, message), audience (ROLE IDs), `binding` and `variable` lists, and a `spec` anchor into `output-specs.md`. The binding and variable split is therefore data, not just prose: `binding` names the elements a defect claim may rest on (sections, required fields, calculations, units, citations, format), `variable` names what may differ (phrasing, order within a section, length within range). Inside the document the screen, document, chart and contract specs keep their `SCR-##`, `DOC-##`, `CHT-##` and `CTR-##` labels under the owning `OUT-##`. Every story names its output (`output: OUT-##`), and every output has a requirement that produces it; acceptance criteria for an output reference its binding elements, so a dispute about a variable element is a clarification, not a defect.
