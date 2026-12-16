# Repo mode

Whole Library against its whole Spec. Work in `.spec-gap/<date>/`.

## 1. Prepare
Check preconditions (SKILL.md). Record library, version (`ballerina/Ballerina.toml`), commit, and uncommitted changes. Make sure the build works if you will run reproducers (`developing-ballerina-libraries`); verify against the released version that matches the code (see verification.md).

## 2. Extract rules and plan areas
```sh
python3 <skill-dir>/scripts/extract_rules.py docs/spec/spec.md .spec-gap/<date>
```
Read the summary: rule count, levels, suggested areas, format check. Adjust `areas` if the grouping is poor (keep each area to roughly 20 to 120 rules; one area per coherent feature group).

**Checkpoint (interactive):** show the areas with rule counts and the format result; let the user reshape the areas, exclude sections, or stop.

## 3. Decide on subagents
Use [subagents.md](subagents.md). Recommend subagents when the Spec has more than about 800 lines or more than 6 areas and your agent can run them; ask the user to accept or reject, default accept. Otherwise continue in one context. Either way do steps 4 to 6.

## 4. Analyse each area
For each area, for each rule: trace ([tracing.md](tracing.md)), set `verdict`, `test_status`, `evidence`, and raise gap candidates ([classification.md](classification.md)). Run reproducers for suspected bugs as you go, but independent verification is step 5.

## 5. Verify bugs
Independently verify every bug candidate (classification.md, Verification). Update `verdict` and drop refuted ones to the appendix. Separate security findings into `security.md`.

## 6. Report
Compute coverage (`scripts/coverage.py`), check duplicates against existing issues, write `report.md` and the issue drafts ([gap-report.md](gap-report.md)). Every rule must have a `test_status` and `verdict` (or `not-checkable`); list `unassessed` counts as a coverage caveat if any remain.

## 7. Hand over
Show the user the report summary, the security findings (separately, non-public), and ask whether to proceed to `filing-spec-gap-issues`. Do not file anything.

## Resume
`rules.json` (rules and the `gaps` array) holds all state. On resume, skip rules that already have `verdict` and `test_status`, and start from the first area with unassessed rules. If the commit changed, tell the user and offer to re-check only rules whose code locations changed.
