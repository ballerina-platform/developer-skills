# Classification

## Per rule

Record on each rule in `rules.json`:

- `verdict`: `conforms`, `code-deviates`, `spec-wrong`, `ambiguous`, or `not-checkable` (with reason: needs infrastructure the session lacks).
- `test_status`: `confirmed`, `partial`, `untested`, `n/a`.
- `gaps`: IDs of gap records (`G1`, `G2`, ...) raised for this rule.
- `evidence`: code locations (function names), test names, and for bugs the reproducer path.

## Test status

A rule is **confirmed** when its rule tests exist: at least one happy-path test and, if the rule can be violated (invalid input, MUST NOT, validation, specified error or diagnostic, boundary, default), at least one negative test. Only happy path or only negative: `partial`. None: `untested`. If a negative test does not apply, record why in `evidence`; do not silently omit it. A test that merely exercises the code path without asserting the specified outcome does not count. Compile-time rules need a valid and an invalid compiler-plugin fixture asserting the diagnostic code. Config defaults need a test that observes the default, and special values need one each.

## Gap kinds

| Kind | When | Becomes |
|---|---|---|
| `bug` | Verdict `code-deviates`: the implementation contradicts the rule | individual leaf (High, Medium) or a line in the section's minor-gaps leaf (Low) |
| `spec-text` | Verdict `spec-wrong` or `ambiguous`, or behaviour users rely on that the Spec omits or states incorrectly | one aggregated "Spec updates" leaf per area, as a checklist item |
| `untested-must` | rule whose keyword level is `must` (MUST, SHALL, REQUIRED) with `test_status` `untested` or `partial` | individual leaf, Type/Task |
| `untested` | `plain`, `should` or `may` rule untested or partial | one aggregated "Missing tests" leaf per area, grouped by Spec subsection, with the MUST-group (`plain`) rows marked |

`plain` rules count in the MUST coverage group (they are normative), but they are filed in aggregate: most rules in a guide-format Spec are plain (563 of 610 in HTTP), so one leaf each would flood the tracker. A plain rule whose absence of tests is severe can be promoted to its own leaf by the user.

When unsure whether a difference is a bug or a Spec problem, choose `spec-text` and ask the user. When the Spec states intended behaviour and the code differs, it is a `bug`. A rule you cannot check is `not-checkable`, listed in coverage, not a gap.

## Gap records

`rules.json` has a top-level `gaps` array holding every gap, so a run can resume and subagent results can be merged:

```json
{"id": "G12", "kind": "bug | spec-text | untested-must | untested", "severity": "high | medium | low | none",
 "rule_ids": ["5.4.3/r2"], "area": 3, "statement": "...", "expected": "...", "actual": "...",
 "evidence": ["Listener.init", "tests/x.bal::testY"], "reproducer": ".spec-gap/<date>/repro/g12/",
 "verification": "confirmed | partial | refuted | unverifiable | not-run", "security": false, "known": []}
```

Rules reference gaps by id (`gaps: ["G12"]`). Security gaps (`security: true`) never become issue drafts.

## Severity (bugs)

- **High**: a MUST (or plain) rule is violated and the result is wrong behaviour, a crash, a hang, data loss, or a security impact. (Security impact: see below, never filed.)
- **Medium**: a SHOULD is violated, or a MUST is violated only in an edge case.
- **Low**: cosmetic or minor; rolled into one "Minor gaps" checklist leaf per area.

## Security findings

If a gap affects authentication, authorization, TLS, resource limits or exhaustion, input validation, canonicalisation, or discloses data, it is a **security finding**. Do not draft an issue for it. Write it to `security.md` with: rule ID, description, evidence, how to reproduce, suggested severity, and the line "NON-PUBLIC: do not file as a public issue or comment." Mention it in the user report, separately from the other counts. When in doubt, treat it as security and ask.

## Verification (bugs)

Every `bug` candidate gets an independent verification pass before it enters the report:

- The verifier sees only the claim (rule text, expected, claimed actual, code pointers), not the analyst's reasoning.
- It tries to reproduce with a small Ballerina program or an existing test ([verification.md](verification.md)); else it confirms by reading the code and labels the evidence `read`.
- Outcomes: `confirmed`, `partial` (correct the claim and note the correction), `refuted` (drop it; record it in the report's appendix so it is not re-raised), `unverifiable` (say why).

In the HTTP campaign about 20% of first-pass differences were refuted or only partly right, so this step is not optional. Only `confirmed` and corrected `partial` bugs are drafted.

## Duplicates

Before drafting, check existing issues (read-only):

```sh
gh issue list --repo ballerina-platform/ballerina-library --label module/<name> --state all --limit 500 --json number,title,state
gh search issues '<terms>' --repo ballerina-platform/ballerina-library --json number,title,state,url
```
Link existing issues in the draft's `known` field and do not draft a duplicate.
