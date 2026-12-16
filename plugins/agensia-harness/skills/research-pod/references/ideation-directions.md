# Ideation and directions — from findings to 2–3 candidate Pod directions

Use at Stage 4 after evidence is verified and the PRD inputs are drafted. The aim is to diverge on possibilities, then converge on two or three directions that survive attack, so the owner chooses between real options.

Related: `evidence-and-verification.md`, `benchmark-method.md` (patterns), `harnessability-and-failure-modes.md` (feasibility and controls). Template: `assets/template-directions.md`.

## Contents

- 1. Rules before you start
- 2. Diverge: 8–15 raw directions
- 3. Lenses
- 4. Converge with kill criteria
- 5. Harden: the 2–3 directions
- 6. Premortem and devil's-advocate check 2
- 7. Using the host's ideation skills
- 8. Output, placement and provenance

## 1. Rules before you start

- A direction is a **proposal**, not a finding. It never goes into `claims.md`.
- Input is research IDs (`NEED`, `CON`, `KPI`, `TEN`, `PAT`, `FM`), not free text. Ideas that trace to nothing are guesses.
- New Pods launch at **HL0–HL2**. Irreversible, financial, legal, clinical or personnel actions stay at HL2 or below. A direction needing more is killed or rewritten.
- Provenance is `ai-suggested` until the consultant or the client chooses.
- The harnessability audit informs the expected band and tier; it does not choose them.

```mermaid
flowchart LR
  IN["NEED, CON, KPI, TEN, PAT, FM"] --> DV["Diverge: 8-15 raw"]
  DV --> KL["Kill criteria"]
  KL --> HD["Harden: 2-3 DIR"]
  KL --> CN["Rejected to _concepts/ with reason"]
  HD --> PM["Premortem + devil's advocate 2"]
  PM --> PB["Playback: client chooses"]
```
*Figure 1 — Ideation flow.*

## 2. Diverge: 8–15 raw directions

Generate quantity first, without judging. Each raw direction is one line: who gets what outcome by which kind of Pod, plus the NEED ids it would serve. Mix small and large, safe and bold. Keep every one; the rejected ones are kept for recombination.

## 3. Lenses

Run several lenses and write down which produced which direction.

| Lens | Move | Feeds on |
|---|---|---|
| Problem-first | Start from the top NEED or the worst pain; ask what the smallest thing is that removes it | NEED, problem map |
| Tension hunting | Take a tension and design for both sides (automation versus control, speed versus compliance, central versus branch) | TEN |
| Stakeholder rotation | Re-read the problem as the end user, operator, approver, compliance, IT, sponsor | Position matrix |
| Constraint manipulation | Classify each CON as **hard** (regulation, residency), **soft** (current policy) or **hidden** (unstated assumption). Design around hard ones, question soft ones, surface hidden ones | CON |
| What changed? | New regulation, new data availability, new platform capability, new volume | Web research, internal knowledge |
| Decomposition and bottleneck | Split the process; find the step where time, cost or risk really pools | Process claims, KPI baselines |
| Analogy | Borrow a pattern from another industry that solved the same shape of problem | PAT |
| Simplicity test | What is the smallest Pod that satisfies the top needs? | NEED |
| HL-ladder variants | Take one outcome and write it three ways: same outcome at **HL0** (observe and report), **HL1** (advise and draft), **HL2** (prepare for approval) | Harnessability, FM |

The HL-ladder lens often reveals that a smaller step delivers most of the value at lower risk, and gives the client a clear path to increase authority later with evidence.

## 4. Converge with kill criteria

Kill a candidate, and record the reason, if it:

1. cannot be pitched in two sentences;
2. serves fewer than two NEEDs;
3. violates a hard CON;
4. depends on a contradicted or superseded CLM;
5. is not deliverable on the target platform (check against that platform's capability, the architecture or Pod-scoping resources when available, or ask; on Agensia, the Agensia platform);
6. has no clear beneficiary stakeholder;
7. would need more than HL2 for a new Pod.

Then merge duplicates and combine strong halves. Stop at two or three.

## 5. Harden: the 2–3 directions

Write each as a `DIR-A`, `DIR-B`, `DIR-C` block (`assets/template-directions.md`):

| Part | Content |
|---|---|
| Pitch | Two sentences: who gets what outcome, by which kind of Pod |
| Serves | NEED, CON, KPI and PAT ids |
| Assumptions | `ASM` ids it rests on, each with an owner and a validation |
| What we would need to believe | The conditions that must hold |
| Disconfirming evidence | The finding that would make us drop it (`kill_evidence`) |
| Strongest objection and response | The best argument against it, answered |
| Risks | `RSK` ids |
| Smallest pilot | Scope, users, duration, success measure |
| Expected HL band and tier | A suggestion, tied to the harnessability audit |
| Verdict | `Hardened` (survived attack) · `Clarified` (sharper; open points remain) · `Killed` |

Add a short comparison table and a Mermaid chart so the owner can see the trade-offs in one view. Name a recommendation and the reason, but leave the choice to the owner.

## 6. Premortem and devil's-advocate check 2

**Premortem:** assume the Pod failed at the client a year from now. Why? Each answer becomes an `RSK` or an `OQ`. Ask it per direction.

**Devil's-advocate check 2** (a different role from the author), covering:

| Challenge | Question |
|---|---|
| Cherry-picking | Did we pick evidence that fits the direction we like? |
| Confirmation bias | What evidence did we not look for? |
| False independence | Are several "sources" really one voice? |
| Loudest-voice bias | Is one stakeholder over-weighted? |
| Alternative explanations | Could the pain have a cause no Pod addresses (training, policy, staffing)? |
| Remove the strongest source | Does the direction survive without our best single source? |

Concede only to a strong rebuttal, and record the change.

## 7. Using the host's ideation skills

If the host has ideation or creative-thinking research skills installed (for example a brainstorming skill for research directions, or a creative-thinking skill built on analogy and constraint manipulation), use them for the diverge step. Feed them research IDs (needs, constraints, tensions, patterns), not free text, and bring the output back through the kill criteria here. Their suggestions are `ai-suggested` and never evidence. If none is installed, run the lenses above directly.

## 8. Output, placement and provenance

- `ideation/directions.md` holds exactly two or three `DIR-*` blocks at D2 and D3 (rule R012).
- Every rejected candidate goes to `ideation/_concepts/` as a short file or entry with its kill reason, so it can be recombined later. Do not delete it.
- The playback shows the directions in the client's words, indicative only ("not a proposal or price"). The client's choice is recorded in `playback/validation-log.md`, and provenance changes to `client-chosen` (or `consultant-chosen` for an interim choice).
- Directions do not enter the claims register, the research index as findings, or the PRD as requirements until the next step turns the chosen one into requirements with the owner.
