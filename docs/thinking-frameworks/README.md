# Thinking frameworks

Use these five checks when planning a Pod. Each skill includes the checks it needs.

| Question | Check |
|---|---|
| Did we miss a step or count it twice? | Coverage and overlap |
| How often does this happen and how serious is a mistake? | Risk and frequency |
| Can we undo the action? | Reversibility |
| Who prepares, approves and follows up? | Responsibility |
| Which choices qualify, and why would a person prefer one? | [Decision Desk option comparison](../../plugins/agensia-harness/skills/make-pod/references/decision-desk.md) |

To update a check, edit [frameworks.json](frameworks.json). Assign checks to skills in [skill-map.json](skill-map.json). Run `python3 scripts/thinking_frameworks.py`, then rebuild the catalog and run the [checks](../PORTABILITY.md).
