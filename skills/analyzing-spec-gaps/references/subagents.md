# Using subagents

Subagents keep each context small. Use them only if your agent supports them. Everything works without them.

## Decide

Count from the extractor output: `spec_lines` and number of `areas`.
- Recommend subagents when `spec_lines` > ~800 or areas > 6.
- Otherwise say you will analyse in one context.

When recommending, ask the user to accept or reject; the default is to use subagents. Continue exactly as they pick. If they reject, analyse area by area in this context and save progress to `rules.json` after each area.

## Analysis subagent (one per area)

Give it: the repo path and commit; paths of `classification.md`, `tracing.md`, `verification.md`; `areas/<n>.json`; a distinct port range (for example 9000 + 100 x area index); and the output file `areas/<n>.result.json`.

Task: for each rule in the area set `verdict`, `test_status`, `evidence`; raise gap candidates (kind, severity, statement, expected, actual, code locations, reproducer path); write the result; do not file or post anything; mark anything with security impact `security: true`.

Return: counts, the result file path, and anything it could not check.

## Verification subagent (separate, per batch of bug candidates)

Give it only each claim: rule ID and text, expected, claimed actual, code pointers, and (if available) the analyst's reproducer. Do not give the analyst's reasoning.

Task: reproduce and report `confirmed | partial | refuted | unverifiable` with the exact input and output; if partial, the corrected claim.

## Merge

Copy results into `rules.json`; renumber gap IDs into one sequence (`G1`, `G2`, ...); resolve overlaps (the same code defect raised from two areas becomes one gap listing both rule IDs); check cross-area interactions yourself, because no single subagent sees them.
