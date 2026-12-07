# Thinking frameworks for spec-pod

Use these neutral design checks at the named steps. They do not replace evidence, authorisation, approval or the production prohibition.

## Coverage and overlap review

General guidance · Think

**In this skill:** Stage 1: stories and requirements together cover every confirmed need, with no two stories owning the same output.

**What it is:** Check that the proposed capabilities cover the agreed process without assigning the same responsibility twice.

**Use it when:** Use when dividing a process into outcomes or Talents.

**How it works:**

1. List the activities inside the agreed scope.
2. Assign each activity to one primary capability.
3. Identify duplicated responsibilities and uncovered activities.
4. Resolve each gap or overlap with the process owner.

**Daily habit:** Review coverage whenever scope changes.

**Example:** A request process separates intake, assessment and decision recording.

**Watch out:** Coverage does not prove runtime enforcement.

**Origin:** General design guidance for this skill; no company affiliation or endorsement is asserted.

## Responsibility and decision ownership

General guidance · Decide

**In this skill:** Stage 2: every activity has exactly one human Accountable and agent lanes are Responsible only.

**What it is:** Name who performs the task, owns its result and makes its decisions.

**Use it when:** Use when defining responsibilities or escalation.

**How it works:**

1. Name the role that prepares or performs the work.
2. Name one accountable owner for the result.
3. Identify the assigned human decision maker where required.
4. List the roles consulted before a decision and informed afterward.
5. Specify an escalation recipient and timeout.

**Daily habit:** Review ownership when roles or process boundaries change.

**Example:** An analyst prepares an assessment, a designated reviewer decides, and the case owner records the receipt.

**Watch out:** Role labels are not identity verification or approval evidence.

**Origin:** General design guidance for this skill; no company affiliation or endorsement is asserted.

## Reversibility review

General guidance · Decide

**In this skill:** Stage 2: irreversible steps such as payments, external sends and record deletion get a human approval step immediately before the write.

**What it is:** Evaluate recovery before assigning execution authority.

**Use it when:** Use when an action could change external state.

**How it works:**

1. Describe the state change and who it affects.
2. Identify a tested recovery route and its limits.
3. Record recovery cost, delay and any lasting consequences.
4. Escalate consequential or inadequately recoverable actions.

**Daily habit:** Check the recovery route before each new action class.

**Example:** A local draft can be revised; a signed commitment can create lasting obligations.

**Watch out:** Reversibility alone does not grant permission.

**Origin:** General design guidance for this skill; no company affiliation or endorsement is asserted.

---

These design checks do not replace evidence, authorisation, approval or the production prohibition. Generated from the agensia-plugins framework source. Edit that source, not this file.
