# Rule IDs and the rule-test plan

Gap analysis and rule tests refer to Spec rules by ID. The Spec text does not contain IDs; they are derived from its numbering.

| Spec element | ID | Example |
|---|---|---|
| Numbered rule in a Behaviour subsection | `<section>/r<n>` | `5.4.3/r2` |
| Configuration table row | `<section>/<field>` | `5.4.2/backOffFactor` |
| Errors table row | `<section>/<error type or condition>` | `5.4.5/ClientError` |
| Compile-time validation row | `<section>/<diagnostic code>` | `4.7.1/HTTP_101` |
| Sentence-level normative statement in an unnumbered spec | `<section>/s<n>` (n-th normative sentence) | `3.2/s4` |

Use these IDs in `trace.md`, in findings, and in `// spec: <id>` comments on tests.

## Rule tests

A rule is **confirmed** when its rule tests exist: at least one happy-path test, plus at least one negative test whenever the rule can be violated (invalid input, MUST NOT, validation error, specified error or diagnostic, boundary or default). If no negative test applies, record why.

## Rule-test plan (step 6 output)

Write `.spec-author/rule-tests.md`: one row per rule ID with columns `ID | happy-path test | negative test | status`. Find existing tests by reading the test suites (Ballerina tests, `native/src/test`, `compiler-plugin-tests`); mark `missing` where none exists. Do not write the tests in this skill run unless asked; hand the plan to the developer. `analyzing-spec-gaps` uses this plan as a starting point for finding tests (it still verifies each row).

When a rule states intended behaviour the release lacks, mark the row `blocked by F<n>`.
