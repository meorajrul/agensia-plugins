# Agensia Harness

Use this plugin to plan an AI assistant, called a **Pod**. Start with one task. Decide what a good result looks like, which rules it must follow and who has the final say.

[See an example](../../docs/EXAMPLE.md) · [Installation](../../docs/INSTALL.md) · [All skills](../../docs/skill-catalog.md) · [Checks and exports](../../docs/PORTABILITY.md)

## Pick the help you need

<!-- BEGIN SKILL CATALOG -->
| My task | Skill | What I get |
|---|---|---|
| Understand a problem | [`research-pod`](skills/research-pod/SKILL.md) | A summary of the evidence, open questions and possible approaches |
| Agree on the rules | [`spec-pod`](skills/spec-pod/SKILL.md) | A list of requirements, who approves each choice and how to test it |
| Design or review an assistant | [`make-pod`](skills/make-pod/SKILL.md) | Instructions, permissions, approval steps and test cases |
<!-- catalog 1b77f4d31040b7c535b05b0dec8c1584683375a447ad94d3abaf6b62aae79bfd -->
<!-- END SKILL CATALOG -->

### 1. Understand the problem

> Use research-pod with these meeting notes. Where do we lose time when choosing a room? Which facts still need checking?

You get a short summary to confirm or correct, backed by the original notes. The skill separates what people said from assumptions and compares possible approaches. It asks who can confirm each rule.

### 2. Agree on the rules

> Use spec-pod to describe a room finder. It must seat everyone at the requested time. A short walk is a preference. I want to choose the room.

You get a plan that people can check. Each rule has a test. For a group of 12, a room with 12 seats passes the size check, 11 fails and an unknown capacity needs checking. After approval, proposed changes are compared with the signed version.

### 3. Design and test the assistant

> Use make-pod to design the room finder for Agensia. Show me which rooms qualify and why. Never make a booking.

You get instructions, permitted actions, a step-by-step workflow and test cases. The skill asks for approval at each design checkpoint. It records the difference between a proposed control and a control verified in a test environment.

### Small and low risk? Use Lite

> Use make-pod Lite for an assistant that answers staff questions from our office guide.

You get one page, 20 test requests and two approvals. Six conditions decide whether it fits, for example internal users only, no personal or confidential data, and no effect on anyone's health, safety, pay or rights. [Lite path](skills/make-pod/references/lite-path.md)

## When a person needs to decide

Ordinary sign-off goes straight to the reviewer. Use **Decision Desk** when an agreed rule or calculation determines which choices qualify or how they compare.

| Question | How to use the answer |
|---|---|
| What must be true? | Exclude choices that fail a required condition. Hold choices with missing proof. |
| What would be better? | Compare the remaining choices on the same measures, such as time or cost. |
| What could go wrong? | Show uncertainty, who is affected and whether the action can be undone. |
| Who decides? | Show the evidence and trade-offs. Wait for the assigned person to choose, decline or ask for more information. |

For a choice that comes up repeatedly, `make-pod` recognises a **Decision Pod** and writes a decision SOP. It covers the options, gates, calculation, authority, exceptions, tests and monitoring. The review form then records each case.

[How a Decision Pod is recognised](skills/make-pod/references/decision-pod.md) · [Decision SOP template](skills/make-pod/assets/template-decision-sop.md) · [A worked comparison](skills/make-pod/references/decision-desk.md) · [Blank review form](skills/make-pod/assets/template-decision-review.md) · [Thinking frameworks](skills/make-pod/references/thinking-frameworks.md)

### Optional Agensia compliance

**Company Compliance** starts off. Turning it on adds rules for all Pods. **Pod Compliance** is optional and can add restrictions for one Pod even when company rules are off. A Pod cannot loosen an active company rule. For every “do not” rule, specify a safe next step. For example, show available rooms and leave the booking to a person.

## What the assistant may do

| Level | What it means |
|---|---|
| HL0 | Read information and report what it finds |
| HL1 | Draft or recommend something for a person to handle |
| HL2 | Prepare an action and wait for a person to approve that exact action |
| HL3 | Perform agreed, reversible actions within tested limits |
| HL4 | Run an established process within approved limits and escalate exceptions |

New Pods start at HL0, HL1 or HL2. Irreversible, financial, legal, clinical and personnel actions always require a person and never exceed HL2. The skills tell the assistant to **draft locally and refuse production changes**. That is an instruction, not a technical lock, so give the assistant no production access. Work on a test system needs separate permission and verification that every connected system is safe for testing.

## Pod types

In `spec-pod` every outcome gets one **Pod type**, chosen with the owner at the first gate, and the Pod is named after its main outcome. A Pack ships one **Setup** Pod alongside the work Pods. Every Pod also carries **golden prompts**: good and bad examples that teach it what to answer and what to refuse. You choose for each Pod if its answers end with a suggested next step that people accept by replying "1".

| Type | What it ends with | Highest authority |
|---|---|---|
| Knowledge | A cited answer, or "not in the sources" | HL0 read only |
| Decision | Options checked against set criteria, with one suggested | HL2 prepares for approval |
| Workflow | One named output, plus a receipt for any change made | HL2 prepares for approval |
| Setup | A working workspace and a setup record | HL2 prepares for approval |
| Drafting | A draft for a person to edit and approve | HL1 advises |
| Monitoring | An alert or digest, or "nothing to report" | HL0 read only |
| Intake | A sorted, labelled and routed request | HL1 advises |
| Coordinator | A request passed to the right sub-Pod | HL1 advises |

The type sets the ceiling for proposed authority (it never raises it) and the files each Pod must carry. Each Pod's type artefacts live in `1-requirements/pod-type-artefacts/<pod-slug>/`; `podkit check --scope spec` rules PT001–PT008 point out missing type details, ceiling mismatches, missing or incomplete files, headings that differ from the template and wrong parent and sub-Pod links. `podkit starter` creates the files with their fixed headings, and each type has its own guide with a filled example and a bad example. When a Pod gets too big, split its files first. Split the Pod only when the owner, users or authority differ, then add a Coordinator if users cannot tell which Pod to open. When no user matrix is supplied, `spec-pod` builds a proposed eight-level access-right ladder in the user matrix: restricted information is closed for everyone, and opens to one role only for a recorded job need with an approver and an end date. An approved client matrix replaces that ladder. A Pod can always be given less authority than its type allows.

[Pod types and typed outcomes](skills/spec-pod/references/pod-types.md)

Guides: [Knowledge](skills/spec-pod/references/pod-type-knowledge.md) · [Decision](skills/spec-pod/references/pod-type-decision.md) · [Workflow](skills/spec-pod/references/pod-type-workflow.md) · [Setup](skills/spec-pod/references/pod-type-setup.md) · [Drafting](skills/spec-pod/references/pod-type-drafting.md) · [Monitoring](skills/spec-pod/references/pod-type-monitoring.md) · [Intake](skills/spec-pod/references/pod-type-intake.md) · [Coordinator](skills/spec-pod/references/pod-type-coordinator.md) · [Golden prompts for every Pod](skills/spec-pod/references/golden-prompts.md)

## Where to find the work

| Folder | What to look for |
|---|---|
| `0-research/` | Original material, evidence, open questions and the confirmed summary |
| `1-requirements/` | Agreed rules in `requirements.yaml`, responsibilities, designs, sign-off and tests |
| `2-pod/` | Instructions, knowledge, tools, permissions, workflow and approval routes |
| `3-verify/` | Test cases, expected results and what actually happened |
| `4-operate/` | Handover, operating instructions and accountability |
| `5-evolve/` | Proposed changes and the checks to repeat |
| `handover/` | A single HTML review pack |

Start with the [generic design](skills/make-pod/references/profile-generic.md) when you have no platform in mind. The [platform guide](skills/make-pod/references/platform-profiles.md) explains how to adapt it. For Agensia, use the [configuration guide](skills/make-pod/references/profile-agensia.md).

<details>
<summary>Technical guides and checks</summary>

- [Project folders and commands](skills/make-pod/references/project-layout.md)
- [Checking evidence](skills/research-pod/references/evidence-and-verification.md)
- [Writing and checking requirements](skills/spec-pod/references/requirements-as-code.md)
- [Pod types and typed outcomes](skills/spec-pod/references/pod-types.md)
- [Workflow approvals and recovery](skills/make-pod/references/workflow-execution-contract.md)
- [Write path and write relay](skills/make-pod/references/write-relay-pattern.md)
- [ERP write relay example](skills/make-pod/references/example-erp-write-relay.md)
- [Credits](ATTRIBUTION.md)
- [Evaluating the assistant](skills/make-pod/references/pod-evaluation.md)

Each skill includes `scripts/podkit.py` for Python 3.10 or later. Use `status` to see the next step, `generate` to refresh tables, `check` to find problems and `handover` to build the review pack. A successful check never grants approval. The HTML pack loads formatting libraries from a public content delivery network and displays the source text offline.

</details>

[Apache License 2.0](../../LICENSE) · [Bundled YAML reader licence](skills/make-pod/scripts/_vendor/PyYAML-LICENSE)
