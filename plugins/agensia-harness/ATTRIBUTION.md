# Attribution — concepts and inspiration

Agensia Harness 1.4.0 was shaped by public work on research skills, requirements skills and agent harness engineering. This page credits those sources and states what was and was not taken.

**No third-party text, templates, schemas or code are included; all content is written for this plugin.** Where a source is under a non-commercial licence, only general ideas informed our design and no material was copied.

## Concepts and inspiration

| Source | Licence | What informed us (in our words) |
|---|---|---|
| [Weizhena/Deep-Research-skills](https://github.com/Weizhena/Deep-Research-skills) | MIT, Copyright (c) 2026 Lan Zheng | Outline-first research: decide the items and the fields to fill before searching (our benchmark matrix of items × fields). |
| [imbad0202/academic-research-skills](https://github.com/imbad0202/academic-research-skills) | CC BY-NC 4.0 | Ideas only, no material copied: claim verification, a contradiction register and a commitment ladder. It credits [Yila-AI/sci-ssci-skills](https://github.com/Yila-AI/sci-ssci-skills) and Stanford OVAL STORM / Co-STORM, which also inform the multi-perspective questioning idea. |
| [luwill/research-skills](https://github.com/luwill/research-skills) | MIT (per its README) | A claim ledger, written selection rationale and a non-overwriting project initialiser. |
| [orchestra-research/AI-research-SKILLs](https://github.com/orchestra-research/AI-research-SKILLs) | MIT, Copyright (c) 2025 Claude AI Research Skills Contributors | Ideation frameworks: diverge with several lenses, then converge with kill criteria. |
| [snarktank/ralph](https://github.com/snarktank/ralph) | MIT | Turning a requirements document into small structured stories that carry a pass flag. |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | MIT | Product requirements and specification patterns. |
| [jamesrochabrun/skills](https://github.com/jamesrochabrun/skills) | MIT | Requirements templates paired with validation. |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | MIT | Requirements review practice. |
| [deanpeters/Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) | CC BY-NC-SA 4.0 | Ideas only, no material copied: product-management skill structure. |
| [nandanosql/prd_generator_skill](https://github.com/nandanosql/prd_generator_skill) | No licence file | Ideas only, nothing copied: a guided questionnaire approach to requirements. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | Skill folder layout and the convention of shipping a check script with the skill. |

## Conceptual basis

The **Agensia Harness Lifecycle** is our adaptation of the "AI Harness Lifecycle" synthesis of public harness-engineering writing: Anthropic and OpenAI engineering guidance on agent harnesses, Birgitta Böckeler's guides-and-sensors framing at Thoughtworks, LangChain's agent harness work and the Agent Harness Engineering survey. We took the ideas (six lifecycle phases, seven layers, guides and sensors, a steering loop) and mapped them to Agensia components in our own words.

## Local adaptations

- Idea names were adapted to the Agensia vocabulary (Pods, Talents, Workflows, harness levels, gates).
- The toolkit (`podkit`), rule codes, ID scheme, schemas and templates were written for this plugin.
- Third-party licences, where they apply, remain with their owners. This plugin's own licence is stated in its manifests.
