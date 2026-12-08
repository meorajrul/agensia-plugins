# Agensia Plugins

Skills for designing **governed AI agents for any agent platform**, from the first client conversation to a tested, handed-over design. The governed agent you design is called a Pod: a Pod on Agensia, an agent, assistant or GPT elsewhere. The method is platform-neutral, with ready-made profiles for generic, Agensia, Claude Agent SDK, OpenAI Agents and ChatGPT.

The collection ships one plugin, **`agensia-harness`**, with three skills that run in sequence:

| Step | Skill | Use it when you need to… | You get |
|---|---|---|---|
| 1 | [`research-pod`](plugins/agensia-harness/skills/research-pod/SKILL.md) | Understand what a client really wants: from your own user research, meeting transcripts and similar projects on the web | A cited research base, 2–3 candidate directions and a client-confirmed playback |
| 2 | [`spec-pod`](plugins/agensia-harness/skills/spec-pod/SKILL.md) | Agree *what* will be built, in a form that can be tested and signed | `requirements.yaml` plus a visual handover pack: PRD, User and Role Matrix, FDS, story cards, acceptance plan |
| 3 | [`make-pod`](plugins/agensia-harness/skills/make-pod/SKILL.md) | Design the agent itself: instructions, capabilities, authority, knowledge, workflows, tests and handoff | A platform-neutral design pack plus an adapter for your platform, knowledge packs, workflow registry, golden tests and a signed contract |

Each step can also run on its own. Steps 1 and 2 are recommended for external clients, vague requests, or when the builder is not the process owner.

## Overview

```mermaid
flowchart LR
  subgraph IN["Inputs"]
    UR["Your user research"]
    TR["Client meetings<br/>and transcripts"]
    WEB["Similar projects<br/>on the web"]
    DOC["Client documents,<br/>SOPs, systems"]
  end

  subgraph CHAIN["agensia-harness"]
    R["1 · research-pod<br/>Discover"]
    S["2 · spec-pod<br/>Specify"]
    M["3 · make-pod<br/>Build · Verify · Operate"]
    R -- "research index<br/>(cited IDs)" --> S
    S -- "requirements.yaml<br/>(signed baseline)" --> M
  end

  subgraph OUT["Outputs"]
    H["Handover pack<br/>PRD · User matrix · FDS"]
    P["Agent design<br/>instructions · capabilities · workflows"]
    T["Golden tests and<br/>run records"]
  end

  NP["Your agent platform (non-production):<br/>generic · Agensia · Claude · OpenAI · ChatGPT"]
  HUM(["Accountable human<br/>approves every gate"])

  IN --> R
  S --> H
  M --> P
  M --> T
  P --> NP
  HUM -.-> R
  HUM -.-> S
  HUM -.-> M
```

Every fact is traced to who said it, every agent action has an explicit authority level, every requirement has a test, and nothing moves forward without a named human approving the gate.

## Works with

**Hosts that can run the skills** (any host that supports the Agent Skills format). Step-by-step setup is in the [installation guide](docs/INSTALL.md).

| Host | Install route |
|---|---|
| Claude Code | Plugin marketplace |
| claude.ai and Claude Desktop | Marketplace, skill ZIPs or plugin ZIP |
| OpenAI Codex | Plugin marketplace or `.agents/skills/` |
| ChatGPT | Skill ZIP upload |
| Gemini CLI | `gemini skills install` |
| GitHub Copilot | Plugin marketplace or `.agents/skills/` |
| Cursor and other Agent Skills hosts | Copy skills to `.agents/skills/` |

**Platforms you can design for** (set with `podkit init --platform`; the default is `generic`):

| Profile | Design for |
|---|---|
| `generic` | Any platform, or one not chosen yet; the design converts later without rework |
| `agensia` | The Agensia platform: Pod spec, ontology packs, upload set, Workflows |
| `claude-agent-sdk` | Claude Agent SDK, Claude Code subagents and skills |
| `openai-agents` | OpenAI Agents SDK and the Responses API |
| `chatgpt` | ChatGPT plugins, skills and workspace agents |

Every profile starts from the same generic design; only the adapter differs. See [platform profiles](plugins/agensia-harness/skills/make-pod/references/platform-profiles.md).

## How a project runs

The three skills follow one lifecycle, adapted from the general AI-agent harness lifecycle: **scope → design → build → verify → operate → evolve**. On any platform, the platform is the *inner* harness and the design pack these skills produce is the *outer* harness.

```mermaid
flowchart LR
  P0["0 Discover<br/>research-pod<br/>gates D0–D3"] --> P1["1 Specify<br/>spec-pod<br/>gates R0–R3"]
  P1 --> P2["2 Build<br/>make-pod<br/>gates G0–G6"]
  P2 --> P3["3 Verify<br/>gate G7"]
  P3 --> P4["4 Operate<br/>gate G8"]
  P4 --> P5["5 Evolve<br/>change control"]
  P5 -. "repeated issue →<br/>better rule or check" .-> P1
  P5 -.-> P2
  P5 -.-> P3
```

Every new project gets the same folder, so anyone can find any artefact:

```text
<project>/
├── README.md, pod-project.yaml   status board and manifest (gates, baselines)
├── 0-research/                   Step 1: raw inputs, sources, evidence, benchmark, synthesis, playback
├── 1-requirements/               Step 2: requirements.yaml, PRD, user matrix, FDS, stories, baseline
├── 2-pod/                        Step 3: agent spec, harness, knowledge, workflows, platform adapters
├── 3-verify/                     golden tests, run records
├── 4-operate/                    Pod Contract, deployment handoff, operating playbook
├── 5-evolve/                     change requests, steering log
└── handover/                     rendered handover for humans
```

A visual guide to the lifecycle is in [docs/agensia-harness-lifecycle.html](docs/agensia-harness-lifecycle.html).

## Quick start

**1. Install.** In Claude Code:

```sh
claude plugin marketplace add meorajrul/agensia-plugins
claude plugin install agensia-harness@agensia-plugins
```

For Claude Desktop, OpenAI Codex, ChatGPT, Gemini CLI, GitHub Copilot, Cursor and manual installs, see the [installation guide](docs/INSTALL.md).

**2. Start a project.** For example:

> *Use research-pod to start discovery for an invoice-approval agent for Acme. We will build on the OpenAI Agents SDK. Here are two meeting transcripts and their AP policy.*

The skill creates the project folder, registers your material, asks the clarifying questions it needs and stops at gate D0 for your approval.

**3. Continue through the gates.** Each gate ends with the same question — *"Gate X — name: approve, or tell me what to change?"* — and only an explicit approval moves the work on. Then:

> *Use spec-pod to write the requirements pack from the confirmed research.*
>
> *Use make-pod to design the agent from the signed requirements.*

## Project toolkit

Each skill includes `scripts/podkit.py` (Python 3.10+; a YAML reader is bundled). The skills run it for you; you can also run it yourself:

| Command | What it does |
|---|---|
| `init` | Create the project folder for a platform with `--platform` (never overwrites) |
| `status` | Show phase, gates, counts and the next step |
| `check` | Validate research, requirements or agent design; every finding has a code and a fix |
| `generate` | Rebuild traceability, role matrices and diagrams from `requirements.yaml` |
| `baseline` / `diff` | Freeze a signed requirements version; compare a change against it |
| `handover` | Build the single-file HTML handover pack |

Usage: `python3 -I <skill-dir>/scripts/podkit.py <command> <project-folder>`. A clean check is a sensor result, never an approval.

## Safety boundary

**These skills never create or push changes to production, on the target platform (Agensia or any other) or in any downstream system.** They draft locally by default. Any platform operation needs separate authorisation and a verified non-production target, for the platform and every downstream system. Irreversible, financial, legal, clinical or personnel actions are never delegated above "agent prepares, human approves each one". No gate approval or user request overrides this.

## Who it is for

```mermaid
flowchart LR
  A["Agensia platform skills"] --> H["Agensia Harness"]
  H --> E["Engineering"]
  H --> P["PMO"]
  H --> O["Operations"]
```

Solution architects, consultants and delivery teams who design governed agents for clients or internal process owners, on any platform. Bring your own process material, approved sources and accountable owner; no customer data or environment configuration is bundled.


## Documentation

| Read | For |
|---|---|
| [Plugin guide](plugins/agensia-harness/README.md) | What each skill produces, platform profiles, key concepts, references |
| [Installation](docs/INSTALL.md) | Claude, OpenAI Codex, ChatGPT, Gemini CLI, Copilot, Cursor and manual install |
| [Portability](docs/PORTABILITY.md) | Using the skills in other hosts; local checks and exports |
| [Lifecycle guide](docs/agensia-harness-lifecycle.html) | Visual overview of phases, harness layers and the project folder |
| [Changelog](plugins/agensia-harness/CHANGELOG.md) | Release history |
| [Attribution](plugins/agensia-harness/ATTRIBUTION.md) | Concepts and inspiration |
| [Maintainers](AGENTS.md) | Authoring rules, validation and release process |

Releases and installable ZIPs: [GitHub Releases](https://github.com/meorajrul/agensia-plugins/releases/latest).

## Licence

[Apache License 2.0](LICENSE). Copyright © 2026 Meor Ajrul.

<!-- BEGIN BUNDLE CATALOG -->
## Department map

These are intended users of the plugins. PMO means project management; GTM means sales and marketing.

| Plugin | Intended departments | Skills |
|---|---|---|
| [agensia-harness](plugins/agensia-harness/README.md) | Engineering, PMO, Operations | 3 |

**1 plugins · 3 top-level skills.** Nested helper skills are bundled resources, not separate catalog entries.

[Browse every skill](docs/skill-catalog.md) · [Name migration](docs/skill-name-migration.json)

Catalog fingerprint: `c8ffcb685bf8528d592f916e01927f6a0a71f4c0d1915d64339b4d0203edb101`.
<!-- END BUNDLE CATALOG -->
