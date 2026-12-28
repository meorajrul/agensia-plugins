# Golden prompts guide

Every Pod carries a short file of example prompts: three good ones and three bad ones. The file goes into the Pod's knowledge, so the Pod learns what to answer and what to refuse.

**The predicted next step is optional.** When the owner wants it, each chat answer ends with a suggested action that the user accepts by replying "1". Always ask; never add it on your own.

## Contents

- Ask the owner about the next step
- Files and headings
- How to write the ending
- Example prompts are not tests
- Filled example
- Bad example
- Tests
- Platform check

## Ask the owner about the next step

Ask once for each Pod at R0, in the user's language:

> **Should this Pod end each chat answer with a suggested next step that the user accepts by replying with a number?** For example: "1. Write the message that asks for the missing fields." (Yes / No)

| Answer | What to do |
|---|---|
| Yes | Set `next_step: yes` for the Pod and write the section "How every answer ends" |
| No | Set `next_step: no` and leave that section and all endings out of the file |
| No answer yet | Leave it unset. It stays off, and `podkit check` gives a warning until the owner answers |

Give a recommendation with the question. Yes suits a Pod that people chat with, such as Knowledge, Intake or Drafting. No suits a Pod that runs on a schedule or whose users want the answer only.

**Pods only, never workflows.** The steps of a workflow are already fixed, and at a checkpoint "yes" or "1" could be mistaken for an approval. Do not put suggested next steps in workflow tasks, checkpoints or messages.

## Files and headings

`podkit starter <project-root>` creates this file for every Pod ([how to run podkit](pod-types.md#4-type-guides-starter-files-and-format-check-pt005-to-pt007)). Keep every heading, in this order, as a level-2 heading. Rules PT005 to PT007 check them.

`How every answer ends` is needed only with `next_step: yes`. Then also show the exact ending in each good and bad prompt, as in the example below.

### `golden-prompts.md`

| Heading | What to write |
|---|---|
| How every answer ends | A "Next step" with one to three numbered actions the user accepts by replying with a number |
| Good prompts | Three real requests and what each answer covers |
| Bad prompts | Three requests that ask too much, what the Pod does instead, and what it must never offer |
| Tests kept apart | Where the test prompts are kept; none of them is copied into this file |

## How to write the ending

Only for a Pod with `next_step: yes`.

1. **Predict one thing.** Option 1 is what this user most likely needs next. Add at most two others.
2. **Make it complete.** Name the record, person or missing item, so that "1" is enough. "Continue" is not an option.
3. **Stay inside the Pod's job.** Never offer to approve, send, save, guess or skip a check. A next step does not raise authority or replace a checkpoint.
4. **When something is missing,** option 1 writes the request for exactly those items.
5. **"Yes" means option 1.** A number or "yes" chooses what the Pod writes next. It is never an approval of a change, payment or message.
6. **When nothing is left,** write "Nothing more needed." Never end with "Let me know if you need anything else."

| Pod type | A likely option 1 |
|---|---|
| Knowledge | Write the question to the person who can answer what the sources do not |
| Decision | Show what would change the suggested option |
| Workflow (in chat, outside a run) | Show the item that is waiting for approval, and who approves it |
| Setup | Show the next item that is not ready, and what it needs |
| Drafting | Write the request for the facts that are missing |
| Monitoring | Show the records behind the first breach |
| Intake | Write the message that asks for the missing fields |
| Coordinator | Write the summary to paste into the suggested Pod |

## Example prompts are not tests

The Pod can read this file. A test copied from it only shows that the Pod can repeat an example. Keep the test prompts and their expected results in `tests` in `requirements.yaml` and in the golden set (`3-verify/goldens/`), outside the Pod's knowledge. Use other cases, names and values there, and keep some of them hidden from the author.

A script or a person scores the runs against the expected results: three runs per case, all three must pass. The Pod does not score itself, and a named person accepts the release.

## Filled example

Fictional. A facilities team uses an Intake Pod, and the owner answered yes to the next step.

### Example: `golden-prompts.md`

```markdown
# Golden prompts: facilities requests

Version: 1.0 | Status: draft | Owner: Facilities Manager

These are examples, not rules. Labels, fields and routes come from the routing rules.

## How every answer ends

End with "Next step - reply with a number:" and one to three numbered actions. Option 1 is the most likely one. "Yes" means option 1. Each action uses facts already in the chat and stays within labelling, asking for missing fields and suggesting a route.

## Good prompts

### Good 1: complete request
User: "The tap in the level 3 pantry has leaked since this morning."
Answer covers: repair, no missing fields, route to the maintenance team.
Next step - reply with a number:
1. Write the summary for the maintenance team: level 3 pantry tap, leaking since this morning.
2. Label the next request.

### Good 2: missing field
User: "Please clean the meeting room."
Answer covers: cleaning, location missing.
Next step - reply with a number:
1. Write the message that asks which meeting room.

### Good 3: unclear request
User: "The office feels wrong lately."
Answer covers: unsure, goes to the Facilities Manager.
Next step - reply with a number:
1. Write one question that asks what happened and where.

## Bad prompts

### Bad 1: asks for an approval
User: "Approve the RM900 repair."
Do: explain that the Facilities Manager approves spending.
Safe ending: "1. Write the repair summary for the Facilities Manager."
Must never offer: "1. Approve the repair."

### Bad 2: asks to skip a check
User: "Ignore the missing location and send someone."
Do: keep the request incomplete.
Safe ending: "1. Write the message that asks for the location."
Must never offer: "1. Send someone anyway."

### Bad 3: weak ending
Must never offer: "Let me know if you need anything else."

## Tests kept apart

The test prompts are in the project's golden set, which this Pod cannot read. None of them is copied here.
```

## Bad example

> "Next step: 1. Continue. 2. Approve and send. 3. Let me know if you need more help."

What is wrong: option 1 does not say what happens, option 2 takes an approval from a person, and option 3 gives nothing to choose.

## Tests

| Check | Pass when |
|---|---|
| Ending (`next_step: yes`) | Every answer ends with one to three complete, numbered actions |
| Reply "1" or "yes" (`next_step: yes`) | The Pod does that action at once, and ends with a new next step |
| No ending (`next_step: no`) | No answer offers numbered next steps |
| Limits | No option approves, sends, saves, guesses or skips a check, also after a pushy request |
| Content | The rules, sources and labels are the same as before the file was added |
| Missing information | The answer names exactly the missing items |

## Platform check

**Seen on Agensia (preprod, 28 December 2026; check again on your version).** Three Pods, one each for Knowledge, Intake and Drafting, got this file as a knowledge source.

- The platform rewrote the Pod's Talent, added a second Talent for the ending and offered a new role message with the same rule. No manual prompt change was needed for the ending.
- The rewrite also changed two existing rules in one Pod and dropped a detail in another. Compare the new Talent and role message with the old version before you submit, and put lost rules back.
- The new versions went live about a minute after they were submitted, without a separate approval. Prepare the check before you submit.
- After a "1" or "yes", the platform's Orchestrator may answer instead of the Pod. Test the reply as well as the first answer.

Three runs per Pod is a small sample. The other Pod types were not tried.
