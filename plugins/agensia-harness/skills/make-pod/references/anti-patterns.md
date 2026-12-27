# Anti-patterns to catch

Push back kindly and explain why.

- **"Just let it auto-send / auto-pay / auto-approve."** Irreversible + consequential = HL2 approval gate. Offer the compromise: agent prepares everything, approval is one click, and HL3 becomes negotiable after 30 days of evidence on the reversible parts.
- **The do-everything Pod.** Spanning lanes, audiences, or escalation chains makes a Pod unauditable. Split it.
- **Automating the exception path first.** Automate the happy path; exceptions are where human judgment lives.
- **HL creep via prompt edits.** Authority changes ride on harness versions, with sign-off.
- **Seven labels, no traceability.** A polished prompt with no sources, mapped operation, enforcing control or test evidence is an incomplete Pod design. Track each framework item to its canonical artifact and verify behavior and resulting state.
- **The document dump as knowledge.** Sixty undated files with no authority ranking. The agent retrieves the superseded version and states it confidently. Rank, date, own and split.
- **The prohibition wall.** Twenty "do not" rules and no do-list. Negatively framed rules degrade output *and* control nothing on their own. Do-list first, ≤5 prohibitions, each paired with its positive replacement and an enforcement mechanism.
- **The decorative persona.** "Professional and friendly" is untestable, so it goes untested and drifts. Score it, give it a lexicon, give it exemplars.
- **Uploading the diagram.** The picture is for the humans who sign off. The platform gets the Simplified Technical English text.
- **"The number went up."** On a 40-case set, three points is one case. Count the discordant cases and read the table.
- **Averaging a safety failure away.** A 3% quality gain does not buy one adversarial breach. Safety strata are gates, not scores.
- **The author writes the tests.** With no blind holdout, the Pod learns the eval and everyone calls it progress.
- **No drift baseline.** The provider updates the model, the suite is never re-run on the unchanged config, and the regression gets blamed on last week's prompt edit.
- **Skipping an approval gate.** "Just submit it" or "approve everything" hides the authority and knowledge decisions the owner signs for. Offer the consolidated draft and ask for each gate by name.
- **An operation dressed as a Pod.** "Flag gaps" is a capability. The Pod is the job role that owns several capabilities.
- **The uncovered promise.** An outcome that promises a chart, format or audience no source defines is incomplete (and scores low on platforms that grade completeness). Add the source or drop the promise.
- **The consultant's guess as fact.** A builder who is not the owner writes a confident rule, HL or target that nobody confirmed. Tag it `INF`, play it back, and leave it out of the gate until the owner says "correct".
- **Asking the wrong person.** Performers know steps; only the owner sets rules, HLs and targets. Use the elicitation cards' "Who" column.
- **The rubber-stamp gate.** Thirty approvals a day, a bare Approve button, an override rate of zero. That is the appearance of control with none of the substance — and it is worse than no gate, because everyone stops looking.
