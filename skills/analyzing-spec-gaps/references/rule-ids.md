# Rule IDs

Rules are identified by ID, derived from the Spec's numbering (the same convention `authoring-library-specs` uses). The Spec text carries no IDs.

| Spec element | ID | Example |
|---|---|---|
| Numbered rule in a subsection | `<section>/r<n>` | `5.4.3/r2` |
| Configuration table row | `<section>/<field>` | `5.4.2/backOffFactor` |
| Errors table row | `<section>/<error or condition>` | `5.4.5/ClientError` |
| Compile-time validation / static code rule row | `<section>/<code>` | `4.7.1/HTTP_101` |
| Normative sentence in a section with no numbered rules | `<section>/s<n>` | `17/s3` |

Level: `must` (MUST, SHALL, REQUIRED), `should`, `may`, or `plain` (a present-tense statement, which the guide treats as normative). The MUST group in coverage is `must` plus `plain`.

Run `python3 <skill-dir>/scripts/extract_rules.py <spec.md> <out-dir>`. It writes `rules.json` (sections, areas, rules, `format` check) and `areas/<n>.json`. Numbered rules, top-level bullets (`b<n>`), table rows and sentences containing MUST/SHOULD/MAY are extracted. **Plain prose without a keyword outside lists and tables is not extracted** (for example a section's lead sentence "features are applied in the following order"); read each section's prose and add such rules to `rules.json` by hand with `s<n>` IDs. Short numbered items without a sentence are treated as ordered-list entries, not rules. Rows of kind `table` come from tables whose heading is not Configuration, Errors or Compile-time; review them, and drop ones that are not rules by setting `test_status` to `n/a` with a note.

The extractor is a heuristic over the guide's structure. If its count looks wrong (zero rules, or far more than the Spec's size suggests), read the Spec and correct `rules.json` by hand before analysing.

Test comments: tests use `// spec: <id>` (recommended). When present, use them to map tests to rules exactly; otherwise infer by reading tests and say the mapping is inferred.
