# Which options can I choose in Decision Desk?

For a recurring decision, write the standing rules first in the [decision SOP](../assets/template-decision-sop.md). The [Decision Pod guide](decision-pod.md) shows when one is needed. This page prepares one case.

Use Decision Desk on Agensia when a rule or calculation affects a choice. For a simple “Is this draft ready?”, ask the reviewer directly. On another platform, use the same [review form](../assets/template-decision-review.md) with its supported decision service.

## 1. Ask one clear question

**Which room can host 12 people at 10 am?** The organiser decides by 9 am. A room must be available and fit the group. The organiser prefers a shorter walk. Waiting for more information is an option until the deadline.

This example uses fictional records. In a real case, record the case and revision, original workflow task, decision owner, deadline and the version of the rules.

## 2. Decide how each fact affects the choice

A parameter is one thing you check for every option. Agree on the unit and comparison rule before seeing the results. For each value record its source, when it was checked and how long it stays valid.

| Class | Question | Example and source | How to use it |
|---|---|---|---|
| Requirement | What must be true? | Seat count from the room register | At least 12. Fewer seats block the room. |
| Requirement | Can we use it? | Calendar for the requested time | A confirmed opening passes. A conflict blocks. Missing proof means hold. |
| Preference | What makes one choice better? | Walk in minutes from the meeting point | Shorter is better. Without a value, show the gap and withhold the ranking it affects. |
| Risk | What could go wrong? | A room may be taken before booking | Show likely impact and how to reduce it. Recheck availability before booking. |
| Context | What helps the reviewer understand? | Building name from the room register | Show it for reference. Give it no score. |

A hard risk limit or applicable “do not” rule is a **requirement**. Keep the source and rule version with it. Never count the same fact twice.

## 3. Apply required checks first

- **Blocked** means at least one requirement fails. Show the failed rule even if other information is missing.
- **Hold** means no known failure, but a necessary fact is missing, out of date or contradictory. Name the person or source that can resolve it.
- **Eligible** means all required checks passed. Only these options can be recommended.

For classification, assess each option on its own. For comparison, use the same units and priorities across eligible options. Use scores only when the owner has approved the scale, weights and tie rule. Show the calculation and its assumptions. With no ranking rule or a tie, leave the choice open. Never report a score as a probability.

## 4. Show the person the trade-off

Sample evidence comes from the room register, calendar and walking guide, checked at 8:30 am for this example.

| Room | Seats | Free at 10 am | Walk | Result | Reason |
|---|---:|---|---:|---|---|
| A | 8 | Yes | 1 min | Blocked | Four seats short |
| B | 14 | Yes | 4 min | Eligible | Meets both requirements |
| C | 16 | Unknown | 2 min | Hold | Ask the organiser to confirm the calendar entry |

**Room B is the suggested choice.** It fits everyone and is available. If C is confirmed before 9 am, it saves two minutes of walking. Refresh the comparison if that happens. If no room qualifies, request new options or ask whether to defer. Never quietly lower the seat requirement.

**What would you like to do?** Choose B, check C first or decline all options. Until the assigned organiser replies, the decision is **pending**.

## 5. Keep the decision separate from the action

Record the actual model, calculation and result identifiers. Check the assigned reviewer’s identity, authority and current case version. Record their explicit response, chosen option, reason, time, evidence and receipt. Return the accepted result to the original workflow task. A rejected or expired request stops there. Changed evidence or rules require another comparison and fresh approval for affected choices.

Choosing a room does not book it. A booking needs its own permission, current checks and any required approval for the exact action. If the Pod is prohibited from booking, offer the details to the organiser and stop. Follow the [workflow checks](workflow-execution-contract.md) before relying on a platform result.
