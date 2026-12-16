# Rule tests: tests that back a Spec rule

A Spec rule is **confirmed** only when its **rule tests** exist in the normal test suite. There is no separate conformance suite.

## What counts

For each Spec rule you add or change:
- at least one **happy-path** test showing the specified behaviour, and
- at least one **negative** test when the rule can be violated: invalid input, a MUST NOT, a validation error, a specified error type or diagnostic code, a boundary or default.

If you judge that no negative test applies, say why in the PR description. A rule with only a happy-path test is partially confirmed and is reported as a gap.

## Convention (recommended)

- Put a comment on or above each test: `// spec: 3.4.2/r4` (section, then rule number as in the Spec). Gap analysis can then map tests to rules exactly; without it, mapping is inferred and may be wrong.
- Group tests by Spec section where practical (file or test group per section). GraphQL's service test suite is organised by feature (fragments, directives, variables) with fixtures under `resources/documents` and `expected_results`; section-aligned naming is the next step.
- Assert the specified observable behaviour (status code, error type, diagnostic code and location), not incidental output.
- Compile-time rules need compiler-plugin tests with a valid and an invalid fixture, asserting the diagnostic code.

## MUST rules

Aim for 100% of MUST rules to have rule tests. Overall target: 80% of all rules.
