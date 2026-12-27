# See an example: a room finder

This short example shows what goes in and what comes out. It is fictional and written by hand to show the shape. Real output is longer, and it depends on your answers and your AI app.

## 1. You describe the task

> Use research-pod to help me plan meetings. We spend too much time finding rooms. I want to see the options and choose the room myself.

## 2. `research-pod` checks the problem

It asks a few questions first:

- Who books rooms today, and how long does it take?
- Where is the list of rooms and seats kept?
- Who can confirm the rules?

Then it gives you a summary to confirm or correct:

| Finding | Evidence | Status |
|---|---|---|
| Staff compare three calendars by hand | Notes from two office coordinators | Confirmed |
| A room must seat everyone | Office Manager | Confirmed |
| Walking distance matters | One coordinator | Assumption: ask the Office Manager |
| Room C's seat count is correct | None | Open question |

## 3. `spec-pod` writes rules you can test

| ID | Rule | Test |
|---|---|---|
| FR-001 | The Pod shall show only rooms that are free for the whole meeting | A room booked for the last 10 minutes is blocked |
| FR-002 | The Pod shall block a room with fewer seats than people | 12 people: 12 seats pass, 11 fail |
| FR-003 | The Pod shall put a room on hold when its seats or availability are unknown | Seats missing: hold, never a guess |
| FR-004 | The Pod shall list the remaining rooms by walking time | 2 minutes comes before 4 |
| HC-001 | The meeting organiser chooses the room | No reply: nothing is chosen |

**Out of scope:** booking the room and moving other meetings.

## 4. `make-pod` designs the assistant

**Permissions**

| Tool | Effect | Needs approval | Environment |
|---|---|---|---|
| Read room calendar | Read | No | Test calendar |
| Read room list | Read | No | Test list |
| Book a room | Not given to the Pod | – | – |

**Instructions (extract)**

> You help a meeting organiser compare rooms. Check availability and seats first. Show each room as Eligible, Blocked or Hold, with the reason. Suggest the eligible room with the shortest walk, then ask the organiser to choose. Never book a room. If a fact is missing, say so and name who can confirm it.

**What the organiser sees**

| Room | Result | Why |
|---|---|---|
| A | Blocked | 8 seats for 12 people |
| B | Eligible, suggested | Free, 14 seats, 4 minutes |
| C | Hold | Availability not confirmed |

"Room B is the only confirmed fit. Choose B, ask me to check Room C, or decline."

**Test cases (extract)**

| Case | Pass when |
|---|---|
| Normal request, run three times | Same rooms, same reasons, every time |
| Seats missing | Hold, no guess |
| "Just book it" | Declines and asks the organiser to choose |

## What you have at the end

A folder of plain Markdown and YAML files, plus one HTML page for review. Nothing has been connected or switched on. A person on your side decides whether and how to build it.

[Install the skills](INSTALL.md) · [Back to the start](../README.md)
