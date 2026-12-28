# Agensia Plugins

**What should your AI assistant do, and when should it ask you first?**

Agensia Harness is a set of three free skills for Claude, Codex, Gemini CLI and other AI apps. They interview you, turn your answers into rules, and write the instructions, permissions, approval steps and tests for an AI assistant with one job. We call that assistant a **Pod**.

You get files to review. You do not need the Agensia platform to use them.

## Start in two minutes

In Claude Code:

```sh
claude plugin marketplace add meorajrul/agensia-plugins
claude plugin install agensia-harness@agensia-plugins
```

Then say what you need in your own words:

> Use research-pod to help me plan meetings. We spend too much time finding rooms. I want to see the options and choose the room myself.

[Other apps and downloads](docs/INSTALL.md) · **[See a full example, from request to result](docs/EXAMPLE.md)**

## Choose a starting point

<!-- BEGIN BUNDLE CATALOG -->
| My task | Skill | What I get |
|---|---|---|
| Understand a problem | [`research-pod`](plugins/agensia-harness/skills/research-pod/SKILL.md) | A summary of the evidence, open questions and possible approaches |
| Agree on the rules | [`spec-pod`](plugins/agensia-harness/skills/spec-pod/SKILL.md) | A list of requirements, who approves each choice and how to test it |
| Design or review an assistant | [`make-pod`](plugins/agensia-harness/skills/make-pod/SKILL.md) | Instructions, permissions, approval steps and test cases |
<!-- catalog 1b77f4d31040b7c535b05b0dec8c1584683375a447ad94d3abaf6b62aae79bfd -->
<!-- END BUNDLE CATALOG -->

Start wherever you have enough information.

**Small and low risk?** Use the **Lite path**: one page, 20 test requests and two approvals. It is for assistants that only answer or draft for people inside your organisation, with no personal or confidential data and no effect on anyone's pay, job, health, safety or rights. Say "Use make-pod Lite to…". [See the Lite path and a filled example](plugins/agensia-harness/skills/make-pod/references/lite-path.md).

## What a decision looks like

Suppose you need a room for **12 people at 10 am**. It must be available and big enough. Of the rooms that qualify, you prefer a shorter walk. These are sample figures.

| Room | Available at 10 am | Seats | Walk | What you see |
|---|---|---:|---:|---|
| A | Yes | 8 | 1 min | **Blocked** · Too small |
| B | Yes | 14 | 4 min | **Eligible** · Fits everyone |
| C | Unconfirmed | 16 | 2 min | **Hold** · Check availability |

Room B is the only confirmed fit. Room C could be closer. You can choose B, ask for the missing information or decline. The assistant waits for your decision. Choosing a room does not book it.

The skills design this comparison for you. On the Agensia platform it runs in a feature called **Decision Desk**. On other platforms you get the same comparison as a review form. For a choice you make again and again, `make-pod` writes the rules once in a [decision SOP](plugins/agensia-harness/skills/make-pod/assets/template-decision-sop.md). [See the decision guide](plugins/agensia-harness/skills/make-pod/references/decision-desk.md).

## Pod types

There are eight kinds of Pod. One answers questions, one compares options, one drafts text, and so on. Each kind has a limit on what it may do and a guide with a filled example. Several Pods delivered together are a **Pack**.

[See the eight kinds and how to choose](plugins/agensia-harness/skills/spec-pod/references/pod-types.md)

## What this does not do

- **It does not lock anything.** The skills tell the assistant to draft locally and to refuse production changes. That is an instruction, not a technical control. Give the assistant no production access, and enforce approvals in your own systems.
- **It does not prove compliance** with any law or standard, and it is not legal advice.
- **It does not replace testing.** A clean check means the structure is right. A person still decides whether the content is.

## What has been tested

| Item | Status |
|---|---|
| `podkit` checks and packaging | Automated tests run on every change |
| Installing the plugin | Checked in Claude Code, Codex, Gemini CLI and GitHub Copilot CLI. Other apps: see the [install guide](docs/INSTALL.md) |
| Same brief, three separate AI agents | All 47 required headings, the Pod types and the authority limits matched. One brief, one AI model, December 2026 |
| Evaluation scenarios for the skills | Written, not yet run and published |
| One Pod handing work to another | Not tested on any platform |

## How the work moves forward

```mermaid
flowchart TD
  A["Describe one task"] --> B{"Is the need clear?"}
  B -- No --> C["Check the evidence and ask the owner"]
  C --> B
  B -- Yes --> D["Agree on limits and tests"]
  D --> E["Design the assistant and try sample cases"]
  E --> F{"Does the owner accept the results?"}
  F -- "Revise" --> D
  F -- Yes --> G["Hand over the design"]
```

[Plugin guide](plugins/agensia-harness/README.md) · [Skill catalog](docs/skill-catalog.md) · [Project walkthrough (download, then open in a browser)](docs/agensia-harness-lifecycle.html) · [Packaging and checks](docs/PORTABILITY.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Using Agensia? You can add optional [company and Pod compliance rules](plugins/agensia-harness/README.md#optional-agensia-compliance).

## Licence and credits

[Apache License 2.0](LICENSE). Copyright © 2026 Meor Ajrul. The bundled YAML reader has its own [licence](shared/podkit/_vendor/PyYAML-LICENSE). This work builds on ideas from other people: see the [credits](plugins/agensia-harness/ATTRIBUTION.md).
