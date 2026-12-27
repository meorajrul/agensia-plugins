# Builder is not the process owner (consultant mode)

This is the default. Set `builder_is_owner: false` unless the accountable process owner is the person building.

1. **Tag every captured fact**: `OWN` (process owner), `DOC` (approved document), `SME` (performer or expert), `OBS` (observed), `INF` (inferred) or `ASM` (assumed); imported `WEB` and `SIM` count as `INF`. A gate cannot pass while a *must* field is `INF` or `ASM`.
2. **Ask the right role.** `references/elicitation-cards.md` lists, for each component (charter, process, outcome, knowledge pack, capability, role, control envelope, escalation and decision service, workflow, data and connector, golden set), the question, who must answer, the accepted evidence and the safe default. Performers give steps; owners give rules, HLs and targets.
3. **Add the consultant artefacts** (`references/togaf-crosswalk.md` §Minimum set): `assets/template-pod-charter.md` (G0), `assets/template-sipoc-raci.md` (G0–G1), `assets/template-data-connector-catalogue.md` (G0/G3) and `assets/template-pod-contract.md` (playback before G1, G3, G6 and G8; signature at G8).
4. **Name roles, not people.** Approvers and escalation targets are roles; a role-binding source (`assets/template-role-binding.md`) maps them to current holders and cover.
5. **Play back before the gate.** Read the `INF`, `ASM` and `SME` rows back to the owner in plain sentences, log the answers in the Pod Contract, then ask the gate question.
6. **Existing Pod?** Run `references/retrofit-review.md` first. Report findings and prepare the revision as a new version; do not edit the live Pod during review.
