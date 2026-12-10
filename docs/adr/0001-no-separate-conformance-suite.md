# Spec conformance is measured on the existing test suite

Libraries do not get a separate spec-conformance test suite. A Spec rule counts as a Confirmed rule when its Rule tests exist in the current suite: a happy-path test, plus a negative test when the rule can be violated. Gap analysis infers the test-to-rule mapping and records it; a `// spec: <section>/r<n>` comment on tests is recommended, not required. A dedicated suite is the ideal but impractical today, and a wider testing-improvement effort is planned. GraphQL's feature-organised e2e suites are the loose precedent.
