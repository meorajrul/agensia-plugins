# Agensia Plugins

**What should your AI assistant do, and when should it ask you first?**

Agensia Harness helps you answer both questions before you connect an assistant to real work. We call an assistant with a specific job a **Pod**. You can design one for Agensia or another platform.

## Choose a starting point

<!-- BEGIN BUNDLE CATALOG -->
| My task | Skill | What I get |
|---|---|---|
| Understand a problem | [`research-pod`](plugins/agensia-harness/skills/research-pod/SKILL.md) | A summary of the evidence, open questions and possible approaches |
| Agree on the rules | [`spec-pod`](plugins/agensia-harness/skills/spec-pod/SKILL.md) | A list of requirements, who approves each choice and how to test it |
| Design or review an assistant | [`make-pod`](plugins/agensia-harness/skills/make-pod/SKILL.md) | Instructions, permissions, approval steps and test cases |
<!-- catalog b47a1d83f944c3e10cd143d5866ff9668da93e6ac6a2d160b1bd6e6d0e440245 -->
<!-- END BUNDLE CATALOG -->

Start wherever you have enough information. [Install the plugin or one skill](docs/INSTALL.md), then describe one example in your own words.

> Use research-pod to help me plan meetings. We spend too much time finding rooms. I want to see the options and choose the room myself.

## What a decision looks like

Suppose you need a room for **12 people at 10 am**. It must be available and big enough. Of the rooms that qualify, you prefer a shorter walk. These are sample figures.

| Room | Available at 10 am | Seats | Walk | What you see |
|---|---|---:|---:|---|
| A | Yes | 8 | 1 min | **Blocked** · Too small |
| B | Yes | 14 | 4 min | **Eligible** · Fits everyone |
| C | Unconfirmed | 16 | 2 min | **Hold** · Check availability |

**Decision Desk** puts calculated choices side by side. Room B is the only confirmed fit. Room C could be closer. You can choose B, ask for the missing information or decline. The assistant waits for your decision. Approval to choose a room does not book it.

For a decision you make again and again, `make-pod` writes the rules once in a [decision SOP](plugins/agensia-harness/skills/make-pod/assets/template-decision-sop.md).

[See the decision guide and worked example](plugins/agensia-harness/skills/make-pod/references/decision-desk.md) · [Use a blank decision form](plugins/agensia-harness/skills/make-pod/assets/template-decision-review.md)

## Pod types

In `spec-pod` every outcome gets one type: Knowledge, Decision, Workflow, Setup, UAT, Drafting, Monitoring, Intake or Coordinator. The Pod is named after its main type, and a Pack includes one Setup Pod and one UAT Pod. The type sets the highest authority an outcome may ask for (knowledge and monitoring read only; intake, drafting, UAT and coordinator advise; workflow, decision and setup prepare actions for a person to approve) and the files each Pod must carry. Each type has its own guide with fixed headings, a filled example and a bad example. `podkit starter` creates the files, and `podkit check` flags missing type details, ceiling mismatches, missing files and headings that differ from the template. A large Pack can use one Coordinator that routes to sub-Pods without approving or changing anything.

[Pod types and typed outcomes](plugins/agensia-harness/skills/spec-pod/references/pod-types.md)

## Optional Agensia compliance rules

- **Company Compliance is off by default.** When enabled, its rules apply to every Pod. For example, keep attendee details inside the company.
- **Pod Compliance is optional.** A room finder can show options but must never book a room. A Pod can add limits and cannot relax company rules.

Existing permissions and human approvals still apply with both settings off. These skills prepare and test a design. They never change a live system.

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

[Plugin guide](plugins/agensia-harness/README.md) · [Skill catalog](docs/skill-catalog.md) · [Project walkthrough](docs/agensia-harness-lifecycle.html) · [Packaging and checks](docs/PORTABILITY.md) · [Maintainer guide](AGENTS.md)

## Licence

[Apache License 2.0](LICENSE). Copyright © 2026 Meor Ajrul. The bundled YAML reader includes its [licence](shared/podkit/_vendor/PyYAML-LICENSE).
