# Agensia Plugins

The plugin is `agensia-harness`; its skills form a three-step Pod chain inside the Agensia Harness Lifecycle: `research-pod` (Step 1), `spec-pod` (Step 2) and `make-pod` (Step 3).

Download installable ZIPs from [GitHub Releases](https://github.com/meorajrul/agensia-plugins/releases/latest). ZIP archives are release assets and are not stored in the source tree.

The skill supports builders who are not the process owner: elicitation cards per Agensia component, provenance tags, a TOGAF crosswalk, and Pod Charter, SIPOC + RACI, Data and Connector Catalogue, role-binding and Pod Contract templates. The plugin README has Mermaid visual documentation.

[Installation guide: ChatGPT Desktop, Claude Desktop and manual ZIP import](docs/INSTALL.md).

Dedicated platform skills for designing governed Agensia Pods and agent harnesses. Bring your own process, approved sources and accountable owner.

## Agensia Harness Lifecycle · 2026-12-07

`agensia-harness` 1.4.0 turns the chain into one project lifecycle: a standard project folder created by `podkit init`, a shared `podkit` toolkit (check, generate, baseline, diff, handover) bundled in each skill, requirements kept as code in `requirements.yaml`, and visual handover documents. Six phases tie skills, gates and folders together; an issue seen twice is promoted through a steering loop. Harness-level caps and the production prohibition are unchanged; gate wording unchanged; discovery gates are now D0–D3. Read the [visual lifecycle guide](docs/agensia-harness-lifecycle.html) or the [plugin README](plugins/agensia-harness/README.md).

```mermaid
flowchart LR
  D["Discover<br/>research-pod D0-D3"] --> S["Specify<br/>spec-pod R0-R3"]
  S --> B["Build<br/>make-pod G0-G6"]
  B --> V["Verify<br/>G7"]
  V --> O["Operate<br/>G8"]
  O --> E["Evolve<br/>change control"]
  E -. steering loop .-> S
  E -. steering loop .-> B
  E -. steering loop .-> V
```

## Pod chain · 2026-12-04

`agensia-harness` 1.3.0 (superseded by 1.4.0, never released separately) added `research-pod` (Step 1: forced clarifying interview, approved research, client playback) and `spec-pod` (Step 2: PRD, FDS with swimlanes and role matrices, expected-output specs, story-workflow cards, acceptance plan, traceability, signed baseline and change control) before `make-pod`, which becomes Step 3 and imports the pack at Stage 0. The chain is recommended, not a gate. Approval gates, harness-level caps and the production prohibition are unchanged.

```mermaid
flowchart LR
  R[research-pod: confirmed intent] --> S[spec-pod: signed baseline B1]
  S --> M[make-pod: G0-G8 Pod design]
  S -. change requests .-> M
```

## Output placement · 2026-11-26

`agensia-harness:make-pod` gains one portable-execution sentence: before saving, resolve the destination through the workspace output placement contract when present and ask rather than default to `drafts/`. Patch version: agensia-harness 1.2.2. Workflow steps, evidence rules and approval boundaries are unchanged.

## Agensia Harness

[Agensia Harness](plugins/agensia-harness/README.md) turns a business process into a Pod specification, authority controls, ontology packs, Workflow specifications, acceptance cases and an operating handoff. Its G0–G8 design gates preserve explicit human ownership.

**Never create or push changes to Agensia production.** Local drafting is the default; any authorised platform operation requires verified non-production platform and downstream targets. The rule covers tools, connectors and delegated agents. Unknown or mixed targets block dependent operations.

```mermaid
flowchart LR
  A["Agensia platform skills"] --> H["Agensia Harness"]
  H --> E["Engineering"]
  H --> P["PMO"]
  H --> O["Operations"]
```

## Use

Start with [research-pod](plugins/agensia-harness/skills/research-pod/SKILL.md) for a new client need, [spec-pod](plugins/agensia-harness/skills/spec-pod/SKILL.md) for the requirements pack, or go straight to [make-pod](plugins/agensia-harness/skills/make-pod/SKILL.md). Keep each skill's resources together when importing or sharing it. See [portability and exports](docs/PORTABILITY.md), [the catalog](docs/skill-catalog.md) and [maintenance instructions](AGENTS.md).

The plugin is named `agensia-harness`; hosts may qualify invocations as `agensia-harness:research-pod`, `agensia-harness:spec-pod` and `agensia-harness:make-pod`. This collection contains only generic skills; no customer evidence or environment configuration is bundled.

**Latest:** `agensia-harness` 1.4.0 (7 December 2026) adds the Agensia Harness Lifecycle, the project folder, `podkit`, requirements as code and handover documents; see the [plugin changelog](plugins/agensia-harness/CHANGELOG.md). Earlier: 1.3.0 added `research-pod` and `spec-pod` before `make-pod`; 1.2.1 (13 November 2026) added contents lists to nine long `make-pod` references ([audit record](docs/AUDIT-2026-11-13.md)).

<!-- BEGIN BUNDLE CATALOG -->
## Department map

These are intended users of the plugins. PMO means project management; GTM means sales and marketing.

| Plugin | Intended departments | Skills |
|---|---|---|
| [agensia-harness](plugins/agensia-harness/README.md) | Engineering, PMO, Operations | 3 |

**1 plugins · 3 top-level skills.** Nested helper skills are bundled resources, not separate catalog entries.

[Browse every skill](docs/skill-catalog.md) · [Name migration](docs/skill-name-migration.json)

Catalog fingerprint: `ab1d8c680f701d47caae2c4c05eb93e8f841e6ec6ae36c2decd633148b291067`.
<!-- END BUNDLE CATALOG -->
