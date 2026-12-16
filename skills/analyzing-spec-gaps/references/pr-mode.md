# PR mode

Check one pull request (or local branch) against the Spec so it introduces no gap. No issues are created; findings become PR comments (posted by `reviewing-library-prs` after the user agrees) or fixes by the author.

## 1. Get the change
`gh pr diff <n> > .spec-gap/pr-<n>/change.diff` (or `git diff <base>...HEAD`). Read the PR description and linked issue. Preconditions as in SKILL.md; for a Library with no guide-format Spec, say so and limit the check to "does behaviour change without a Spec".

## 2. Find the Spec rules the change touches
```sh
python3 <skill-dir>/scripts/extract_rules.py docs/spec/spec.md .spec-gap/pr-<n>
python3 <skill-dir>/scripts/match_diff.py .spec-gap/pr-<n>/rules.json .spec-gap/pr-<n>/change.diff
```
The matcher ranks rules by identifiers (config fields, error types, diagnostic codes) appearing in changed lines and paths. Treat candidates as hints: read each candidate rule and the changed code, and also look for touched behaviour the matcher missed (read the diff). If a Repo-mode `rules.json` with traces exists, use its evidence to find code and tests faster.

Also read the Spec changes in the diff, if any (`docs/spec/spec.md`).

## 3. Judge the change
For each touched rule decide, with evidence:

| Situation | Outcome |
|---|---|
| The PR changes the Spec | The behaviour change and the Spec update must agree. The Spec change MUST come with rule tests (happy path and negative) for the changed behaviour. Missing tests: flag. |
| Behaviour changes, Spec unchanged, and the change fixes a deviation from the existing Spec | OK. No Spec update needed. Say which rule it brings into line. |
| Behaviour changes, Spec unchanged, and it is **not** a Spec fix (new or altered behaviour) | Flag: the Spec must be updated in this PR. |
| Behaviour changes and contradicts what the Spec states, and the change is intended | Flag and propose that the author send a BEP / proposal first; the change must not merge as-is. |
| Behaviour unchanged but a touched rule loses its tests or a test is weakened | Flag. |
| Change breaks a rule (code now deviates from the Spec unintentionally) | Flag as a bug introduced by the PR. |
| A Spec rule touched is untested before and after | Note it; do not block, unless the PR changes that rule (then the tests are required). |

Security impact in the change: record it only in the `## Non-public (security)` section of `spec-impact.md`, never in Findings. `reviewing-library-prs` must not copy that section into review comments; tell the user separately.

## 4. Output
Write `.spec-gap/pr-<n>/spec-impact.md` (for a local branch without a PR number use `.spec-gap/pr-local/`):

```markdown
# Spec impact: <PR title or branch>
## Verdict
<OK | Needs changes>, one line.
## Rules touched
| Rule ID | Level | What changes | Still confirmed by tests? |
## Findings
<numbered; each: kind (missing-spec-update | missing-rule-tests | contradicts-spec | introduces-bug | needs-bep), file:line anchor where one exists (so it can become an inline comment), the rule ID and text, what to do>
## Not checked
## Non-public (security)
<security impact, if any; never posted. Omit the section if none>
```
Give each finding a code anchor (file and line in the diff) when the problem is in a specific change; findings without an anchor are summary-level. `reviewing-library-prs` uses the anchors to place inline comments, and the rest go in its one summary comment.

If the user is the PR author (pre-submission), offer to fix: add the Spec update and rule tests via `developing-ballerina-libraries`.
